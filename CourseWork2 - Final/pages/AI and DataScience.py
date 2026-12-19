import streamlit as st
import pandas as pd
import os
from app_model.db import connect_database
from app_model.records import get_domain_columns, add_domain_record, update_domain_record, delete_domain_record
from app_model.ai import AI_PROVIDER, ask_ai

# check if the user is logged in to display protected content
if not st.session_state.get("logged_in", False):
    st.warning("Please log in first to access the page!")
    st.stop()

st.title("AI & Data Science")

def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None
# create four tabs
data_tab, dashboard_tab, manage_tab, chatbot_tab = st.tabs(["Data", "Dashboard", 
            "Manage", "Chatbot"])

with data_tab:
    st.subheader("UAE Development Data")
    st.info("The data used is AI generated - synthetic")
    # connect to sql and read the records
    conn = connect_database()
    df = pd.read_sql("SELECT rowid AS record_id, * FROM uae_development", conn)
    conn.close()

    if df.empty:
        st.warning("No records found.")
        st.stop()
    st.metric("Total Records: ", len(df))   # display the total number of records
    search = st.text_input("Search by the Emirate: ")   # user search by emirate
    sector = st.selectbox("Select a sector:", ["All sectors", "Technology", "Education"], key="data_sector") # filter sectors
    if search:      # apply emirate search
        df = df[df["emirate"].str.contains(search, case=False, na=False)]

    if sector != "All sectors":     # apply sector filter
        df = df[df["sector"] == sector]

    st.subheader("UAE Development Records")     # dsiplay matching records
    st.write("Matching Records: ", len(df))
    st.dataframe(df, hide_index=True)   # displays the dataframe

with dashboard_tab:
    st.subheader("Development Dashboard")
    st.info("The data used is AI generated - synthetic")
    conn = connect_database()
    df = pd.read_sql("SELECT * FROM uae_development", conn)
    conn.close()

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` in the terminal first.")
        st.stop()

    # filter the data 
    selected_emirate = st.selectbox("Please select an Emirate:", ["All Emirates"] + sorted(df["emirate"].unique().tolist()))
    # .unique() it removes duplicates tolist() converts values into python list 
    if selected_emirate != "All Emirates":
        df = df[df["emirate"] == selected_emirate]

    selected_sector = st.selectbox("Select a sector:", ["All sectors", "Technology", "Education"], key="dashboard_sector")
    if selected_sector != "All sectors":
        df = df[df["sector"] == selected_sector]

    # dasboard
    st.subheader("Development Summary")
    total_investments = df["investment_million_aed"].sum()
    total_projects = df["projects_count"].sum()
    total_jobs = df["estimated_jobs"].sum()
    # create columns on the website
    c1, c2, c3 = st.columns(3)
    c1.metric("Million (AED) Investment", f"{total_investments:,.2f}") # .metric() shows a number on the dashboard card
    c2.metric("Project", f"{total_projects:,}") # the comma is added in large numbers
    c3.metric("Jobs", f"{total_jobs:,}")

    # bar chart
    st.subheader("Investment by Sector")
    data_sector = df.groupby("sector")["investment_million_aed"].sum()

    st.bar_chart(data_sector)   # compares the investments by sectors

    # line chart
    st.subheader("Investment Over Time")
    data_yearly = df.groupby("year")["investment_million_aed"].sum()

    st.line_chart(data_yearly)  # shows investments across the years

    # table for the dataset
    st.subheader("UAE Development Records")
    st.dataframe(df, hide_index=True)   # displays the dataframe
with manage_tab:
    st.subheader("Manage the Data")
    conn = connect_database()   # connect to database
    table = "uae_development"
    columns = get_domain_columns(conn, table)   # get column names from sqlite
    numeric_columns = ["year", "investment_million_aed", "projects_count", "estimated_jobs",
                    "completion_percent"]   # identifying numerical columns
    # create three tabs for CRUD; (create, read, update, delete)
    add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

    with add_tab: # create adding new data to the table
        st.subheader("Add a New Record")
        with st.form("add_form"):
            values = {}
            for column in columns:
                if column == "data_type":
                    values[column] = "Synthetic"
                elif column in numeric_columns:
                    values[column] = st.number_input(column, value=0.0)
                else:
                    values[column] = st.text_input(column)
            if st.form_submit_button("Add row"):
                add_domain_record(conn, table, values)
                st.success("Row added.")

    with edit_tab: # update editing a value
        row_id = st.number_input("Row ID", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Columns to update", columns, key="edit_col")
        if column in numeric_columns:
            new_data = st.number_input("New value", value=0.0, key="edit_number")
        else:
            new_data = st.text_input("New value", key="edit_text")

        if st.button("Save Changes"):
            if update_domain_record(conn, table, int(row_id), column, new_data):
                st.success("Data Updated!")
            else:
                st.error("No row exists with this ID")

    with delete_tab: # deletes a row
        delete_id = st.number_input("Delete row ID", min_value=1, step=1, key="delete_id")
        sure = st.checkbox("Yes, delete row.")
        if st.button("Delete row", disabled=not sure):
            if delete_domain_record(conn, table, int(delete_id)):
                st.success("DELETED")
            else:
                st.error("No row has that id.")
    conn.close()
with chatbot_tab:
    st.subheader("Ask AI")
    st.caption(f"Provider: {AI_PROVIDER}")
    api_key = find_api_key()
    if not api_key:
        st.info(
            "This page needs an API key.\n\n"
            "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
            "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
            "3. Paste your key in it, then restart the app."
        )
        st.stop()
    conn = connect_database()
    df = pd.read_sql("SELECT * FROM uae_development", conn)
    conn.close()
    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")
        st.stop()

    if "ai_chat" not in st.session_state:
        st.session_state["ai_chat"] = []

    for message in st.session_state["ai_chat"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask a question about the data")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.spinner("Thinking..."):
            answer = ask_ai(question, df, api_key, st.session_state["ai_chat"])
        with st.chat_message("assistant"):
            st.write(answer)
        st.session_state["ai_chat"] += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]

    if st.session_state["ai_chat"] and st.button("Clear chat"):
        st.session_state["ai_chat"] = []
        st.rerun()