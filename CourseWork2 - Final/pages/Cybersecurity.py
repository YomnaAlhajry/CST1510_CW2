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

st.title("Cybersecurity")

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
    st.subheader("Cybersecurity Incidents Data")
    st.info("The data used is AI generated - synthetic")
    # connect to sql and read the records
    conn = connect_database()
    df = pd.read_sql("SELECT rowid AS row_id, * FROM cybersecurity", conn)
    conn.close()
    if df.empty:    # check if database is empty
        st.warning("No records found.")
        st.stop()
    st.metric("Total Records: ", len(df))   # display the total records
    # filter by attack type and severity
    selected_attack = st.selectbox("Select Attack Type:", ["All Attacks"] + sorted(df["attack_type"].unique().tolist()))
    selected_severity = st.selectbox("Select Severity:", ["All Severities"] + sorted(df["severity"].unique().tolist()))
# unique() it removes duplicates tolist() converts values into python list 
    if selected_attack != "All Attacks":
        df = df[df["attack_type"] == selected_attack]
    if selected_severity != "All Severities":               # apply filters
        df = df[df["severity"] == selected_severity]
    st.write("Matching Records:", len(df))  # dsiplay matching records
    st.dataframe(df, hide_index=True)   # displays the dataframe

with dashboard_tab:
    st.subheader("Incidents Dashboard")
    st.info("The data used is AI generated - synthetic")
        # connect to sql and read the records
    conn = connect_database()
    df = pd.read_sql("SELECT * FROM cybersecurity", conn)
    conn.close()
    if df.empty:    # check if database is empty
        st.warning("No records found.")
        st.stop()
    st.metric("Total Records: ", len(df))   # display the total records

    # dasboard
    st.subheader("Incidents Overview")
    total_loss = df["financial_loss_aed"].sum()
    total_affected = df["affected_users"].sum()
    # create columns on the website
    c1, c2 = st.columns(2)
    c1.metric("Financial (AED) Loss", f"{total_loss:,.2f}") # .metric() shows a number on the dashboard card
    c2.metric("Affected Users", f"{total_affected:,}") # the comma is added in large numbers
    
    # graphs
    st.subheader("Financial Loss Over Time")
    year_data = df.groupby("year")["financial_loss_aed"].sum()
    st.line_chart(year_data)  # line chart: shows total financial loss across years
    
    st.subheader("Cyberattacks by Type")
    attack_data = df.groupby("attack_type")["incident_id"].count()
    st.bar_chart(attack_data) # barc chart compares how many incidents belong to each attack type

    # table for the dataset
    st.subheader("Worldwide Cyber Incidents")
    st.dataframe(df, hide_index=True)   # displays the dataframe

with manage_tab:
    st.subheader("Manage the Data")
    st.info("The data used is AI generated - synthetic")
    conn = connect_database()
    table = "cybersecurity"
    columns = get_domain_columns(conn, table)  # get column names from sqlite
    numeric_columns = ["incident_id", "year", "affected_users", "financial_loss_aed"]   # identifying numerical columns

    # create three tabs for CRUD; (create, read, update, delete)
    add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])
    
    with add_tab: # create adding new data to the table
        st.subheader("Add a New Record")
        with st.form("add_form"):
            values = {}
            for column in columns:
                if column == "data_type":
                    values[column] = "Synthetic"
                elif column in ["incident_id", "year", "affected_users"]:
                    values[column] = st.number_input(column, value=0, step=1) # shows whole numbers for these columns
                elif column == "financial_loss_aed":    # checks if column name is the financial_loss_aed
                    values[column] = st.number_input(column, value=0.0) 
                else:
                    values[column] = st.text_input(column)
            if st.form_submit_button("Add row"):
                add_domain_record(conn, table, values)
                st.success("Row added.")

    with edit_tab: # update editing a value
        row_id = st.number_input("Row ID", min_value=1, step=1, key="edit_id")
        column = st.selectbox("Columns to update", columns, key="edit_col")

        if column in ["incident_id", "year", "affected_users"]:
            new_data = st.number_input("New value", value=0, step=1, key="edit_integer")
        elif column == "financial_loss_aed":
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
    df = pd.read_sql("SELECT * FROM cybersecurity", conn)
    conn.close()
    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")
        st.stop()

    if "cyber_chat" not in st.session_state:
        st.session_state["cyber_chat"] = []

    for message in st.session_state["cyber_chat"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask a question about the data")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.spinner("Thinking..."):
            answer = ask_ai(question, df, api_key, st.session_state["cyber_chat"])
        with st.chat_message("assistant"):
            st.write(answer)
        st.session_state["cyber_chat"] += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]

    if st.session_state["cyber_chat"] and st.button("Clear chat"):
        st.session_state["cyber_chat"] = []
        st.rerun()
