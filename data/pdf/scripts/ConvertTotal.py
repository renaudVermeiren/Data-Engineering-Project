import pdfplumber
import pandas as pd
import os
import re

# 📂 Map met PDF-bestanden (PAS DIT AAN NAAR JOUW MAPLOCATIE)
pdf_repo = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\pdf's\TOTALENERGIES"
output_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\csv's"

pdf_mappen = [
    rf'{pdf_repo}\TOTALENERGIES_PIXEL',
    rf'{pdf_repo}\TOTALENERGIES_PIXEL_EDRIVE',
    rf'{pdf_repo}\TOTALENERGIES_PIXEL_NEXT_VAST',
    rf'{pdf_repo}\TOTALENERGIES_PIXIE'
]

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
    return string.replace(',', '.').replace('(', '').replace(')', '').replace('"', '').replace(';', '').replace('BELPEX', '').replace('M_RLP+', '').replace('*', '').replace('M', '')

def isoleer_getallen(lijst):
    pattern = re.compile(r'^(?!.*:)(BELPEXM_RLP\+)?-?\d+[,.]\d*\)?;?(\*BELPEXM)?\*?$')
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


for pdf_map in pdf_mappen:
    print(f'currently in folder: {pdf_map}')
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

        if pdf_map == f'{pdf_repo}\TOTALENERGIES_PIXEL':
            tarief = 'pixel'
            pattern = "Maandelijkse?tarief(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule)"

            data = isoleer_getallen(re.search(pattern, text, re.DOTALL).group(0).split())
            if (year == "2023") or (year == "2024" and month in ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli']): 

                vaste_vergoeding = data[0]
                wkk = groene_stroom_bijdrage = data[1]

                enkelvoudig_meterfactor = data[2]
                tweevoud_dag_meterfactor = data[3]
                tweevoud_nacht_meterfactor = data[4]
                uitsluitend_nacht_meterfactor = data[5]

                enkelvoudig_balancering = data[6]
                tweevoud_dag_balancering = data[7]
                tweevoud_nacht_balancering = data[8]
                uitsluitend_nacht_balancering = data[9]
                
                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                enkelvoudig_injectie_balancering = enkelvoudig_injectie_meterfactor = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None

                dynamisch_balancering = dynamisch_meterfactor = None
            elif (year == 2024 and month == "december") or year == 2025:
                vaste_vergoeding = data[4]
                wkk = groene_stroom_bijdrage = data[5]

                enkelvoudig_meterfactor = data[6]
                tweevoud_dag_meterfactor = data[7]
                tweevoud_nacht_meterfactor = data[8]
                uitsluitend_nacht_meterfactor = data[9]

                enkelvoudig_balancering = data[10]
                tweevoud_dag_balancering = data[11]
                tweevoud_nacht_balancering = data[12]
                uitsluitend_nacht_balancering = data[13]

                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                
                enkelvoudig_injectie_meterfactor = data[17]
                enkelvoudig_injectie_balancering = data[14]
                tweevoud_dag_injectie_meterfactor = data[18]
                tweevoud_dag_injectie_balancering = data[15]
                tweevoud_nacht_injectie_meterfactor = data[19]
                tweevoud_nacht_injectie_balancering = data[16]

                dynamisch_balancering = dynamisch_meterfactor = None
            else:
                vaste_vergoeding = data[4]
                wkk = groene_stroom_bijdrage = data[9]

                enkelvoudig_meterfactor = data[0]
                tweevoud_dag_meterfactor = data[1]
                tweevoud_nacht_meterfactor = data[2]
                uitsluitend_nacht_meterfactor = data[3]

                enkelvoudig_balancering = data[5]
                tweevoud_dag_balancering = data[6]
                tweevoud_nacht_balancering = data[7]
                uitsluitend_nacht_balancering = data[8]

                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                
                enkelvoudig_injectie_meterfactor = data[13]
                enkelvoudig_injectie_balancering = data[16]
                tweevoud_dag_injectie_meterfactor = data[14]
                tweevoud_dag_injectie_balancering = data[17]
                tweevoud_nacht_injectie_meterfactor = data[15]
                tweevoud_nacht_injectie_balancering = data[18]

                dynamisch_balancering = dynamisch_meterfactor = None

        if pdf_map == f'{pdf_repo}\TOTALENERGIES_PIXEL_EDRIVE':
            tarief = 'pixel_edrive'
            vasteVergoedingEnWkkPattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule)"
            vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())
            if(year == "2023" and month in ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus']):
                vaste_vergoeding = vasteVerg_tarieven_wkk[0]
                enkelvoudige_meter = vasteVerg_tarieven_wkk[1]
                tweevoudige_meter_dag = vasteVerg_tarieven_wkk[2]
                tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[3]
                uitsluitend_nacht = vasteVerg_tarieven_wkk[4]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]

                enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = enkelvoudig_injectie_meterfactor = enkelvoudig_injectie_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None
                
            elif(year == "2023") or (year == "2024" and month in ['januari', 'februari']):
                vaste_vergoeding = vasteVerg_tarieven_wkk[4]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]

                enkelvoudig_meterfactor = vasteVerg_tarieven_wkk[6]
                enkelvoudig_balancering = vasteVerg_tarieven_wkk[10]
                tweevoud_dag_meterfactor =  vasteVerg_tarieven_wkk[7]
                tweevoud_dag_balancering = vasteVerg_tarieven_wkk[11]
                tweevoud_nacht_meterfactor = vasteVerg_tarieven_wkk[8]
                tweevoud_nacht_balancering = vasteVerg_tarieven_wkk[12]
                uitsluitend_nacht_meterfactor = vasteVerg_tarieven_wkk[9]
                uitsluitend_nacht_balancering = vasteVerg_tarieven_wkk[13]

                dynamisch_meterfactor = dynamisch_balancering = enkelvoudig_injectie_meterfactor = enkelvoudig_injectie_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None                
                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
            elif(year == "2024" and month in ['maart', 'april', 'mei', 'juni', 'juli']):
                vaste_vergoeding = vasteVerg_tarieven_wkk[5]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[6]

                enkelvoudig_meterfactor = vasteVerg_tarieven_wkk[7]
                enkelvoudig_balancering = vasteVerg_tarieven_wkk[11]
                tweevoud_dag_meterfactor =  vasteVerg_tarieven_wkk[8]
                tweevoud_dag_balancering = vasteVerg_tarieven_wkk[12]
                tweevoud_nacht_meterfactor = vasteVerg_tarieven_wkk[9]
                tweevoud_nacht_balancering = vasteVerg_tarieven_wkk[13]
                uitsluitend_nacht_meterfactor = vasteVerg_tarieven_wkk[10]
                uitsluitend_nacht_balancering = vasteVerg_tarieven_wkk[14]

                dynamisch_meterfactor = dynamisch_balancering = enkelvoudig_injectie_meterfactor = enkelvoudig_injectie_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None                
                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                
            else:
                vaste_vergoeding = vasteVerg_tarieven_wkk[8]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[13]

                enkelvoudig_meterfactor = vasteVerg_tarieven_wkk[4]
                enkelvoudig_balancering = vasteVerg_tarieven_wkk[9]
                tweevoud_dag_meterfactor =  vasteVerg_tarieven_wkk[5]
                tweevoud_dag_balancering = vasteVerg_tarieven_wkk[10]
                tweevoud_nacht_meterfactor = vasteVerg_tarieven_wkk[6]
                tweevoud_nacht_balancering = vasteVerg_tarieven_wkk[11]
                uitsluitend_nacht_meterfactor = vasteVerg_tarieven_wkk[7]
                uitsluitend_nacht_balancering = vasteVerg_tarieven_wkk[12]

                enkelvoudig_injectie_meterfactor = vasteVerg_tarieven_wkk[17]
                enkelvoudig_injectie_balancering = vasteVerg_tarieven_wkk[14]
                tweevoud_dag_injectie_meterfactor = vasteVerg_tarieven_wkk[18]
                tweevoud_dag_injectie_balancering = vasteVerg_tarieven_wkk[15]
                tweevoud_nacht_injectie_meterfactor = vasteVerg_tarieven_wkk[19]
                tweevoud_nacht_injectie_balancering = vasteVerg_tarieven_wkk[16]
                dynamisch_meterfactor = dynamisch_balancering = enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None

        if pdf_map == f'{pdf_repo}\TOTALENERGIES_PIXEL_NEXT_VAST':
            tarief = 'next_vast'
            vasteVergoedingEnWkkPattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule|Deenergieprijs)"
            if year == "2023" or year == "2024" and month in ['januari', 'februari']:
                # vasteVergoedingEnWkkPattern = "Daluren[\s\S]*?Jaarlijksetarief"
                
                vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())

                vaste_vergoeding = vasteVerg_tarieven_wkk[0]
                enkelvoudige_meter = vasteVerg_tarieven_wkk[1]
                tweevoudige_meter_dag = vasteVerg_tarieven_wkk[2]
                tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[3]
                uitsluitend_nacht = vasteVerg_tarieven_wkk[4]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]

                enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = enkelvoudig_injectie_meterfactor = enkelvoudig_injectie_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None
            elif year == "2024" and month not in ['september', 'oktober', 'november', 'december']:
                # vasteVergoedingEnWkkPattern = "Daluren[\s\S]*?Jaarlijksetarief"
                
                vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())

                vaste_vergoeding = vasteVerg_tarieven_wkk[1]
                enkelvoudige_meter = vasteVerg_tarieven_wkk[2]
                tweevoudige_meter_dag = vasteVerg_tarieven_wkk[3]
                tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[4]
                uitsluitend_nacht = vasteVerg_tarieven_wkk[5]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[6]

                if month == "augustus":
                    vaste_vergoeding = vasteVerg_tarieven_wkk[4]
                    enkelvoudige_meter = vasteVerg_tarieven_wkk[0]
                    tweevoudige_meter_dag = vasteVerg_tarieven_wkk[1]
                    tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[2]
                    uitsluitend_nacht = vasteVerg_tarieven_wkk[3]
                    wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]


                enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = enkelvoudig_injectie_meterfactor = enkelvoudig_injectie_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None

            elif year == "2024":
                # vasteVergoedingEnWkkPattern = "Daluren[\s\S]*?(Jaarlijksetarief|Deenergieprijs)"
                
                vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())

                vaste_vergoeding = vasteVerg_tarieven_wkk[0]
                enkelvoudige_meter = vasteVerg_tarieven_wkk[1]
                tweevoudige_meter_dag = vasteVerg_tarieven_wkk[2]
                tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[3]
                uitsluitend_nacht = vasteVerg_tarieven_wkk[4]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]

                enkelvoudig_injectie_meterfactor = vasteVerg_tarieven_wkk[9]
                enkelvoudig_injectie_balancering = vasteVerg_tarieven_wkk[12]
                tweevoud_dag_injectie_meterfactor = vasteVerg_tarieven_wkk[10]
                tweevoud_dag_injectie_balancering = vasteVerg_tarieven_wkk[13]
                tweevoud_nacht_injectie_meterfactor = vasteVerg_tarieven_wkk[11]
                tweevoud_nacht_injectie_balancering = vasteVerg_tarieven_wkk[14]

                enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = None

            else:
                # vasteVergoedingEnWkkPattern = "Daluren[\s\S]*?(Jaarlijksetarief|Deenergieprijs)"
                
                vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())

                vaste_vergoeding = vasteVerg_tarieven_wkk[4]
                enkelvoudige_meter = vasteVerg_tarieven_wkk[0]
                tweevoudige_meter_dag = vasteVerg_tarieven_wkk[1]
                tweevoudige_meter_nacht = vasteVerg_tarieven_wkk[2]
                uitsluitend_nacht = vasteVerg_tarieven_wkk[3]
                wkk = groene_stroom_bijdrage = vasteVerg_tarieven_wkk[5]

                enkelvoudig_injectie_meterfactor = vasteVerg_tarieven_wkk[9]
                enkelvoudig_injectie_balancering = vasteVerg_tarieven_wkk[12]
                tweevoud_dag_injectie_meterfactor = vasteVerg_tarieven_wkk[10]
                tweevoud_dag_injectie_balancering = vasteVerg_tarieven_wkk[13]
                tweevoud_nacht_injectie_meterfactor = vasteVerg_tarieven_wkk[11]
                tweevoud_nacht_injectie_balancering = vasteVerg_tarieven_wkk[14]

                enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = None

        if pdf_map == f'{pdf_repo}\TOTALENERGIES_PIXIE':
            tarief = 'pixie'
            pattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule|Deenergieprijs)"
            
            vasteVerg_wkk_meterfactor = isoleer_getallen(re.search(pattern, text, re.DOTALL).group(0).split())
            if (year == "2024" and month in ["juni", "juli"]):
                vaste_vergoeding = vasteVerg_wkk_meterfactor[5]
                wkk = groene_stroom_bijdrage = vasteVerg_wkk_meterfactor[6]

                enkelvoudig_meterfactor = vasteVerg_wkk_meterfactor[7]
                tweevoud_dag_meterfactor = vasteVerg_wkk_meterfactor[8]
                tweevoud_nacht_meterfactor = vasteVerg_wkk_meterfactor[9]
                uitsluitend_nacht_meterfactor = vasteVerg_wkk_meterfactor[10]

                enkelvoudig_balancering = vasteVerg_wkk_meterfactor[11]
                tweevoud_dag_balancering = vasteVerg_wkk_meterfactor[12]
                tweevoud_nacht_balancering = vasteVerg_wkk_meterfactor[13]
                uitsluitend_nacht_balancering = vasteVerg_wkk_meterfactor[14]
            
                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                enkelvoudig_injectie_balancering = enkelvoudig_injectie_meterfactor = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None

                dynamisch_balancering = dynamisch_meterfactor = None
            else:
                vaste_vergoeding = vasteVerg_wkk_meterfactor[8]
                wkk = groene_stroom_bijdrage = vasteVerg_wkk_meterfactor[13]

                enkelvoudig_meterfactor = vasteVerg_wkk_meterfactor[4]
                tweevoud_dag_meterfactor = vasteVerg_wkk_meterfactor[5]
                tweevoud_nacht_meterfactor = vasteVerg_wkk_meterfactor[6]
                uitsluitend_nacht_meterfactor = vasteVerg_wkk_meterfactor[7]

                enkelvoudig_balancering = vasteVerg_wkk_meterfactor[9]
                tweevoud_dag_balancering = vasteVerg_wkk_meterfactor[10]
                tweevoud_nacht_balancering = vasteVerg_wkk_meterfactor[11]
                uitsluitend_nacht_balancering = vasteVerg_wkk_meterfactor[12]

                enkelvoudig_injectie_meterfactor = vasteVerg_wkk_meterfactor[17]
                enkelvoudig_injectie_balancering = vasteVerg_wkk_meterfactor[20]
                tweevoud_dag_injectie_meterfactor = vasteVerg_wkk_meterfactor[18]
                tweevoud_dag_injectie_balancering = vasteVerg_wkk_meterfactor[21]
                tweevoud_nacht_injectie_meterfactor = vasteVerg_wkk_meterfactor[19]
                tweevoud_nacht_injectie_balancering = vasteVerg_wkk_meterfactor[22]

                enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = None
                dynamisch_balancering = dynamisch_meterfactor = None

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

    csv_energieprijs_path = rf"{output_map}\Total{tarief}.csv"

    df_energieprijs.to_csv(csv_energieprijs_path, mode='a', index=False, header=not os.path.exists(csv_energieprijs_path))

    print("🚀 ALLE PDF'S WERDEN SUCCESVOL TOEGEVOEGD")
    os.startfile(csv_energieprijs_path)