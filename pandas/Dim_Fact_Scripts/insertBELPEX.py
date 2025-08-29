import pandas as pd
from sqlalchemy import create_engine


df = pd.read_csv(r"C:\Users\renau\Desktop\Data Engenering project\dep1-24-25-g25\data\input\BelpexFilter.csv", sep=';')

df['Date'] = pd.to_datetime(df['Date'], format='%d/%m/%Y %H:%M:%S')

df['DateKey'] = df['Date'].dt.strftime('%Y%m%d').astype(int)

df['TimeKey'] = df['Date'].dt.strftime('%H%M%S').astype(int)

df.drop(columns=['Date'], inplace=True)

df['Euro'] = df['Euro'].str.replace('€ ', '', regex=False)
df['BelpexPrice'] = df['Euro'].str.replace(',', '.', regex=False).astype(float)

df = df.drop(columns=['Euro'])
bp = pd.read_csv(r"C:\Users\renau\Desktop\Data Engenering project\dep1-24-25-g25\data\input\Belpex_RLP_MPrice.csv", sep=',')

df = df.merge(bp, how="outer", left_on="DateKey", right_on="DateKey")
df = df.drop_duplicates(subset=['DateKey', 'TimeKey'], keep='first')

t="mssql+pyodbc://renaud:root@localhost:1433/energie?driver=ODBC+Driver+17+for+SQL+Server"
engine = create_engine(t)
df.to_sql("FactBelpex", engine, if_exists="append", index=False)