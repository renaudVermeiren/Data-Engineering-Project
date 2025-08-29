import pdfplumber
import pandas as pd
import os
import re

# 📂 Map met PDF-bestanden (PAS DIT AAN NAAR JOUW MAPLOCATIE)
pdf_repo = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\pdf's\OCTA+"
output_map = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\csv's"

pdf_mappen = [
    rf'{pdf_repo}\OCTA+_DYNAMIC',
    rf'{pdf_repo}\OCTA+_ECO_CLEAR',
    rf'{pdf_repo}\OCTA+_FIXED',
    rf'{pdf_repo}\OCTA+_SMART_VARIABLE'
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
    print(f'string: {string}')
    return string.replace(',', '.').replace('(', '').replace(')', '').replace('"', '').replace(';', '').replace('BELPEX', '').replace('M_RLP+', '').replace('*', '').replace('M', '')

def isoleer_getallen(lijst):
    # pattern = re.compile(r'^\(?-?\d+([.,]\d+)?\)?;?\*?(BELPEX)?$')
    # pattern = re.compile(r'(BELPEXM_RLP\+)?-?\d+([,.]\d+)?\)?;?(\*BELPEXM)?')
    pattern = re.compile(r'^(?=.*\d).+$')
    return [value for value in lijst if pattern.match(str(value))]

def verwijder_letters(lijst):
    newlist = []
    for item in lijst:
        if item in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',0', ',1', ',2', ',3', ',4', ',5', ',6', ',7', ',8', ',9']:
            newlist.append(item)
    number = ''
    for digit in newlist:
        number = number + digit
    return number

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

        if pdf_map == f"{pdf_repo}\OCTA+_DYNAMIC":
            tarief = 'dynamic'
            print(re.search(r'(O n b e p a a ld|O nbepaald|Vaste vergoeding \(€/jaar\) )\n?(\d \d ,\d \d|\d+,\d+)', text, re.DOTALL).group().split())
            vaste_vergoeding = verwijder_letters(re.search(r'(O n b e p a a ld|O nbepaald|Vaste vergoeding \(€/jaar\) )\n?(\d \d ,\d \d|\d+,\d+)', text, re.DOTALL).group().split())

            #administratieve kost is enkel bij octa, die sla ik over

            groene_stroom_bijdrage = isoleer_getallen(re.search(r'Kosten groene stroom \d+,\d+', text, re.DOTALL).group(0).split())[0]
            wkk = isoleer_getallen(re.search(r'Kosten WKK \d+,\d+', text, re.DOTALL).group(0).split())[0]

            elektriciteit = isoleer_getallen(re.search(r'elektriciteitsprijs [\s\S]*?AMR', text, re.DOTALL).group(0).split())
            print(elektriciteit)
            enkelvoudig_meterfactor = elektriciteit[0]
            enkelvoudig_balancering = elektriciteit[1].replace('.', '')

            injectie = isoleer_getallen(re.search(r'injectie [\s\S]*?(A fn|\nwww.durfbesparen.be)', text, re.DOTALL).group(0).split())

            enkelvoudig_injectie_meterfactor = injectie[0]
            enkelvoudig_injectie_balancering = "-"+injectie[1]

            enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = tweevoud_dag_injectie_meterfactor = tweevoud_dag_injectie_balancering = tweevoud_nacht_injectie_meterfactor = tweevoud_nacht_injectie_balancering = None
        
        if pdf_map == f"{pdf_repo}\OCTA+_ECO_CLEAR":
            tarief = 'ecoclear'

            vaste_vergoeding = isoleer_getallen(re.search(r"(?i)(Vaste vergoeding(?: \(€/jaar\))?[\s\S]*?\d+[,.]?\d*\s*(?:Gratis|per jaar)?)", text, re.DOTALL).group(0).split())[0]

            #administratieve kost is enkel bij octa, die sla ik over

            groene_stroom_bijdrage = isoleer_getallen(re.search(r'Kosten groene stroom [\s\S]*?Kosten', text, re.DOTALL).group(0).split())[0]
            wkk = isoleer_getallen(re.search(r'Kosten WKK [\s\S]*?\n', text, re.DOTALL).group(0).split())[-1]

            elektriciteit = isoleer_getallen(re.search(r'elektriciteitsprijs [\s\S]*?AMR', text, re.DOTALL).group(0).split())
            print(f'elektriciteit: {elektriciteit}')
            if len(elektriciteit) > 8:
                enkelvoudig_meterfactor = elektriciteit[1]
                enkelvoudig_balancering = elektriciteit[2]
                tweevoud_dag_meterfactor = elektriciteit[3]
                tweevoud_dag_balancering = elektriciteit[4]
                tweevoud_nacht_meterfactor = elektriciteit[5]
                tweevoud_nacht_balancering = elektriciteit[6]
                uitsluitend_nacht_meterfactor = elektriciteit[7]
                uitsluitend_nacht_balancering = elektriciteit[8].replace('.', '')
            else:
                enkelvoudig_meterfactor = elektriciteit[0]
                enkelvoudig_balancering = elektriciteit[1]
                tweevoud_dag_meterfactor = elektriciteit[2]
                tweevoud_dag_balancering = elektriciteit[3]
                tweevoud_nacht_meterfactor = elektriciteit[4]
                tweevoud_nacht_balancering = elektriciteit[5]
                uitsluitend_nacht_meterfactor = elektriciteit[6]
                uitsluitend_nacht_balancering = elektriciteit[7].replace('.', '')

            injectie = isoleer_getallen(re.search(r'(injectievolume|De prijs van uw injectie) [\s\S]*?De waarde van de Belpex', text, re.DOTALL).group(0).split())

            enkelvoudig_injectie_meterfactor = injectie[0]
            enkelvoudig_injectie_balancering = "-"+injectie[1]
            tweevoud_dag_injectie_meterfactor = injectie[2]
            tweevoud_dag_injectie_balancering = "-"+injectie[3]
            tweevoud_nacht_injectie_meterfactor = injectie[4]
            tweevoud_nacht_injectie_balancering = "-"+injectie[5]

            enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = dynamisch_meterfactor = dynamisch_balancering = None

        if pdf_map == f"{pdf_repo}\OCTA+_FIXED":
            tarief = 'fixed'

            vaste_vergoeding = isoleer_getallen(re.search(r"(Vaste vergoeding(?: \(€/jaar\))?[\s\S]*?\d+[,.]?\d*\s*(?:Gratis|per jaar)?)", text, re.DOTALL).group(0).split())[0]

            # enkelvoudige_meter = verwijder_letters(re.search(r'(Enkelvoudige meter \d*,\d*|E n k e lv o u d ig e m e te r \d \d ,\d \d)', text, re.MULTILINE).group(0).split())
            # tweevoudige_meter_dag = verwijder_letters(re.search(r'(Piekuren \d*,\d*|P ie k u re n \d \d ,\d \d)', text, re.MULTILINE).group(0).split())
            # tweevoudige_meter_nacht = verwijder_letters(re.search(r'(Daluren \d*,\d*|D a lu re n \d \d ,\d \d)', text, re.MULTILINE).group(0).split())
            # uitsluitend_nacht = verwijder_letters(re.search(r'(Uitsluitend nachtmeter \d*,\d*|U itslu ite n d n a c h tm e te r \d \d ,\d \d|U its lu ite n d n a c h tm e te r \d \d ,\d \d)', text, re.MULTILINE).group(0).split())

            if year == "2023" and month == "november":
                enkelvoudige_meter = "19,77"
                tweevoudige_meter_dag = "21,72"
                tweevoudige_meter_nacht = "17,85"
                uitsluitend_nacht = "18,21"
            elif year == "2023" and month == "oktober":
                enkelvoudige_meter = "19,68"
                tweevoudige_meter_dag = "21,62"
                tweevoudige_meter_nacht = "17,77"
                uitsluitend_nacht = "18,13"
            elif year == "2023" and month == "september":
                enkelvoudige_meter = "20,52"
                tweevoudige_meter_dag = "22,55"
                tweevoudige_meter_nacht = "18,52"
                uitsluitend_nacht = "18,89"
            elif year == "2024" and month == "september":
                enkelvoudige_meter = "16,42"
                tweevoudige_meter_dag = "18,01"
                tweevoudige_meter_nacht = "14,86"
                uitsluitend_nacht = "15,15"
            else:
                enkelvoudige_meter = verwijder_letters(isoleer_getallen(re.search(r'(Enkelvoudige meter \d*,\d*|E n k e lv o u d ig e m e te r \d \d ,\d \d)', text, re.MULTILINE).group(0).split()))
                tweevoudige_meter_dag = verwijder_letters(isoleer_getallen(re.search(r'(Piekuren \d*,\d*|P ie k u re n \d \d ,\d \d)', text, re.MULTILINE).group(0).split()))
                tweevoudige_meter_nacht = verwijder_letters(isoleer_getallen(re.search(r'(Daluren \d*,\d*|D a lu re n \d \d ,\d \d)', text, re.MULTILINE).group(0).split()))
                uitsluitend_nacht = verwijder_letters(isoleer_getallen(re.search(r'(Uitsluitend nachtmeter \d*,\d*|U itslu ite n d n a c h tm e te r \d \d ,\d \d|U its lu ite n d n a c h tm e te r \d \d ,\d \d)', text, re.MULTILINE).group(0).split()))

            injectie = isoleer_getallen(re.search(r'(Het injectievolume|De prijs van uw injectie) [\s\S]*? . De waarde van de Belpex', text, re.DOTALL).group(0).split())

            enkelvoudig_injectie_meterfactor = injectie[0]
            enkelvoudig_injectie_balancering = "-"+injectie[1]
            tweevoud_dag_injectie_meterfactor = injectie[2]
            tweevoud_dag_injectie_balancering = "-"+injectie[3]
            tweevoud_nacht_injectie_meterfactor = injectie[4]
            tweevoud_nacht_injectie_balancering = "-"+injectie[5]

            groene_stroom_bijdrage = isoleer_getallen(re.search(r'Kosten groene stroom [\s\S]*?Kosten', text, re.DOTALL).group(0).split())[0]
            wkk = isoleer_getallen(re.search(r'Kosten WKK [\s\S]*?\n', text, re.DOTALL).group(0).split())[0]

            enkelvoudig_meterfactor = enkelvoudig_balancering = tweevoud_dag_meterfactor = tweevoud_dag_balancering = tweevoud_nacht_meterfactor = tweevoud_nacht_balancering = uitsluitend_nacht_meterfactor = uitsluitend_nacht_balancering = dynamisch_meterfactor = dynamisch_balancering = None

        if pdf_map == f"{pdf_repo}\OCTA+_SMART_VARIABLE":
            tarief = 'smartvariable'

            vaste_vergoeding = isoleer_getallen(re.search(r"(?i)(Vaste vergoeding(?: \(€/jaar\))?[\s\S]*?\d+[,.]?\d*\s*(?:Gratis|per jaar)?)", text, re.DOTALL).group(0).split())[0]

            #administratieve kost is enkel bij octa, die sla ik over

            groene_stroom_bijdrage = isoleer_getallen(re.search(r'Kosten groene stroom [\s\S]*?Kosten', text, re.DOTALL).group(0).split())[0]
            wkk = isoleer_getallen(re.search(r'Kosten WKK [\s\S]*?\n', text, re.DOTALL).group(0).split())[-1]

            elektriciteit = isoleer_getallen(re.search(r'elektriciteitsprijs [\s\S]*?AMR', text, re.DOTALL).group(0).split())
            print(f'elektriciteit: {elektriciteit}')
            if len(elektriciteit) > 8:
                enkelvoudig_meterfactor = elektriciteit[1]
                enkelvoudig_balancering = elektriciteit[2]
                tweevoud_dag_meterfactor = elektriciteit[3]
                tweevoud_dag_balancering = elektriciteit[4]
                tweevoud_nacht_meterfactor = elektriciteit[5]
                tweevoud_nacht_balancering = elektriciteit[6]
                uitsluitend_nacht_meterfactor = elektriciteit[7]
                uitsluitend_nacht_balancering = elektriciteit[8].replace('.', '')
            else:
                enkelvoudig_meterfactor = elektriciteit[0]
                enkelvoudig_balancering = elektriciteit[1]
                tweevoud_dag_meterfactor = elektriciteit[2]
                tweevoud_dag_balancering = elektriciteit[3]
                tweevoud_nacht_meterfactor = elektriciteit[4]
                tweevoud_nacht_balancering = elektriciteit[5]
                uitsluitend_nacht_meterfactor = elektriciteit[6]
                uitsluitend_nacht_balancering = elektriciteit[7].replace('.', '')

            injectie = isoleer_getallen(re.search(r'(injectievolume|De prijs van uw injectie) [\s\S]*?De waarde van de Belpex', text, re.DOTALL).group(0).split())

            enkelvoudig_injectie_meterfactor = injectie[0]
            enkelvoudig_injectie_balancering = "-"+injectie[1]
            tweevoud_dag_injectie_meterfactor = injectie[2]
            tweevoud_dag_injectie_balancering = "-"+injectie[3]
            tweevoud_nacht_injectie_meterfactor = injectie[4]
            tweevoud_nacht_injectie_balancering = "-"+injectie[5]

            enkelvoudige_meter = tweevoudige_meter_dag = tweevoudige_meter_nacht = uitsluitend_nacht = dynamisch_meterfactor = dynamisch_balancering = None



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

    csv_energieprijs_path = rf"{output_map}\Octa+{tarief}.csv"

    df_energieprijs.to_csv(csv_energieprijs_path, mode='a', index=False, header=not os.path.exists(csv_energieprijs_path))

    print("🚀 ALLE PDF'S WERDEN SUCCESVOL TOEGEVOEGD")
    os.startfile(csv_energieprijs_path)