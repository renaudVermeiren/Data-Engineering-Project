import pdfplumber
import pandas as pd
import os
import re
import datetime

# 📂 Map met PDF-bestanden (PAS DIT AAN NAAR JOUW MAPLOCATIE)
pdf_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\pdf's\DATS24\DATS_24_ELEKTRICITEIT"
output_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\csv's"

# Zorg ervoor dat de output-map bestaat
if not os.path.exists(output_map):
    os.makedirs(output_map)

# Zoek alle PDF-bestanden in de map
pdf_bestanden = [f for f in os.listdir(pdf_map) if f.endswith(".pdf")]



def enddate(maand, jaar):
    match maand:
        case "januari":
            einddatum = f'31/1/{jaar}'
        case"februari":
            if jaar % 4 == 0:
                einddatum = f'29/2/{jaar}'
            else:
                einddatum = f'28/2/{jaar}'
        case "maart":
            einddatum = f'31/3/{jaar}'
        case "april":
            einddatum = f'30/4/{jaar}'
        case "mei":
            einddatum = f'31/5/{jaar}'
        case "juni":
            einddatum = f'30/6/{jaar}'
        case "juli":
            einddatum = f'31/7/{jaar}'
        case "augustus":
            einddatum = f'31/8/{jaar}'
        case "september":
            einddatum = f'30/9/{jaar}'
        case "oktober":
            einddatum = f'31/10/{jaar}'
        case "november":
            einddatum = f'30/11/{jaar}'
        case "december":
            einddatum = f'31/12/{jaar}'
    return einddatum

# case "januari":
#             startdatum = datetime.datetime(jaar, 1, 1)

def startdate (maand, jaar):
    match maand:
        case "januari":
            startdatum = f'1/1/{jaar}'
        case"februari":
            startdatum = f'1/2/{jaar}'
        case "maart":
            startdatum = f'1/3/{jaar}'
        case "april":
            startdatum = f'1/4/{jaar}'
        case "mei":
            startdatum = f'1/5/{jaar}'
        case "juni":
            startdatum = f'1/6/{jaar}'
        case "juli":
            startdatum = f'1/7/{jaar}'
        case "augustus":
            startdatum = f'1/8/{jaar}'
        case "september":
            startdatum = f'1/9/{jaar}'
        case "oktober":
            startdatum = f'1/10/{jaar}'
        case "november":
            startdatum = f'1/11/{jaar}'
        case "december":
            startdatum = f'1/12/{jaar}'
    return startdatum
    

headers_energieprijs = ['start_date', 'end_date', 'vaste_vergoeding', 'enkelvoudige_meter', 'tweevoudige_meter_dag',
                        'tweevoudige_meter_nacht', 'uitsluitend_nacht', 'enkelvoudig_meterfactor',
                        'enkelvoudig_balancering', 'tweevoud_dag_meterfactor', 'tweevoud_dag_balancering',
                        'tweevoud_nacht_meterfactor', 'tweevoud_nacht_balancering',
                        'uitsluitend_nacht_meterfactor', 'uitsluitend_nacht_balancering', 'dynamisch_meterfactor',
                        'dynamische_balancering', 'enkelvoudig_injectie_meterfactor', 'enkelvoudig_injectie_balancering',
                        'tweevoud_dag_injectie_meterfactor', 'tweevoud_dag_injectie_balancering',
                        'tweevoud_nacht_injectie_meterfactor', 'tweevoud_nacht_injectie_balancering',
                        'groene_stroom_bijdrage', 'WKK']

data_rows_energieprijs = []

for pdf_bestand in pdf_bestanden:
    pdf_path = os.path.join(pdf_map, pdf_bestand)
    print(f'currently processing: {pdf_bestand}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    start_date = startdate(month, int(year))
    end_date = enddate(month, int(year))

    vasteVergoedingPattern = 'VASTE VERGOEDING \(€/jaar\)\s+\d{1,3},\d{2}'

    vaste_vergoeding = re.search(vasteVergoedingPattern, text, re.MULTILINE).group(0).split()[3].replace(',', '.').replace('(', '').replace(')', '')

    # afnamePattern = 'Afname1 \(c€/kWh\)\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}'
    # afname = re.search(afnamePattern, text, re.MULTILINE).group(0).split()

    # enkelvoudige_meter = afname[2].replace(',', '.').replace('(', '').replace(')', '')
    # tweevoudige_meter_dag = afname[3].replace(',', '.').replace('(', '').replace(')', '')
    # tweevoudige_meter_nacht = afname[4].replace(',', '.').replace('(', '').replace(')', '')
    # uitsluitend_nacht = afname[5].replace(',', '.').replace('(', '').replace(')', '')

    enkelvoudige_meter = None
    tweevoudige_meter_dag = None
    tweevoudige_meter_nacht = None
    uitsluitend_nacht = None

    #laat de namen staan zodat deze later kunnen gezocht worden
    meterPattern = "(?:Enkelvoudige meter|Tweevoudige meter Dag|Nacht|Uitsluitend nachtmeter)\s*\(.*?\)\s*\+?\s*\d*%?\s*btw|\(.*?\)"
    matches = re.findall(meterPattern, text, re.MULTILINE)
    index = next((i for i, s in enumerate(matches) if s.startswith("Enkelvoudige meter")), None)
    afnames = matches[index: index+5]
    i=0
    for item in afnames:
        afnames[i] = item.split()
        i+=1    
    
    enkelvoudig_meterfactor = afnames[0][4].replace(',', '.').replace('(', '').replace(')', '')
    enkelvoudig_balancering = afnames[0][6].replace(',', '.').replace('(', '').replace(')', '')
    tweevoud_dag_meterfactor = afnames[1][5].replace(',', '.').replace('(', '').replace(')', '')
    tweevoud_dag_balancering = afnames[1][7].replace(',', '.').replace('(', '').replace(')', '')
    tweevoud_nacht_meterfactor = afnames[3][3].replace(',', '.').replace('(', '').replace(')', '')
    tweevoud_nacht_balancering = afnames[3][5].replace(',', '.').replace('(', '').replace(')', '')
    uitsluitend_nacht_meterfactor = afnames[4][4].replace(',', '.').replace('(', '').replace(')', '')
    uitsluitend_nacht_balancering = afnames[4][6].replace(',', '.').replace('(', '').replace(')', '')
    injectie_meterfactor = afnames[2][2].replace(',', '.').replace('(', '').replace(')', '')
    injectie_balancering = afnames[2][4].replace(',', '.').replace('(', '').replace(')', '')
    
    #het is een variabel contract
    dynamisch_meterfactor = None
    dynamisch_balancering = None

    enkelvoudig_injectie_meterfactor = injectie_meterfactor
    enkelvoudig_injectie_balancering = injectie_balancering
    tweevoud_dag_injectie_meterfactor = injectie_meterfactor
    tweevoud_dag_injectie_balancering = injectie_balancering
    tweevoud_nacht_injectie_meterfactor = injectie_meterfactor
    tweevoud_nacht_injectie_balancering = injectie_balancering

    gscPattern = 'GSC \(c€/kWh\) \d+,\d{3}'
    gsc = re.search(gscPattern, text, re.MULTILINE).group(0).split()
    
    groene_stroom_bijdrage = gsc[2].replace(',', '.').replace('(', '').replace(')', '')

    wkkPattern = 'WKC \(c€/kWh\) \d+,\d{3}'
    warmtekracht = re.search(wkkPattern, text, re.MULTILINE).group(0).split()

    wkk = warmtekracht[2].replace(',', '.').replace('(', '').replace(')', '')
        # enkelvoudig = tables[0][4][20].replace(',', '.')
        # tweevoudig_dag = tables[0][4][21].replace(',', '.')
        # tweevoudig_nacht = tables[0][4][22].replace(',', '.')
        # enkel_nacht = tables[0][4][23].replace(',', '.')
        # injectie = tables[0][4][24].replace(',', '.')
        # bijdrage = tables[4][1][1].replace(',', '.').replace(' c€/kWh', '').replace(' €/maand', '').replace(' c€/kWh', '').replace(' €/maand', '')

    rij_energieprijs = [start_date, end_date, vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk]
    #wkk = wkc?
    #groene stroom bijdrage = gsc?

    data_rows_energieprijs.append(rij_energieprijs)

    print("✅ " + pdf_bestand + " succesvol toegevoegd")

df_energieprijs = pd.DataFrame(data_rows_energieprijs, columns=headers_energieprijs)

csv_energieprijs_path = rf"{output_map}\dats24.csv"

df_energieprijs.to_csv(csv_energieprijs_path, mode='a', index=False, header=not os.path.exists(csv_energieprijs_path))

print("🚀 ALLE PDF'S WERDEN SUCCESVOL TOEGEVOEGD")
os.startfile(csv_energieprijs_path)