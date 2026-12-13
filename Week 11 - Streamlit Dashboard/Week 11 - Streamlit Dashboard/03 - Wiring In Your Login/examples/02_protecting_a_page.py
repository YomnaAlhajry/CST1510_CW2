"""
PROTECTING A PAGE
====================
Everything below the login gate is invisible until session_state says
otherwise - the same idea a real multi-page app uses on every page.
Run:  streamlit run 02_protecting_a_page.py
"""

import streamlit as st
from require import require_login


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# if logged in, show the protected dashboard and stop the script so nothing else runs
if st.session_state.logged_in:
    st.title("Protected Dashboard")
    st.write("If you can see this, session_state.logged_in is True.")   
    st.stop()     # <- everything after this line never runs


# --- 1. A fake login toggle, standing in for a real form -----------------
# In your project this becomes Topic 3's example 1 - a real bcrypt check.
"""if st.sidebar.button("Log in (demo)"):
    st.session_state.logged_in = True
if st.sidebar.button("Log out (demo)"):
    st.session_state.logged_in = False"""
# register and login forms
st.header("Register")
new_username = st.text_input("Choose a username")
new_password = st.text_input("Choose a password", type="password")
if st.button("Register"):
    st.success("Registration successful! You can now log in.")

st.header("Login")
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if st.button("Log in"):
    if username == "user123" and password == "pass123":  # Replace with your own logic for checking credentials
        st.session_state.logged_in = True
    else:
        st.error("Invalid username or password.")
# --- 2. The gate - nothing past this point renders for a logged-out user ---

require_login()

st.title("Protected Dashboard")
st.write("If you can see this, session_state.logged_in is True.")


# --- 3. In a real multi-page app, every page file starts with this same
# check - each page is its own script, so each one needs its own gate.
# Streamlit's own newer st.login()/st.user (OIDC-based) can do this for you
# against a real identity provider - worth knowing exists, even though this
# module builds the check by hand to actually understand it.


# --- TRY IT ------------------------------------------------------------------
# 1. Run this, click "Log in (demo)", and confirm the dashboard appears.
# 2. Click "Log out (demo)" and confirm st.stop() hides it again.
# 3. Explain, in one sentence, what st.stop() actually does to the rest of
#    the script.
