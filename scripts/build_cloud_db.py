import pandas as pd
import sqlite3
from sqlalchemy import create_engine

# Connect to your local MySQL (replace YOUR_MYSQL_PASSWORD)
mysql_engine = create_engine('mysql+mysqlconnector://root:2s3k4m5s@localhost:3306/uidai_warehouse')

# Pull 100,000 clean rows for fast cloud hosting
df = pd.read_sql("SELECT * FROM fact_auth_logs LIMIT 100000", mysql_engine)

# Save into a portable SQLite database
sqlite_conn = sqlite3.connect("auth_cloud.db")
df.to_sql("fact_auth_logs", sqlite_conn, if_exists="replace", index=False)
sqlite_conn.close()

print("Saved auth_cloud.db successfully!")
