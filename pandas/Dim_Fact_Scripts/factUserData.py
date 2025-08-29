import pandas as pd
import pandas as pd
from sqlalchemy import create_engine

db_url = "mysql+mysqlconnector://root:root@localhost:9090/energie"
engine = create_engine(db_url)

df = pd.read_csv(r"C:\Users\renau\Downloads\P6269_1_50_DMK_Sample_Elek.csv", sep=';')

df = df.drop(columns=["Warmtepomp_Indicator",'Elektrisch_Voertuig_Indicator', 'PV-Installatie_Indicator','Contract_Categorie'])

df= df.rename(columns={"EAN_ID":"UserKey"})
df["Datum"] = pd.to_datetime(df["Datum"])
df["DateKey"] = df["Datum"].dt.strftime("%Y%m%d").astype(int)

df["Datum_Startuur"] = pd.to_datetime(df["Datum_Startuur"])
df["TimeKey"] = df["Datum_Startuur"].dt.strftime("%H%M%S").astype(int)
df = df.drop(columns=["Datum",'Datum_Startuur'])

chunksize = 10000

for i in range(0, len(df), chunksize):
    df.iloc[i:i+chunksize].to_sql("FactUserData", engine, if_exists="append", index=False)
