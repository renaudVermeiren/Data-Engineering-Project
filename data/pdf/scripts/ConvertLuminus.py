import pdfplumber
import pandas as pd
import os
import re

pdf_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\pdf's\LUMINUS\LUMINUS_DYNAMIC"
output_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\csv's"

if not os.path.exists(output_map):
    os.makedirs(output_map)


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

def vervang(string):
    return string.replace(',', '.').replace('(', '').replace(')', '').replace('"', '').replace(';', '')

def isoleer_getallen(lijst):
    pattern = re.compile(r'^\(?-?\d+([.,]\d+)?\)?;?$')
    return [value for value in lijst if pattern.match(str(value))]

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

pdf_bestanden = [f for f in os.listdir(pdf_map) if f.endswith(".pdf")]

for pdf_bestand in pdf_bestanden:
    pdf_path = os.path.join(pdf_map, pdf_bestand)
    print(f'currently processing: {pdf_bestand}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    text = ''
    tables = [] 
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

        start_date = startdate(month, int(year))
        end_date = enddate(month, int(year))
        
        vasteVergoedingPattern = "Vaste vergoeding \(€/jaar\) \d{2},\d{2}"
        prijsFactorenPattern = "Tariefformules[\s\S]*?tot de werkelijke verdere duur"
        injectieFactorenPattern = "Tariefformule [\s\S]*?u Luminus uitsluitend"
        groeneStroomPattern = "Kosten groene \d{1},\d{2}"
        wkkPattern = "Kosten WKK \(c€/kWh\)3\s\d+,\d+"

        vasteVergoeding = isoleer_getallen(re.search(vasteVergoedingPattern, text, re.MULTILINE).group().split())
        prijzen = isoleer_getallen(re.search(prijsFactorenPattern, text, re.DOTALL).group(0).split())
        warmtekracht = isoleer_getallen(re.search(wkkPattern, text, re.MULTILINE).group(0).split())
        groeneStroom = isoleer_getallen(re.search(groeneStroomPattern, text, re.MULTILINE).group(0).split())
        injectieFactoren = isoleer_getallen(re.search(injectieFactorenPattern, text, re.DOTALL).group(0).split())

        vaste_vergoeding = vasteVergoeding[0]

        enkelvoudige_meter = None
        tweevoudige_meter_dag = None
        tweevoudige_meter_nacht = None
        uitsluitend_nacht = None

        enkelvoudig_meterfactor = prijzen[0]
        enkelvoudig_balancering = prijzen[1]
        tweevoud_dag_meterfactor = prijzen[2]
        tweevoud_dag_balancering = prijzen[3]
        tweevoud_nacht_meterfactor = prijzen[4]
        tweevoud_nacht_balancering = prijzen[5]
        uitsluitend_nacht_meterfactor = None
        uitsluitend_nacht_balancering = None
        
        dynamisch_meterfactor = None
        dynamisch_balancering = None

        enkelvoudig_injectie_meterfactor = injectieFactoren[0]
        enkelvoudig_injectie_balancering = "-" + injectieFactoren[1]
        tweevoud_dag_injectie_meterfactor = injectieFactoren[2]
        tweevoud_dag_injectie_balancering = "-" + injectieFactoren[3]
        tweevoud_nacht_injectie_meterfactor = injectieFactoren[4]
        tweevoud_nacht_injectie_balancering = "-" + injectieFactoren[5]

        wkk = warmtekracht[0]
        groene_stroom_bijdrage = groeneStroom[0]

        rij_energieprijs = [start_date, end_date, vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                            tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                            enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                            tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                            uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                            dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                            tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                            tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                            groene_stroom_bijdrage, wkk]

        for data in rij_energieprijs:
            if data != None:
                # print(f'periode: {pdf_bestand}      item: {data}        vervang: {vervang(data)}')
                rij_energieprijs[rij_energieprijs.index(data)] = vervang(data)
        
        data_rows_energieprijs.append(rij_energieprijs)

    print("✅ " + pdf_bestand + " succesvol toegevoegd")

df_energieprijs = pd.DataFrame(data_rows_energieprijs, columns=headers_energieprijs)

csv_energieprijs_path = rf"{output_map}\Luminus.csv"

df_energieprijs.to_csv(csv_energieprijs_path, mode='a', index=False, header=not os.path.exists(csv_energieprijs_path))

print("🚀 ALLE PDF'S WERDEN SUCCESVOL TOEGEVOEGD")
os.startfile(csv_energieprijs_path)