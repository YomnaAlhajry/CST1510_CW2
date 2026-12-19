import streamlit as st
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import register_user, login_user

# configure the website, sets the browser title, icon , and layout
st.set_page_config(page_title = "CST1510-Data App", layout="wide")

# connectiong to sqlite database
conn = connect_database() # calls the function and returns a database connection
create_user_table(conn)

# remembers whether the user has logged in or not
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# website title
st.title("CST1510-Data App")

# if the user is logged in
if st.session_state.logged_in:
    st.success(f"Welcome, {st.session_state.username} to the website!")
    st.write("Please choose a domain from the sidebar.")
    st.write("AI & Data Science")
    st.write("Cybersecurity")
    st.write("IT")

    if st.button("Log Out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

# if the user is not logged in
else:
    login_tab, register_tab = st.tabs(["Login", "Register"])

# creating the login form
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log In")
        if submitted:
            success, message = login_user(conn, username, password) # checks if the username and pasw are correct 
            if success:
                st.session_state.logged_in = True
                st.session_state.username = username 
                st.rerun()
            else:
                st.error(message)

# registeration form
    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input("Insert a username")
            new_password = st.text_input("Choose a password (unique characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if confirm != new_password:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_username, new_password) # calls the function to register a user 
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()

