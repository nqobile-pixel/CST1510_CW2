
import streamlit as st
from datetime import date
from pathlib import Path
from app_model.db import connect_database
from app_model.schema import create_user_table, add_totp_columns
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
from app_model.users import regex
from app_model.auth import verify_totp


st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)
add_totp_columns(conn)

# Login/Register Page layout and Logo
if not st.session_state["logged_in"]:

    left_col, right_col = st.columns([1, 1])

    with left_col:
        st.title("RepoScope")
        logo_path = Path(__file__).parent / "assets" / "reposcope_icon.png"
        st.image(str(logo_path), width=180)

        st.subheader("GitHub Analysis Dashboard")
        st.write(
            "Explore GitHub repositories, analyse development "
            "activity and discover programming trends."
        )

    with right_col:
        st.title("Welcome Back")
        st.write("Log in to access your dashboard.")


if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")

    if st.button("Log out"):
        log_out()
        st.rerun()

else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        # Check the username and password
        if submitted:
            ok, message = login_user(conn, username, password)

            if ok:
                user = get_user(conn, username.strip())

                # Check whether two-factor authentication is enabled
                if user[12] == 1:
                    st.session_state["pending_2fa_username"] = user[1]
                    st.rerun()

                else:
                    log_in(user[1], user[3])
                    st.rerun()

            else:
                st.error(message)

        # Request the Google Authenticator code
        if "pending_2fa_username" in st.session_state:
            pending_user = get_user(
                conn, st.session_state["pending_2fa_username"]
            )

            code = st.text_input("Enter your Google Authenticator code")

            if st.button("Verify code"):
                if pending_user and verify_totp(pending_user[11], code):
                    log_in(pending_user[1], pending_user[3])
                    del st.session_state["pending_2fa_username"]
                    st.rerun()

                else:
                    st.error("Invalid authentication code.")

    with register_tab:

        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        gender = st.radio(
            "Gender",
            ("Male", "Female", "Non-binary", "I'd prefer not to say")
        )
        email = st.text_input("Email address")
        phone_number = st.text_input("Phone number", key="register_phone")
        st.write("Phone number entered:", repr(phone_number))
        new_username = st.text_input("Choose a username")
        new_password = st.text_input(
            "Choose a password (8+ characters)", type="password"
        )

        # Allowing the date to date back to 1990
        date_of_birth = st.date_input(
            "Date of birth",
            value=None,
            min_value=date(1900, 1, 1),
            max_value=date.today(),
        )

        # Regex Strength meter
        if new_password:
            strength = regex(new_password)

            if strength == "Weak":
                st.progress(0.3, text="Weak password")
                st.markdown(
                    "<p style='color:red;'>Weak</p>",
                    unsafe_allow_html=True
                )

            elif strength == "Medium":
                st.progress(0.6, text="Medium password")
                st.markdown(
                    "<p style='color:orange;'>Medium</p>",
                    unsafe_allow_html=True
                )

            else:
                st.progress(1.0, text="Strong password")
                st.markdown(
                    "<p style='color:green;'>Strong</p>",
                    unsafe_allow_html=True
                )

        confirm = st.text_input("Confirm password", type="password")

        # Validation and registration
        if st.button("Register"):

            # Check that all required fields have been completed
            if not all([
                first_name, last_name, email, date_of_birth,
                gender, new_username, new_password, phone_number
            ]):
                st.error("Please fill in all required fields.")

            # Check that both passwords match
            elif new_password != confirm:
                st.error("The two passwords do not match.")

            else:
                # Register the user
                ok, message = register_user(
                    conn, first_name, last_name, email, phone_number,
                    date_of_birth, gender, new_username, new_password,
                )

                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()

