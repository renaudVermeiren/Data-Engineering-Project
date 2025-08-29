import numpy as np
import pandas as pd
from sqlalchemy import create_engine

#Datawarehouse instellingen
server = "server"
db = "db"
username = "username"
pwd = "pwd"

#engine maken met pyodbc als driver
engine = create_engine(f"mssql+pyodbc://{username}:{pwd}@{server}/{db}?driver=ODBC+Driver+17+for+SQL+Server")

df = pd.DataFrame(columns=["ContractKey", "typeContract", "leverancierNaam"])

df = df.astype({"ContractKey": "int", "typeContract": "string", "leverancierNaam": "string"})

table_name = "DimContract"
df.to_sql(table_name, engine, if_exists="replace", index=False)

# print(df.head())