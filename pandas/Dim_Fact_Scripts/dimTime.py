import pandas as pd
import numpy as np
from sqlalchemy import create_engine


time_range = pd.date_range('00:00:00', '23:59:59', freq='15min').strftime('%H:%M:%S')


df_time = pd.DataFrame({"Fulltime": time_range})

df_time["TimeKey"] = df_time["Fulltime"].str.replace(":", "").astype(int)
df_time["Hour"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.hour
df_time["Minutes"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.minute
df_time["Seconds"] = pd.to_datetime(df_time["Fulltime"], format='%H:%M:%S').dt.second
df_time["TimeAM_PM"] = df_time["Fulltime"].apply(lambda x: 'AM' if int(x[:2]) < 12 else 'PM')

t="mssql+pyodbc://renaud:root@localhost:1433/energie?driver=ODBC+Driver+17+for+SQL+Server"

engine = create_engine(t)
df_time.to_sql("DimTime", engine, if_exists="append", index=False)