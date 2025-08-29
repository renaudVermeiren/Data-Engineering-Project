from flask import Flask, request, jsonify
from sqlalchemy import create_engine, text
import datetime
from flasgger import Swagger

app = Flask(__name__)

swagger = Swagger(app, template_file='OpenApiSpecification.yaml')

t = "mssql+pyodbc://localhost/energie?driver=ODBC+Driver+17+for+SQL+Server"
engine = create_engine(t)

@app.route('/verbruik', methods=['GET'])
def get_verbruik_injectie():
    ean = request.args.get('ean')
    maand = request.args.get('maand') 
    if not ean or not maand:
        return jsonify({'error': 'EAN en YYYYMM zijn verplicht'}), 400

    with engine.connect() as conn:
        result = conn.execute(text("EXEC GetUsageByMonth :ean, :maand"), {'ean': ean, 'maand': maand})
        data = [dict(row) for row in result.mappings()]
    return jsonify(data)

@app.route('/zonuren', methods=['GET'])
def get_zonuren():
    station_id = request.args.get('station_id')
    if not station_id:
        return jsonify({'error': 'station_id is verplicht'}), 400

    with engine.connect() as conn:
        result = conn.execute(text("EXEC GetAvgSunHours :station_id"), {'station_id': station_id})
        data = [dict(row) for row in result.mappings()]
    return jsonify(data)

@app.route('/belpex', methods=['POST'])
def add_belpex():
    data = request.get_json()
    belpex_type = data.get('type')  
    timestamp = data.get('timestamp')  
    value = data.get('value')

    if not all([belpex_type, timestamp, value]):
        return jsonify({'error': 'type, timestamp en value zijn verplicht'}), 400

    try:
        dt = datetime.datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        datekey = int(dt.strftime("%Y%m%d"))
        timekey = int(dt.strftime("%H%M%S"))
    except ValueError:
        return jsonify({'error': 'timestamp formaat moet YYYY-MM-DD HH:MM:SS zijn'}), 400

    with engine.connect() as conn:
        if belpex_type == 'hourly':
            conn.execute(text("EXEC AddBelpexValue :belpexType, :datekey, :timekey, :value"), {
                'belpexType':belpex_type,
                'datekey': datekey,
                'timekey': timekey,
                'value': value
            })
        elif belpex_type == 'monthly':
             conn.execute(text("EXEC AddBelpexValue :belpexType, :datekey, :timekey, :value"), {
                'belpexType':belpex_type,
                'datekey': datekey,
                'timekey': timekey,
                'value': value
            })
        else:
            return jsonify({'error': 'type moet hourly of monthly zijn'}), 400

    return jsonify({'message': 'Belpex waarde toegevoegd'}), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
