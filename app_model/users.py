import sqlite3
import bcrypt
import re
from pathlib import Path

COMMON_PASSWORDS_FILE=Path(__file__).parent/ "common_passwords.csv"


# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------



def add_user(
    conn, username, password_hash, role="user",
    first_name=None, last_name=None, email=None,
    phone=None, date_of_birth=None, gender=None
):
    """Insert a new user into the database."""
    cur = conn.cursor()

    # New user's information is inserted into the database
    cur.execute("""
        INSERT INTO users (
            username, password_hash, role,
            first_name, last_name, email,
            phone, date_of_birth, gender
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        username, password_hash, role,
        first_name, last_name, email,
        phone, date_of_birth, gender
    ))

    conn.commit()



def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()

def get_user_by_id(conn, user_id):
    """Retrieve a user's information using their database ID."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cur.fetchone()


def update_profile(
    conn, user_id, first_name, last_name,
    email, phone, profile_picture=None
):
    """Update a user's personal profile information."""

    cur = conn.cursor()

    cur.execute("""
        UPDATE users
        SET first_name = ?,
            last_name = ?,
            email = ?,
            phone = ?,
            profile_picture = COALESCE(?, profile_picture)
        WHERE id = ?
    """, (
        (first_name or "").strip(),
        (last_name or "").strip(),
        (email or "").strip(),
        (phone or "").strip(),
        profile_picture,
        user_id
    ))

    conn.commit()


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------


#User Registration 

#The password is accepted if :
# It contains at least 8 characters and at most 20 characters.
# It contains at least one digit.
# It contains at least one upper case alphabet.
# It contains at least one lower case alphabet.
# It contains at least one special character which includes !@#$%&*()-+=^.
# It doesn't contain any white space.


def register_user(
    conn, new_username, new_password,
    first_name=None, last_name=None, email=None,
    phone_number=None, date_of_birth=None, gender=None
):
    """Add a new user. Returns (True or False, a message)."""
    new_username = new_username.strip() #removes whitespace automatically from the username 

    #Username Checks: 
    if new_username == "" or "," in new_username:
        return False, "Username cannot be empty or contain a comma."
    if len(new_username) < 3 or  len(new_username)>20:
        return False, "Username must be between 3 and 20 characters."   

    #Password Checks 
    #The user's input password is compared to a list of common passwords and rejected if they match 
    try: 
        with open(COMMON_PASSWORDS_FILE, "r", encoding ="utf-8") as file:
            for line in file:
                if line.strip() and line.strip().lower() == new_password.lower(): 
                    return False,"That password is too common, please choose another one "
    except OSError: #File handling in case of a file-related error 
        return False,"Unable to access the common-password database. Registration is temporarily unavailable"

    if get_user(conn, new_username) is not None:
        return False, "That username is already taken."

    #Password length check 
    if len(new_password) < 8 or len(new_password)>20:
        return False, "Password must be between 8 and 20  characters."

    #Password cannot contain white space
    if any(p.isspace() for p in new_password):
        return False, "Password cannot contain spaces."
   
    #Password Complexity check 
    #Flags start as false, when it's relevant character is found it becomes true 

    has_digit =False
    has_upper =False 
    has_lower=False 
    has_special=False 
    accepted_strings = ("!@#$%^&*()-+=")

    for p in new_password :
        if p.isdigit():
            has_digit=True
        if p.isupper():
            has_upper=True
        if p.islower():
            has_lower=True
        if p in accepted_strings:
            has_special=True

    #Outputs what is required if the flags are still false   
    if has_digit==  False:
            return False,"Password should have at least one digit "
    if has_upper == False:
            return False,"Pasword should have at least one upper case alphabet"
    if has_lower == False:
            return False,"Password should have at least one lowecase alphabet "
       
    if has_special == False:
            return False,"Password should contain at least one special character (!@#$%^&*()-+)"

    # Generate secure hashes
    password_hash = generate_hash(new_password)

    try:
        add_user(
            conn, new_username, password_hash,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone_number,
            date_of_birth=str(date_of_birth),
            gender=gender,
        )

    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registration successful!"


#User authentication 
def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."      # same message for both problems


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added


def regex(password):
    score = 0

    # at least 8 characters
    if len(password) >= 8:
        score += 1
    if re.search(r"[A-Z]", password): #Uppercase
        score += 1
    if re.search(r"[a-z]", password): #Lowercase
        score += 1
    if re.search(r"[0-9]", password): #number 
        score += 1
    if re.search(r"[^a-zA-Z0-9]", password): #special character 
        score += 1

   #Score Classification 
    if score <= 2:
        return "Weak"
    elif score <= 4:
        return "Medium"
    else:
        return "Strong"

def save_totp_secret(conn, user_id, secret):
    """Save the user's Google Authenticator secret."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET totp_secret = ? WHERE id = ?",
        (secret, user_id)
    )
    conn.commit()


def enable_totp(conn, user_id):
    """Enable two-factor authentication for a user."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET totp_enabled = 1 WHERE id = ?",
        (user_id,)
    )
    conn.commit()

def reset_totp(conn, user_id):
    """Reset a user's two-factor authentication setup."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET totp_secret = NULL, totp_enabled = 0 WHERE id = ?",
        (user_id,)
    )
    conn.commit()