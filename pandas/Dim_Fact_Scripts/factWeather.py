import numpy as np
import pandas as pd
import os
from sqlalchemy import create_engine

df_meteo = pd.read_csv(r"C:\Users\renau\Desktop\Data Engenering project\dep1-24-25-g25\data\input\aws_1day.csv", sep=',')
df_weatherstation = pd.read_csv(r"C:\Users\renau\Downloads\aws_station.csv")

#DimDate

# Creëer een datumreeks van 01/01/2010 tot en met 31/12/2025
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
df_date["NameDay"] = df_date["FullDate"].dt.strftime("%A")
df_date["NameMonthDutch"] = df_date["FullDate"].dt.strftime("%B").map(maanden_nl)
df_date["NameMonthEN"] = df_date["FullDate"].dt.strftime("%B")
df_date["NameDayDutch"] = df_date["FullDate"].dt.strftime("%A").map(dagen_nl)
df_date["NameDayEN"] = df_date["FullDate"].dt.strftime("%A")
df_date["weekday"] = df_date["FullDate"].dt.weekday + 1  # Maandag = 1, Zondag = 7
df_date["NameQuarter"] = "Q" + df_date["FullDate"].dt.quarter.astype(str)
df_date["NumberQuarter"] = df_date["FullDate"].dt.quarter
df_date["Year"] = df_date["FullDate"].dt.year



#DimTime

time_range = pd.date_range('00:00:00', '23:59:59', freq='15T').strftime('%H:%M:%S')


df_time = pd.DataFrame({"Fulltime": time_range})

df_time["TimeKey"] = df_time["Fulltime"].str.replace(":", "").astype(int)
df_time["Hour"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.hour
df_time["Minutes"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.minute
df_time["Seconds"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.second
df_time["TimeAM_PM"] = df_time["Fulltime"].apply(lambda x: 'AM' if int(x[:2]) < 12 else 'PM')

#DimWeatherstation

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

#FactWeather

#onnodige kolommen droppen
df_meteo = df_meteo.drop(['FID', 'the_geom', 'qc_flags'], axis=1)

#meteo mergen met weatherstation
df_meteo = df_meteo.merge(df_weatherstation, how="inner", left_on="code", right_on="Key")

#onnodige kolommen droppen na merge
df_meteo = df_meteo.drop(['FID', 'Name', 'Point', 'Latitude', 'Longitude', 'Altitude'], axis = 1)

#timestamp converteren naar DateKey
df_meteo['DateKey'] = df_meteo['timestamp'].str[0:4] + df_meteo['timestamp'].str[5:7] + df_meteo['timestamp'].str[8:10]

#veld toevoegen voor DimTime te mergen
df_meteo['Time'] = df_meteo['timestamp'].str[-8:]

#merge met DimTime
df_meteo = df_meteo.merge(df_time, how='inner', left_on='Time', right_on='Fulltime')

#onnodige kolommen droppen na merge
df_meteo = df_meteo.drop(['timestamp', 'Fulltime', 'Hour', 'Minutes', 'Seconds', 'TimeAM_PM', 'Time'], axis = 1)

df_meteo = df_meteo.rename(columns={
    "precip_quantity": "PrecipQuantity",
    "temp_avg": "TempAvg",
    "temp_max": "TempMax",
    "temp_min": "TempMin",
    "temp_grass_pt100_avg": "TempGrassPt100Avg",
    "temp_soil_avg": "TempSoilAvg",
    "temp_soil_avg_5cm": "TempSoilAvg5cm",
    "temp_soil_avg_10cm": "TempSoilAvg10cm",
    "temp_soil_avg_20cm": "TempSoilAvg20cm",
    "temp_soil_avg_50cm": "TempSoilAvg50cm",
    "wind_speed_10m": "WindSpeed10m",
    "wind_speed_avg_30m": "WindSpeedAvg30m",
    "wind_gusts_speed": "WindGustsSpeed",
    "humidity_rel_shelter_avg": "HumidityRelShelterAvg",
    "pressure": "Pressure",
    "sun_duration": "SunDuration",
    "short_wave_from_sky_avg": "ShortWaveFromSkyAvg",
    "sun_int_avg": "SunIntAvg",
    "Key": "WeatherStationKey"
})

#volgorde veranderen
df_meteo_reorder=df_meteo.reindex(columns=['DateKey', 'TimeKey', 'WeatherStationKey', 'PrecipQuantity', 'TempAvg', 'TempMax', 'TempMin',
       'TempGrassPt100Avg', 'TempSoilAvg', 'TempSoilAvg5cm', 'TempSoilAvg10cm',
       'TempSoilAvg20cm', 'TempSoilAvg50cm', 'WindSpeed10m', 'WindSpeedAvg30m',
       'WindGustsSpeed', 'HumidityRelShelterAvg', 'Pressure', 'SunDuration',   
       'ShortWaveFromSkyAvg', 'SunIntAvg'])

#geen neerslagmeting betekent vaak geen neerslag --> vervangen door 0
df_meteo_reorder["PrecipQuantity"].fillna(0, inplace=True)

df_meteo_reorder["DateKey"] = df_meteo_reorder["DateKey"].str.strip()  # Verwijder spaties
df_meteo_reorder["DateKey"] = df_meteo_reorder["DateKey"].astype(int)  # Zet om naar integer


#al de rest van de NaN waarden worden vervangen door het gemiddelde van alle waarden van die dag
for i in ['TempAvg','TempAvg', 'TempMax', 'TempMin',
       'TempGrassPt100Avg', 'TempSoilAvg', 'TempSoilAvg5cm', 'TempSoilAvg10cm',
       'TempSoilAvg20cm', 'TempSoilAvg50cm', 'WindSpeed10m', 'WindSpeedAvg30m',
       'WindGustsSpeed', 'HumidityRelShelterAvg', 'Pressure', 'SunDuration',   
       'ShortWaveFromSkyAvg', 'SunIntAvg']:
    df_meteo_reorder[i] = df_meteo_reorder.groupby('DateKey')[i].transform(lambda x: x.fillna(x.mean()))

t="mysql+mysqlconnector://root:root@localhost:9090/energie"
print(df_meteo_reorder.info())
#engine maken met pyodbc als driver
engine = create_engine(t)
df_meteo_reorder.to_sql("FactWeather", engine, if_exists="append", index=False)
