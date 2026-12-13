# your code here
import streamlit as st

st.title("User Registration")
with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Login")
if submitted:
    st.success(f"Logged in as {username}.")