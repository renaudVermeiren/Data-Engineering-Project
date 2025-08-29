import pandas as pd
import numpy as np
from sqlalchemy import create_engine

# Maak een datumreeks van 01/01/2010 tot en met 31/12/2025
start_date = "2010-01-01"
end_date = "2025-12-31"
date_range = pd.date_range(start=start_date, end=end_date, freq='D')


df_date = pd.DataFrame({"FullDate": date_range})

dagen_nl = {
    "Monday": "Maandag", "Tuesday": "Dinsdag", "Wednesday": "Woensdag",
    "Thursday": "Donderdag", "Friday": "Vrijdag", "Saturday": "Zaterdag", "Sunday": "Zondag"
}

maanden_nl = {
    "January": "Januari", "February": "Februari", "March": "Maart",
    "April": "April", "May": "Mei", "June": "Juni", "July": "Juli",
    "August": "Augustus", "September": "September", "October": "Oktober",
    "November": "November", "December": "December"
}


df_date["DateKey"] = df_date["FullDate"].dt.strftime("%Y%m%d").astype(int)  # Primaire sleutel (YYYYMMDD)
df_date["NameDay"] = df_date["FullDate"].dt.strftime("%A").astype(str)
df_date["NameMonthDutch"] = df_date["FullDate"].dt.strftime("%B").map(maanden_nl).astype(str)
df_date["NameMonthEN"] = df_date["FullDate"].dt.strftime("%B").astype(str)
df_date["NameDayDutch"] = df_date["FullDate"].dt.strftime("%A").map(dagen_nl).astype(str)
df_date["NameDayEN"] = df_date["FullDate"].dt.strftime("%A").astype(str)
df_date["weekday"] = df_date["FullDate"].dt.weekday + 1  # Maandag = 1, Zondag = 7
df_date["NameQuarter"] = "Q" + df_date["FullDate"].dt.quarter.astype(str)
df_date["NumberQuarter"] = df_date["FullDate"].dt.quarter.astype(str)
df_date["Year"] = df_date["FullDate"].dt.year.astype(int)
df_date["FullDate"]=df_date['FullDate'].astype(str)

print(df_date)
t="mssql+pyodbc://renaud:root@localhost:1433/energie?driver=ODBC+Driver+17+for+SQL+Server"
engine = create_engine(t)
df_date.to_sql("DimDate", engine, if_exists="append", index=False)