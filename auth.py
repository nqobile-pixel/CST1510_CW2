#Authentication for RepoScope App

#Library Imports 
from pathlib import Path
import bcrypt 
import pyotp 
import time 
import qrcode
import maskpass

#File paths to users.txt file and common_passwords.csv
USERS_FILE = Path(__file__).parent / "DATA" / "users.txt" 
COMMON_PASSWORDS_FILE=Path(__file__).parent/ "common_passwords.csv" 


# The user's plain text password is converted into a secure hash before saving it to users.txt
def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8") 
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt) #Hashes
    return hashed.decode("utf-8") 

#Comparison  of passwored hashes 
def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8")) #Actual comparison  of passwored hashes 


#Checks whether a username has already been registerd. Prevents two users from using same username 
def user_exists(username, path=USERS_FILE):
    """True if this username is already in the file."""
    try: 
        if not path.exists():
            return False
        with open(path, "r",encoding="utf-8") as file: #Opens the file using the utf 8 encoding specifically 
            for line in file:
                try:
                  stored_name, _ = line.strip().split(",", 1) #assumes that every line contains a comma separating usernam and password hash 
                  if stored_name.lower() == username.lower():
                        return True
                except ValueError: #Error handling in  case there is a record that doesn't match the specified format 
                    return False 

    except OSError: # File handling in case of a file-related error 
        return False

#User Registration 

#The password is accepted if :
# It contains at least 8 characters and at most 20 characters.
# It contains at least one digit.
# It contains at least one upper case alphabet.
# It contains at least one lower case alphabet.
# It contains at least one special character which includes !@#$%&*()-+=^.
# It doesn't contain any white space.


def register_user(username, password, path=USERS_FILE):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip() #removes whitespace automatically from the username 
    password = password.strip() #removes whitespace automatically from the password 

    #Username Checks: 
    if username == "" or "," in username:
        return False, "Username cannot be empty or contain a comma."
    if len(username) < 3 or  len(username)>20:
        return False, "Username must be between 3 and 20 characters."   

    #Password Checks 
    #The user's input password is compared to a list of common passwords and rejected if they match 
    try: 
        with open(COMMON_PASSWORDS_FILE, "r", encoding ="utf-8") as file:
                       for line in file:
                         if line.strip().lower() == password.strip().lower(): 
                            return False,"That password is too common, please choose another one "
    except OSError: #File handling in case of a file-related error 
                    return False,"Unable to access the common-password database. Registration is temporarily unavailable"
    try:
        if user_exists(username, path):
           return False, "That username is already taken."
    except OSError:#File handling in case of a file-related error 
           return False,"Unable to access the user database "

    #Password length check 
    if len(password) < 8 or len(password)>20:
        return False, "Password must be between 8 and 20  characters."
   
   #Password Complexity check 
   #Flags satrt as false, when it's relevent character is found it becomes true 

    has_digit =False
    has_upper =False 
    has_lower=False 
    has_special=False 
    accepted_strings = ("!@#$%^&*()-+=")

    for p in password :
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
    
    
       #This section hashes and saves the user details 
    try: 
        path.parent.mkdir(parents=True, exist_ok=True) #creates missing parent directories if they don't exist, and does not raise an error if the directory already exists.
        with open(path, "a", encoding="utf-8") as file: #appends, so exisitng users are kept 
            file.write(f"{username},{generate_hash(password)}\n")
        return True, "Registered. You can log in now."
    except OSError: #file handling in case of a file related error 
        return False, "Unable to save user details, please try later ."


#User authenitcation 
def login_user(username, password, path=USERS_FILE):
    """Check a username and password. Returns (True or False, a message)."""
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as file:
                for line in file:
                    try:
                        stored_name, stored_hash = line.strip().split(",", 1)
                    except ValueError:
                        continue #Skips the lines that don't follow the specified format 

                    if stored_name.lower() == username.strip().lower(): 
                        if is_valid_hash(password, stored_hash):#Verifying agianst password hash
                            return True, "Welcome back!"
                        break

    except OSError:
        return False, "Wrong username or password."




def main():
    """A small menu to try it out."""
    while True:
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")
        if choice == "3":
            print("Goodbye!")
            break
        if choice in ("1", "2"):
            name = input("Username: ")
            password = maskpass.askpass() #Hides passowrd whilst it's being typed 
           
            if choice == "1":
                ok, message = register_user(name, password)
                while not ok: #The while loop allows repeated password attempts 
                     print("No"  +  message)
                     password = maskpass.askpass()
                     ok,message=register_user(name,password)
            else:
                ok, message = login_user(name, password)
            print(("OK: " if ok else "NO: ") + message)

#Multi-factor authentication 
#Generating a random key 
def totp_random_key ():
    """Generates random alphanumeric keys everytime """
    key = pyotp.random_base32()
    return key 

#2 Connecting secret key to the user's account 
def totp_uri (key,username ):
     """Creates authentication URI wit the secret and acc info"""
     totp_auth = pyotp.totp.TOTP(
     key).provisioning_uri(
     name=username, #account name  shwon
     issuer_name='RepoScope') #app name shwon

     return (totp_auth)

#3 QR code 
def qr_code(totp_auth):
    """Generates and saves a QR code from the authentication URI."""
    totp_qr = qrcode.make(totp_auth)  
    totp_qr.save("qr_auth.png") #saving it 
    return totp_qr

def verify_totp(key, code):
    """Verifies the Google Authenticator code."""
    totp = pyotp.TOTP(key)
    return totp.verify(code, valid_window=1)
    
if __name__ == "__main__":
    main()


