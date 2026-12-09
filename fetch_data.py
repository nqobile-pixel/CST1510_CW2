from pathlib import Path
import pandas as pd
import requests

#Settings 
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


URL = "https://api.github.com/orgs/python/repos"
PARAMS = {"per_page": 100}
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)

RENAME = { "stargazers_count": "stars",
    "forks_count": "total_forks", 
    "open_issues_count": "total_open_issues",
    "html_url": "repo_url"
}                       # ugly column name -> short column name
KEEP =["id", "language", "full_name", "total_forks", "repo_url","description","private","created_at","total_open_issues","stars"]                         # the columns you want, e.g. ["country", "continent", "cases"]
MUST_HAVE = ["full_name"]                    # drop any row that is empty in these columns
#Creates the path where the raw.csv file will be  saved
RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

#The functions 
#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something is  wrong."""
    #Checks that the URL is a non-empty string and starts with "http"
    if not isinstance(url, str) or url.strip() == "" or not url.startswith("http"): 
        print("Invalid URL provided.")
        return None #Stops execution and returns None if the URL is invalid
    
    #Checks that the parameters are a dictionary
    if not isinstance(params, dict):
        print("Invalid parameters provided. Expected a dictionary.")
        return None
    try:
    #Make the GET request to the API with a timeout of 15 seconds
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    #Error handling: Catches any request exceptions and prints an error message
    except requests.RequestException as error:
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
# Checks if data was successfully received from get_data
    if data is None:
        print("No data to process.")
        return pd.DataFrame()  # Returns an empty DataFrame if data is None
   
# If a records key is provided, the API response should be a dictionary
    if records_key:
         if not isinstance (data,dict):
             print ("Invalid data format, excpevted a dictionary ")
             return pd.DataFrame()

# Checks whether the specified records key exists in the dictionary
         if records_key not in data:
            print(f"Records key '{records_key}' not found in the data.")
            return pd.DataFrame()  # Return an empty DataFrame if the key is missing
 # Checks that the records are stored in a list        
         if not isinstance(records, list):
            print("Invalid records format, expected a list.")
            return pd.DataFrame()  # Return an empty DataFrame if records is not a list
         
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b

        

def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME) #Renaming the og colums using the RENAME dictionary
    mising_columns= [] #empty list to store missing columns
#Looping through the colums the check if the colums specified actually exist 
    for column in KEEP:
        if column not in df.columns:
            mising_columns.append(column) #Adds missing colums to the list 
   
#If any of the required columns are missing,  a message is printed and return None   
    if mising_columns:
        print(f"Missing columns: {mising_columns}")
        return None 
    
    df= df.drop_duplicates(subset=["id"]) #removes duplicate rows based on the "id" column since it is a unique identifier for each record
    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    return df #returns clean df


def save_data(df, path):
    """Save the table as a CSV file."""
    #Checks if df is None or empty
    if df is None or df.empty: 
        print("No data to save.")
        return
     #checks if path is a Path object
    if not isinstance(path, Path):
        print("Invalid path provided. Expected a pathlib.Path object.")
        return
    try:
       path.parent.mkdir(parents=True, exist_ok=True) #parents=True creates any missing parent directories
       df.to_csv(path, index=False)
       print(f"Saved {len(df)} rows to {path}")
    # Error handling: Catches any OSError exceptions (like permission issues) and prints an error message
    except  OSError as error: #catching permission and OS errors
        print(f"Could not save the CSV. Error: {error}")


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)