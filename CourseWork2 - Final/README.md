# CST1510 CW2 Final: AI & Data Science and Cybersecurity 

## Overview:
This final project is a multipage Streamlit web application developed using Python. It allows the users to 
register, log in, and log out to explore synthetic datasets related to the development of technology and 
education in the UAE and worldwide cybersecurity incidents. Each domain has its own data page, dashboard, CRUD
operations (manage data), and AI chatbot.

**Data:** AI generated synthetic datasets for UAE technology and education development (70 records), and worldwide cybersecurity incidents (120 records).

## Features

- Register, Login, and log out.
- View and filter data.
- Dashboards with graphs and metrics.
- Add, update, and delete database records.
- Ask AI chatbots questions about datasets.

## Run it

Open the project folder in VS Code and run:

```powershell
python -m pip install -r requirements.txt
python load_data.py         # put data in the database 
streamlit run main.py       # start the app
```

To use the Ask AI page, add your API key to `.streamlit/secrets.toml`. Never upload this file to github.

**Testing:** Log in, check the Data and Dashboard tabs, and test adding, updating, and deleting a record. Test the AI chatbot by asking questions about the datasets.

## What is in it

| File / Folder | Purpose |
|---|---|
| `fetch_data.py` | script from Week 10 for fetching data. |
| `load_data.py` | loads the CSV datasets into SQLite. |
| `main.py` | registration, login, and logout. |
| `pages/` | AI & Data Science and Cybersecurity pages. |
| `app_model/db.py` | connects to the SQLite database. |
| `app_model/schema.py` | creates the database tables. |
| `app_model/users.py` | password hashing, register, login, user SQL. |
| `app_model/records.py` | read, search, add, edit and delete the data. |
| `app_model/ai.py` | asks the AI about the data. |
| `DATA/` | contains the synthetic CSV datasets. |
| `requirements.txt` | lists the required Python libraries. |
| `.streamlit/config.toml` | contains the website theme settings. |
