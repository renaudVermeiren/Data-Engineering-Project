import numpy as np
import pandas as pd
import os
from sqlalchemy import create_engine

df = pd.read_csv(r"C:\Users\renau\Downloads\Distributiekosten.csv", sep=',')
df = df.rename(columns={"Intercommunale":"naam"})
df["Netbeheerder"] = range(1, len(df)+1)
inter = df["naam"].unique()
inter = pd.DataFrame(inter, columns=['naam'])
inter["NetbeheerderKey"] = range(1, len(inter) + 1)

t="mysql+mysqlconnector://root:root@localhost:9090/energie"

#engine maken met pyodbc als driver
engine = create_engine(t)
inter.to_sql("DimNetbeheerder", engine, if_exists="append", index=False)
