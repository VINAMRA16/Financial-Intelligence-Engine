import requests
import pandas as pd 
import mysql.connector
import time 
import os 
from dotenv import load_dotenv
import schedule

load_dotenv()

def extract_crypto_market():

    master_list = []
    page_num = 1 

    while page_num <= 4:

        url = f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&per_page=250&page={page_num}"

        max_retries = 5
        attempt = 1
        success = False
        page_data = None

        while attempt <= max_retries:
            print(f"📡 Page {page_num} | Attempt {attempt}: Knocking on the API door...")
            response = requests.get(url)

            if response.status_code == 200:
                print(f"✅ Access Granted to Page {page_num}!")
                page_data = response.json()
                success = True
                break

            elif response.status_code in [429, 500, 502, 503]:
                wait_time = attempt * 5
                print(f"⚠️ Server overload (Code {response.status_code}). Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                attempt += 1

            else:
                raise Exception(f"❌ Fatal Crash: Code {response.status_code}")
            
        if not success:
            print("❌ Max retries exceeded")
            break

        master_list.extend(page_data)

        page_num += 1

    return master_list

def transform_data(crypto):

    clean_list = []

    for crr in crypto:
        clean_list.append({
            'Crypto_ID': crr.get('id'),
            'Symbol': crr.get('symbol'),
            'Current_Price': crr.get('current_price'),
            'Market_Cap':crr.get('market_cap'),
            'All_Time_High': crr.get('ath')
        })

    df = pd.DataFrame(clean_list)

    df = df.dropna(subset=['Current_Price'])

    df['Discounted_Price'] = ((df['All_Time_High'] - df['Current_Price']) / df['All_Time_High']) * 100

    df = df.sort_values(by='Discounted_Price', ascending = False)

    # df = df.to_csv("CRYPTO_BACKUP.csv",index= False,float_format= "%.2f")
    # print("BACKUP HAS BEEN CREATED SUCCESSFULLY")

    return df

def load_data(df):

    db_conn = mysql.connector.connect(
        host = os.getenv('DB_HOST'),
        user = os.getenv('DB_USER'),
        password = os.getenv('DB_PASS')
    )

    cursor = db_conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS Financial_Intelligence")
    cursor.execute("USE Financial_Intelligence")

    cursor.execute("""CREATE TABLE IF NOT EXISTS Crypto_Assets(
                   Crypto_ID VARCHAR(255) PRIMARY KEY,
                   Symbol VARCHAR(255),
                   Current_Price FLOAT,
                   Market_Cap BIGINT,
                   All_Time_High FLOAT,
                   Discounted_Price FLOAT
                   )""")
    
    cursor.execute("TRUNCATE TABLE Crypto_Assets")

    records = [tuple(row) for row in df.to_numpy()]

    insert_query = "INSERT IGNORE INTO Crypto_Assets(Crypto_ID,Symbol,Current_Price,Market_Cap,All_Time_High,Discounted_Price) VALUES (%s,%s,%s,%s,%s,%s)"

    cursor.executemany(insert_query,records)

    db_conn.commit()
    cursor.close()
    db_conn.close()
    print("DATA LOADED AND CONNECTION CLOSED")

def run_pipeline():

    try:
        raw_data = extract_crypto_market()
        clean_df = transform_data(raw_data)
        load_data(clean_df)

        print("PIPELINE EXECUTED SUCCESSFULLY")

    except Exception as e:
        print(f"PIPELINE CRASHED WITH {e}")

if __name__ == "__main__":

    schedule.every().day.at("16:13").do(run_pipeline)

    print("🤖 Automation Engine activated. Sleeping until 06:00...")
    
    # 3. The Infinite Waiting Room
    while True:
        schedule.run_pending() # Checks if it's time to run any jobs
        time.sleep(60)