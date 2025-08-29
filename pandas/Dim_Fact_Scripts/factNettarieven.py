import pandas as pd
from sqlalchemy import create_engine

df = pd.read_csv(r"C:\Users\renau\Downloads\Distributiekosten.csv", sep=',')
df = df.rename(columns={"Intercommunale":"naam"})
df["NettarievenKey"] = range(1, len(df)+1)
inter = df["naam"].unique()
inter = pd.DataFrame(inter, columns=['naam'])
inter["NetbeheerderKey"] = range(1, len(inter) + 1)
name_to_id = dict(zip(inter["naam"], inter["NetbeheerderKey"]))

df["netbeheerderKey"]= df["naam"].map(name_to_id)

df["Van"] = pd.to_datetime(df["Van"], format="%d/%m/%Y")
df["Van"] = df["Van"].dt.strftime("%Y%m%d").astype(int)
df["Tot"] = pd.to_datetime(df["Tot"], format="%d/%m/%Y")
df["Tot"] = df["Tot"].dt.strftime("%Y%m%d").astype(int)
df =df.rename(columns={"Van":"start_dateKey","Tot":"end_dateKey"})
df = df.drop(columns=['naam'])

t="mysql+mysqlconnector://root:root@localhost:9090/energie"

#engine maken met pyodbc als driver
engine = create_engine(t)
df.to_sql("FactNettarieven", engine, if_exists="append", index=False)
