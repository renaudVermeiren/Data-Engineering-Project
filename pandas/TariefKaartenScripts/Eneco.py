import pandas as pd
import pandas as pd
from sqlalchemy import create_engine

df = pd.read_csv(r"C:\Users\wuyta\Desktop\hg\jaar2\sem2\dataengineeringproject\gitrepo\data\pdf\csv\eneco.csv", sep=',')

df['DateKey'] = pd.to_datetime(df['start_date'], format='%d/%m/%Y' )
df['DateKey'] = df['DateKey'].dt.strftime('%Y%m%d')

column_mapping = {
    'vaste_vergoeding': 'AdministrativeCost', 
    'enkelvoudige_meter': 'SingleMeterFixed',
    'tweevoudige_meter_dag': 'DualMeterFixed',
    'tweevoudige_meter_nacht': 'DualMeterNightFixed',
    'uitsluitend_nacht': 'ExclusiveNightMeterFixed',
    'enkelvoudig_meterfactor': 'SingleMeterVariableMeterFactor',
    'enkelvoudig_balancering': 'SingleMeterVariableBalancingCost',
    'tweevoud_dag_meterfactor': 'DualMeterDayVariableMeterFactor',
    'tweevoud_dag_balancering': 'DualMeterDayVariableBalancingCost',
    'tweevoud_nacht_meterfactor': 'DualMeterNightVariableMeterFactor',
    'tweevoud_nacht_balancering': 'DualMeterNightVariableBalancingCost',
    'uitsluitend_nacht_meterfactor': 'ExclusiveNightMeterVariableMeterFactor',
    'uitsluitend_nacht_balancering': 'ExclusiveNightMeterVariableBalancingCost',
    'dynamisch_meterfactor': 'DynamicMeterCost',
    'dynamische_balancering': 'DynamicBalancingCost',
    'enkelvoudig_injectie_meterfactor': 'SingleMeterInjectionMeterFactor',
    'enkelvoudig_injectie_balancering': 'SingleMeterInjectionBalancingCost',
    'tweevoud_dag_injectie_meterfactor': 'DualMeterDayInjectionMeterFactor',
    'tweevoud_dag_injectie_balancering': 'DualMeterDayInjectionBalancingCost',
    'tweevoud_nacht_injectie_meterfactor': 'DualMeterNightInjectionMeterFactor',
    'tweevoud_nacht_injectie_balancering': 'DualMeterNightInjectionBalancingCost',
    'groene_stroom_bijdrage': 'GreenElectricity', 
    'WKK': 'WKK',
    'DateKey': 'DateKey'
}
df.rename(columns=column_mapping, inplace=True)
df['ContractKey']=11 # eneco
df['AdministrativeCost'] = df['AdministrativeCost']

df.drop(columns=['start_date','end_date'], inplace=True)
f = [ 'SingleMeterFixed', 'DualMeterFixed',
       'DualMeterNightFixed', 'ExclusiveNightMeterFixed',
       'SingleMeterVariableMeterFactor', 'SingleMeterVariableBalancingCost',
       'DualMeterDayVariableMeterFactor', 'DualMeterDayVariableBalancingCost',
       'DualMeterNightVariableMeterFactor',
       'DualMeterNightVariableBalancingCost',
       'ExclusiveNightMeterVariableMeterFactor',
       'ExclusiveNightMeterVariableBalancingCost', 'DynamicMeterCost',
       'DynamicBalancingCost', 'SingleMeterInjectionMeterFactor',
       'SingleMeterInjectionBalancingCost', 'DualMeterDayInjectionMeterFactor',
       'DualMeterDayInjectionBalancingCost',
       'DualMeterNightInjectionMeterFactor',
       'DualMeterNightInjectionBalancingCost','GreenElectricity','WKK'
       ]
for i in f:
    df[i]=df[i]/1.06


t="mysql+mysqlconnector://root:root@localhost:3306/energie"
engine = create_engine(t)
df.to_sql("factenergycost", engine, if_exists="append", index=False)
print(df.sort_values('DateKey'))