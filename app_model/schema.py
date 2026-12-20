
def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            date_of_birth TEXT,
            gender TEXT,
            profile_picture TEXT,
            totp_secret TEXT,
            totp_enabled INTEGER DEFAULT 0
        )
    """)

    conn.commit()


def add_totp_columns(conn):
    """Add Google Authenticator and missing profile columns if they don't exist."""
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(users)")
    existing_columns = [column[1] for column in cur.fetchall()]

    new_columns = {
        "first_name": "TEXT",
        "last_name": "TEXT",
        "email": "TEXT",
        "phone": "TEXT",
        "date_of_birth": "TEXT",
        "gender": "TEXT",
        "profile_picture": "TEXT",
        "totp_secret": "TEXT",
        "totp_enabled": "INTEGER DEFAULT 0"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cur.execute(
                f"ALTER TABLE users ADD COLUMN {column} {data_type}"
            )

    conn.commit()
