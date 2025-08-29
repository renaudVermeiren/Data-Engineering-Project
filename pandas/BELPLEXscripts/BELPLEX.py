import os
import pandas as pd
from sqlalchemy import create_engine

# Basisdirectory bepalen (map waar het script staat)
base_dir = os.path.dirname(os.path.abspath(__file__))

# Relatief pad naar de CSV
csv_bestand = os.path.join(base_dir, "belpex_data.csv")

# Controleer of bestand bestaat
if not os.path.exists(csv_bestand):
    raise FileNotFoundError(f"Bestand niet gevonden: {csv_bestand}")

# Databaseconfiguratie
server = "server"
database = "db"
username = "username"
password = "pwd"
driver = "ODBC Driver 17 for SQL Server"

# Connectie maken via SQLAlchemy
engine = create_engine(f"mssql+pyodbc://{username}:{password}@{server}/{database}?driver={driver}")

# CSV inlezen en naar SQL schrijven
df = pd.read_csv(csv_bestand)
df.to_sql("FactBelpex", engine, if_exists="append", index=False)

print("Data succesvol weggeschreven naar FactBelpex!")
