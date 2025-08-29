import pandas as pd
import pandas as pd
from sqlalchemy import create_engine

df = pd.read_csv(r"C:\Users\renau\Downloads\P6269_1_50_DMK_Sample_Elek.csv", sep=';')
df_unique = df.drop_duplicates(subset=["EAN_ID", "Warmtepomp_Indicator"])
df = df_unique.drop(columns=["Datum",'Datum_Startuur', 'Volume_Afname_kWh','Volume_Injectie_kWh'])
df= df.rename(columns={"EAN_ID":"UserKey","PV-Installatie_Indicator":'PV_Installatie_Indicator'})

t="mssql+pyodbc://renaud:root@localhost:1433/energie?driver=ODBC+Driver+17+for+SQL+Server"

engine = create_engine(t)
df.to_sql("DimUser", engine, if_exists="append", index=False)