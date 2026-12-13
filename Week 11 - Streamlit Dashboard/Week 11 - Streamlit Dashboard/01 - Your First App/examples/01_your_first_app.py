"""
YOUR FIRST APP
================
Not a script you run with `python` - a page you run with `streamlit run`.
Run:  streamlit run 01_your_first_app.py
"""
import pandas as pd
import streamlit as st


#st.write("A dashboard someone can open without running any Python themselves.")  # AI / Data Science

# --- TRY IT ------------------------------------------------------------------
# 1. Run this file with `streamlit run 01_your_first_app.py` and watch it
#    open in your browser.
#python -m streamlit run "Week 11 - Streamlit Dashboard\Week 11 - Streamlit Dashboard\01 - Your First App\examples\01_your_first_app.py"
# 2. Add your own st.title() and two st.write() calls below the existing ones.
st.title("Y's Book Dashboard")
st.write("This app monitors real repository data.")
st.write("This dashboard displays information about books.")
st.title("Widgets - text_input, Button, slider usage")

number = st.slider("Select a number", 5, 20, 10)    # creates a slider 
st.write("The value:", number)    # displays the current value of the slider


if "count" not in st.session_state:
    st.session_state.count = 0          # creates a counter for the number of times the button is clicked

name = st.text_input("Enter your name: ") # text input widget

if st.button("Press Here"):
    st.session_state.count += 1         # increases the counter by 1 each time the button is clicked

st.write("Name: ", name)  # shows the name entered in the text input widget
st.write("Total clicks:", st.session_state.count)  # displays the current value of the counter

# create a sample DataFrame
df = pd.DataFrame({
    "Book": ["The Hunger Games", "Mockingjay", "To Kill a Mockingbird", "1984", "Brave New World"],
    "Author": ["Suzanne Collins", "Suzanne Collins", "Harper Lee", "George Orwell", "Aldous Huxley"],
    "Year": [2008, 2012, 1960, 1949, 1932],
    "Available": [True, True, False, True, True]
})

st.dataframe(df)              # displays the interactive, sortable DataFrame

unavailable_books = (~df["Available"]).sum()   # counts the number of unavailable books
st.metric("Unavailable Books: ", unavailable_books)

# displays status message
if unavailable_books == 0:
    st.success("All books are available")
else:
    st.warning(f"{unavailable_books} book(s) are not available")

# slider to filter books by year
year_threshold = st.slider("Filter books by year:", 1930, 2025, 2000)
search = st.text_input("Search for a book by title:")   # text input for book search

filtered_df = df[
                (df["Year"] > year_threshold) &
                (df["Book"].str.contains(search, case=False, na=False))
    ]  # filters the DataFrame based on the selected year threshold and search term

st.write("Filtered Books")
st.dataframe(filtered_df)  # displays the filtered DataFrame

# challange topic two
st.subheader("Filter books by Year and Author.")
select_author = st.selectbox("Select an author:", df["Author"].unique())  # dropdown to select an author
select_year = st.slider("Select a year:", 1930, 2025, 2000)  # slider to select a year

# adding both filters to the DataFrame
filtered_df2 = df[
    (df["Year"] > select_year) &
    (df["Author"] == select_author)
]
st.metric("Books Matched: ", len(filtered_df2))  # displays the number of books matched
st.dataframe(filtered_df2)  # displays the filtered DataFrame
