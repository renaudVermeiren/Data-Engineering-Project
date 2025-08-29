import pandas as pd
import numpy as np
from sqlalchemy import create_engine


df_weatherstation = pd.read_csv(r"C:\Users\renau\Downloads\aws_station.csv")

# FID genereren als een nieuwe kolom (uniek ID)
df_weatherstation["FID"] = range(1, len(df_weatherstation) + 1)

# "Key" kolom toevoegen (gebruikt de bestaande 'code' kolom)
df_weatherstation.rename(columns={"code": "Key", "name": "Name", "altitude": "Altitude"}, inplace=True)

# "the_geom" kolom omzetten naar Latitude en Longitude
df_weatherstation["Point"] = df_weatherstation["the_geom"]
df_weatherstation["Latitude"] = df_weatherstation["the_geom"].str.extract(r'POINT \(([-\d.]+) ([-\d.]+)\)')[1].astype(float)
df_weatherstation["Longitude"] = df_weatherstation["the_geom"].str.extract(r'POINT \(([-\d.]+) ([-\d.]+)\)')[0].astype(float)

# Onnodige kolommen verwijderen
df_weatherstation = df_weatherstation[["FID", "Key", "Name", "Point", "Latitude", "Longitude", "Altitude"]]
df_weatherstation= df_weatherstation.rename(columns={"FID":"WeatherStationID","Key":"WeatherStationKey","Name":"WeatherStationName"})

# Resultaat tonen

print(df_weatherstation.head())


t="mysql+mysqlconnector://root:root@localhost:9090/energie"

#engine maken met pyodbc als driver
engine = create_engine(t)
df_weatherstation.to_sql("DimWeatherStation", engine, if_exists="append", index=False)
