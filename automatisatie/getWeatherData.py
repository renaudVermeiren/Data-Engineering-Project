from datetime import datetime, timedelta
import pandas as pd
from sqlalchemy import create_engine, desc
from sqlalchemy import create_engine, Column, Integer, String, Float, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

t="mysql+mysqlconnector://root:root@localhost:9090/energie"

engine = create_engine(t,echo=True)

Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class FactWeather(Base):
    __tablename__ = 'FactWeather'
    DateKey = Column(Integer,primary_key=True)  

    def __repr__(self):
        return f"<FactWeather(dateKey={self.DateKey})>"


last_record = session.query(FactWeather).order_by(desc(FactWeather.DateKey)).first()
key = last_record.DateKey
start_date = datetime.strptime(str(key), "%Y%m%d").date() + timedelta(days=1)
end_date = datetime.today().date() - timedelta(days=1)

current_date = start_date

while current_date <= end_date:
    date_str = current_date.strftime("%Y-%m-%d")
    key = int(current_date.strftime("%Y%m%d"))
    api_url = 'https://opendata.meteo.be/service/ows?service=wfs&version=2.0.0&request=getFeature&typeNames=aws:aws_1day&outputformat=csv&CQL_FILTER=code+IN+(6418%2C6434%2C6438%2C6439%2C6447%2C6459%2C6464%2C6472)+AND+timestamp+%3D+%27'+date_str+'+00%3A00%3A00%27'
    
    df = pd.read_csv(api_url)
    df['DateKey']=key
    df['WeatherStationKey']=df['code']
    df = df.drop(['FID', 'the_geom','code','timestamp','qc_flags'], axis=1)
    df['TimeKey']=int(0)
    df = df.rename(columns={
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
        "sun_int_avg": "SunIntAvg"
    })
    df["PrecipQuantity"].fillna(0, inplace=True)

    df.fillna(df.mean(), inplace=True)
    df.to_sql("FactWeather", engine, if_exists="append", index=False)
    
    current_date += timedelta(days=1)