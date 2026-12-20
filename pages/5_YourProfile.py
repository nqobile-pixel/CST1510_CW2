
import streamlit as st
from app_model.users import reset_totp
from app_model.db import connect_database
from app_model.users import (
    get_user,
    update_profile,
    save_totp_secret,
    enable_totp
)
from app_model.session import require_login
from app_model.auth import totp_random_key, totp_uri, qr_code, verify_totp

st.set_page_config(page_title="My Profile", layout="wide")
require_login()

# Getting the current user's information
username = st.session_state["username"]
conn = connect_database()
user = get_user(conn, username)

# Adding a check to make sure the user actually exists
if user is None:
    st.error("User profile could not be found.")
    conn.close()
    st.stop()

st.title("My Profile")
st.write("View and update your personal information.")

st.subheader(f"Welcome, {user[4]}!")  # For first name

# Getting the personal information
st.subheader("Personal Information")

with st.form("profile_form"):

    first_name = st.text_input("First Name", value=user[4] or "")
    last_name = st.text_input("Last Name", value=user[5] or "")
    email = st.text_input("Email Address", value=user[6] or "")
    phone = st.text_input("Phone Number", value=user[7] or "")

    save = st.form_submit_button("Save Changes")

if save:  # Checks if the user clicked the button
    update_profile(
        conn,
        user[0],  # Database ID
        first_name,
        last_name,
        email,
        phone
    )

    st.success("Your profile has been updated!")

# Two-factor authentication
st.divider()
st.subheader("Two-Factor Authentication")

if user[12]:
    st.info("Two-factor authentication is already enabled.")

else:
    st.info("Two-factor authentication is currently disabled.")

    if not user[11]:
       if st.button("Set up Google Authenticator", key="setup_totp"):
          secret = totp_random_key()
          save_totp_secret(conn, user[0], secret)
          st.rerun()

    else:
        uri = totp_uri(user[11], username)
        qr_image = qr_code(uri)

        st.write("Scan this QR code using Google Authenticator.")
        st.image(qr_image, width=250)  # QR code for scanning

        code = st.text_input("Enter your Google Authenticator code")

        if st.button("Verify"):
            if verify_totp(user[11], code):
                enable_totp(conn, user[0])
                st.success("Two-factor authentication enabled!")
                st.rerun()
            else:
                st.error("Invalid code. Please try again.")


if st.button("Reset 2FA setup"):
    reset_totp(conn, user[0])
    st.success("2FA setup has been reset.")
    st.rerun()

conn.close()