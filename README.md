<div align="center">

<img src="assets/reposcope_icon.png" alt="RepoScope logo" width="140">

# RepoScope

**A Streamlit dashboard for exploring GitHub repositories, built for students and developers who want to see which projects and languages are most active.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Report a Bug](https://github.com/nqobile-pixel/CST1510_CW2/issues)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

RepoScope lets a user log in and explore data about the public repositories of the `python` organisation on GitHub: how many stars and forks each one has, which programming languages are used the m how many issues are still open. The data comes from the [GitHub REST API](https://docs.github.com/en/rest/repos/repos#list-organization-repositories) (`GET /orgs/python/repos`), is saved to a CSV file, cleaned with pandas and then loaded into a SQLite database that the app reads from. The app also has an AI chat page where you can ask questions about the data in plain English.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords and a live password strength meter
- **Two-factor authentication** – optional Google Authenticator codes (TOTP), set up from the profile page with a QR code after login 
- **SQLite database** – full CRUD on users and repository records using parameterised queries
- **Data page** – search any column and sort the table
- **Dashboard page** – headline metrics (repositories, stars, forks), a language chart, sidebar filters and charts
- **Manage page** – add a row, edit a value or delete a row
- **Profile page** – update personal details and turn two-factor authentication on or off
- **AI chat page** – ask questions about the data using a model on Groq (through the OpenAI Python library)
- **External data** – fetched from the GitHub API with `fetch_data.py` and loaded with `load_data.py`

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ (developed on Python 3.14) |
| Web app | Streamlit |
| Database | SQLite (`sqlite3` module) |
| Security | bcrypt, pyotp, qrcode, Streamlit secrets |
| Data | pandas, requests |
| AI | Groq API (`openai/gpt-oss-20b`) via the `openai` library |
| Testing | pytest |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/nqobile-pixel/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data from the GitHub API
python load_data.py                # load it into the database
streamlit run main.py
```

The app opens at `http://localhost:8501`. Run `streamlit run main.py` from the project folder (the one containing `main.py`) so the imports work.

### Configuration

The AI page needs an API key. Create a free key at [console.groq.com](https://console.groq.com) and store it in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
AI_API_KEY = "your-key-here"
```

The app also accepts the key as an environment variable called `AI_API_KEY`. Without a key, every other page still works and the AI page just shows instructions.

## Usage

1. **Register** a new account on the Home page, then **log in**.
2. Open the **Data** page to search and sort the repositories.
3. Open the **Dashboard** page to see the metrics and charts. Use the sidebar to change the grouping and filter values.
4. Open the **Manage** page to add, edit or delete rows.
5. Open **Ask AI** to ask questions such as "Which language is used by the most repositories?".
6. Open **YourProfile** to edit your details or set up Google Authenticator.

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Ask AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (login / register / home)
├── pages/
│   ├── 1_Data.py        # Search and sort the data
│   ├── 2_Dashboard.py   # Metrics, filters and charts
│   ├── 3_Manage.py      # Add, edit and delete rows
│   ├── 4_Ask_AI.py      # AI chat assistant
│   └── 5_YourProfile.py # Profile details and two-factor setup
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # User registration, login and profile functions
│   ├── auth.py          # Two-factor authentication (TOTP) helpers
│   ├── session.py       # Login state and page protection
│   ├── records.py       # CRUD functions for the repository records
│   └── ai.py            # Builds the data summary and calls the AI service
├── tests/
│   └── test_project.py  # pytest tests (no network needed)
├── assets/              # Logo
├── DATA/                # Raw CSV and the SQLite file (app.db is not committed)
├── fetch_data.py        # Downloads data from the GitHub API
├── load_data.py         # Loads the CSV into SQLite
├── .streamlit/
│   ├── config.toml      # Theme
│   └── secrets.toml     # API key (not committed)
├── requirements.txt
├── .gitignore
└── README.md
```

## Testing

```bash
python -m pytest
```

The tests use a temporary database for every test, and a fake AI client, so they need no internet connection or API key. They cover registration and login, wrong passwords, duplicate usernames, password hashing, the record CRUD functions, blocking an unknown column name (SQL injection attempt) and the AI helper functions.

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- Login errors give the same message for a wrong username or a wrong password.
- All SQL values use **parameterised queries** (`?` placeholders). Column names, which cannot be parameterised, are checked against the real column list first.
- Two-factor authentication uses time-based one-time passwords (TOTP), so a stolen password alone is not enough to log in.
- API keys are kept in `.streamlit/secrets.toml` or an environment variable, and `.streamlit/` is listed in `.gitignore`.
- Protected pages call `require_login()`, which checks `st.session_state` and stops the page for logged-out users.

## Known Limitations

- Only the first 100 repositories are downloaded, because `fetch_data.py` makes a single request and does not follow the API's pagination.
- Any logged-in user can edit or delete rows on the Manage page. The `role` column is stored but not used to restrict access yet.
- The AI sends a summary and a sample of the rows to the Groq service, so it should not be used with private data.

## Author

**Nqobile Mpofu** · M01115261 · [GitHub](https://github.com/nqobile-pixel)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [GitHub REST API](https://docs.github.com/en/rest) – public repositories of the [python organisation](https://github.com/python)
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [PyOTP](https://pyauth.github.io/pyotp/), [qrcode](https://pypi.org/project/qrcode/), [requests](https://requests.readthedocs.io/), [OpenAI Python library](https://github.com/openai/openai-python)
- **AI service:** [Groq](https://console.groq.com/docs/openai) provides the model used on the Ask AI page
- **Generative AI:** Claude (Anthropic) was used to help debug errors (for example import and merge problems). 