import pandas as pd
from sqlalchemy import create_engine

# Stel de databaseverbinding in (bijvoorbeeld met SQL Server)
# Gebruik de juiste database URL en logingegevens
db_url = "mssql+pyodbc://username:password@server/database?driver=ODBC+Driver+17+for+SQL+Server"

# Maak een verbinding naar de database
engine = create_engine(db_url)

# Definieer de headers (kolomnamen) voor de FactBelasting tabel
columns = [
    "BelastingKey",
    "start_dateKey",
    "end_dateKey",
    "Energiebijdrage",
    "accijns_verbruik_tussen_0_en_3000_kWh",
    "accijns_verbruik_tussen_3000_en_20000_kWh",
    "accijns_verbruik_tussen_20000_en_50000_kWh",
    "accijns_verbruik_tussen_50000_en_100000_kWh",
    "bijdrage_energiefond_residentiël",
    "bijdrage_energiefond_niet_residentiël"
]

# Maak een lege DataFrame met alleen de headers
df_empty = pd.DataFrame(columns=columns)

# Controleer de DataFrame (lege DataFrame met alleen de kolomnamen)
print(df_empty)

# Schrijf de lege DataFrame naar de FactBelasting tabel in de DWH
df_empty.to_sql('FactBelasting', con=engine, if_exists='replace', index=False)

print("Tabel FactBelasting is aangemaakt met alleen de kolomnamen.")
