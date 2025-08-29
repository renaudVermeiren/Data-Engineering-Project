import time
import fitz
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import urllib
import re
import pdfplumber
from collectconfig import WATCH_DIRS, CONTRACT_TYPES
import pandas as pd

# voor de observer heb ik gebruik gemaakt van een LLM omdat ik er zelf niet aan uit kon wat de meest efficiente manier is om dit te doen.
headers_energieprijs = ['vaste_vergoeding', 'enkelvoudige_meter', 'tweevoudige_meter_dag',
                        'tweevoudige_meter_nacht', 'uitsluitend_nacht', 'enkelvoudig_meterfactor',
                        'enkelvoudig_balancering', 'tweevoud_dag_meterfactor', 'tweevoud_dag_balancering',
                        'tweevoud_nacht_meterfactor', 'tweevoud_nacht_balancering',
                        'uitsluitend_nacht_meterfactor', 'uitsluitend_nacht_balancering', 'dynamisch_meterfactor',
                        'dynamische_balancering', 'enkelvoudig_injectie_meterfactor', 'enkelvoudig_injectie_balancering',
                        'tweevoud_dag_injectie_meterfactor', 'tweevoud_dag_injectie_balancering',
                        'tweevoud_nacht_injectie_meterfactor', 'tweevoud_nacht_injectie_balancering',
                        'groene_stroom_bijdrage', 'WKK', 'DateKey', 'ContractKey']
df_energie = pd.DataFrame(columns=headers_energieprijs)

class TariefkaartHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.endswith('.pdf'):
            for leverancier, path in WATCH_DIRS.items():
                if path in event.src_path:
                    contract_type = CONTRACT_TYPES[leverancier]
                    print(f"Nieuw PDF-bestand gedetecteerd: {event.src_path} (Type: {contract_type})")
                    # Start verwerking
                    verwerk_tariefkaart(event.src_path, leverancier, contract_type)

def get_engine():
    connection_string = (
        "Driver={ODBC Driver 18 for SQL Server};"
        "Server=;"
        "Database=;"
        "PWD=;"
        "TrustServerCertificate=yes;"
    )
    params = urllib.parse.quote_plus(connection_string)
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
    return engine

def verwijder_letters(lijst):
    newlist = []
    for item in lijst:
        if item in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ',0', ',1', ',2', ',3', ',4', ',5', ',6', ',7', ',8', ',9']:
            newlist.append(item)
    number = ''
    for digit in newlist:
        number = number + digit
    return number

def vervang(string):
    print(f'string: {string}')
    return string.replace(',', '.').replace('(', '').replace(')', '').replace('"', '').replace(';', '').replace('BELPEX', '').replace('M_RLP+', '').replace('*', '').replace('M', '')

def isoleer_getallen(lijst):
        pattern = re.compile(r'^\(?-?\d+([.,]\d+)?\)?$')
        return [value for value in lijst if pattern.match(str(value))]

def startdate(maand, jaar):
    match maand:
        case "januari":
            startdatum = f'{jaar}0101'
        case"februari":
            startdatum = f'{jaar}0201'
        case "maart":
            startdatum = f'{jaar}0301'
        case "april":
            startdatum = f'{jaar}0401'
        case "mei":
            startdatum = f'{jaar}0501'
        case "juni":
            startdatum = f'{jaar}0601'
        case "juli":
            startdatum = f'{jaar}0701'
        case "augustus":
            startdatum = f'{jaar}0801'
        case "september":
            startdatum = f'{jaar}0901'
        case "oktober":
            startdatum = f'{jaar}1001'
        case "november":
            startdatum = f'{jaar}1101'
        case "december":
            startdatum = f'{jaar}1201'
    return startdatum

def verwerk_tariefkaart(pad, leverancier, contract_type):
    print(f"Verwerking gestart voor {leverancier} ({contract_type})")

# Meerdere watchers starten
observer = Observer()
for path in WATCH_DIRS.values():
    if os.path.exists(path):
        print(f"Watching directory: {path}")
        event_handler = TariefkaartHandler()
        observer.schedule(event_handler, path, recursive=False)

observer.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()
observer.join()

def dats(pdf_path):
    pdf_bestand = os.path.basename(pdf_path)
    print(f'currently processing: {pdf_path}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    dateKey = startdate(month, int(year))
    contractKey = 10

    vasteVergoedingPattern = 'VASTE VERGOEDING \(€/jaar\)\s+\d{1,3},\d{2}'

    vaste_vergoeding = re.search(vasteVergoedingPattern, text, re.MULTILINE).group(0).split()[3].replace(',', '.').replace('(', '').replace(')', '')

    enkelvoudige_meter = None
    tweevoudige_meter_dag = None
    tweevoudige_meter_nacht = None
    uitsluitend_nacht = None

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

    rij_energieprijs = [vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk, dateKey, contractKey]
    
    df_energie.add(rij_energieprijs)

def eneco(pdf_path):
    pdf_bestand = os.path.basename(pdf_path)
    print(f'currently processing: {pdf_path}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    dateKey = startdate(month, int(year))
    contractKey = 11

    prijzenPattern = "\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+\d{1,3},\d{2}\s+> [Maandprijs|Kwartaalprijs]"
    factorenPattern = "^.*> Tariefformule$"
    wkkPattern = "stroom en WKK Vlaanderen[\s\S]*?(\d+,\d+)"
    injectieFactorenPattern = "INJECTIE[\s\S]*?Tariefformule"
    prijzen = isoleer_getallen(re.search(prijzenPattern, text, re.MULTILINE).group(0).split())
    factoren = isoleer_getallen(re.search(factorenPattern, text, re.MULTILINE).group(0).split())
    warmtekracht = isoleer_getallen(re.search(wkkPattern, text, re.MULTILINE).group(0).split())
    injectieFactoren = isoleer_getallen(re.findall(injectieFactorenPattern, text, re.MULTILINE)[-1].split("Maandprijs")[1].split())

    vaste_vergoeding = prijzen[0]

    enkelvoudige_meter = None
    tweevoudige_meter_dag = None
    tweevoudige_meter_nacht = None
    uitsluitend_nacht = None

    enkelvoudig_meterfactor = factoren[0]
    enkelvoudig_balancering = factoren[1]
    tweevoud_dag_meterfactor = factoren[2]
    tweevoud_dag_balancering = factoren[3]
    tweevoud_nacht_meterfactor = factoren[4]
    tweevoud_nacht_balancering = factoren[5]
    uitsluitend_nacht_meterfactor = factoren[6]
    uitsluitend_nacht_balancering = factoren[7]
    
    dynamisch_meterfactor = None
    dynamisch_balancering = None

    enkelvoudig_injectie_meterfactor = injectieFactoren[0]
    enkelvoudig_injectie_balancering = injectieFactoren[1]
    tweevoud_dag_injectie_meterfactor = injectieFactoren[2]
    tweevoud_dag_injectie_balancering = injectieFactoren[3]
    tweevoud_nacht_injectie_meterfactor = injectieFactoren[4]
    tweevoud_nacht_injectie_balancering = injectieFactoren[5]

    wkk = warmtekracht[0]
    groene_stroom_bijdrage = wkk

    rij_energieprijs = [vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk, dateKey, contractKey]

    df_energie.add(rij_energieprijs)

def luminus(pdf_path):
    pdf_bestand = os.path.basename(pdf_path)
    print(f'currently processing: {pdf_path}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    dateKey = startdate(month, int(year))
    contractKey = 1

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
    
    rij_energieprijs = [vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk, dateKey, contractKey]

    df_energie.add(rij_energieprijs)

def octa(pdf_path):
    pdf_bestand = os.path.basename(pdf_path)
    print(f'currently processing: {pdf_path}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    dateKey = startdate(month, int(year))
    
    if re.match(r".*OCTA\+_DYNAMIC$", pdf_path):
        tarief = 'dynamic'
        contractKey = 2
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
    
    if re.match(r".*OCTA\+_ECO_CLEAR$", pdf_path):
        tarief = 'ecoclear'
        contractKey = 3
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

    if re.match(r".*OCTA\+_FIXED$", pdf_path):
        tarief = 'fixed'
        contractKey = 4
        vaste_vergoeding = isoleer_getallen(re.search(r"(Vaste vergoeding(?: \(€/jaar\))?[\s\S]*?\d+[,.]?\d*\s*(?:Gratis|per jaar)?)", text, re.DOTALL).group(0).split())[0]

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

    if re.match(r".*OCTA\+_SMART_VARIABLE$", pdf_path):
        tarief = 'smartvariable'
        contractKey = 5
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
    rij_energieprijs = [vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk, dateKey, contractKey]

    df_energie.add(rij_energieprijs)

def total(pdf_path):
    pdf_bestand = os.path.basename(pdf_path)
    print(f'currently processing: {pdf_path}')
    month, year = pdf_bestand.split("_")
    year = year.split('.')[0]

    tables = [] 
    text = ''
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            for table in page.extract_tables():
                tables.append(table)

    dateKey = startdate(month, int(year))
    
    if re.match(r".*TOTALENERGIES\+_PIXEL$", pdf_path):
        tarief = 'pixel'
        contractKey = 7
        pattern = "Maandelijkse?tarief(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule)"

        data = isoleer_getallen(re.search(pattern, text, re.DOTALL).group(0).split())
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
        
    if re.match(r".*TOTALENERGIES\+_PIXEL_EDRIVE$", pdf_path):
        tarief = 'pixel_edrive'
        contractKey = 8
        vasteVergoedingEnWkkPattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule)"
        vasteVerg_tarieven_wkk = isoleer_getallen(re.search(vasteVergoedingEnWkkPattern, text, re.DOTALL).group(0).split())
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

    if re.match(r".*TOTALENERGIES\+_PIXEL_NEXT_VAST$", pdf_path):
        tarief = 'next_vast'
        contractKey = 6
        vasteVergoedingEnWkkPattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule|Deenergieprijs)"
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

    if re.match(r".*TOTALENERGIES\+_PIXIE$", pdf_path):
        tarief = 'pixie'
        contractKey = 9
        pattern = "(?:Maandelijkse?tarief|Daluren)(.*?)(?:De energieprijs|Een forfaitair|De formule|Deformule|Deenergieprijs)"
        
        vasteVerg_wkk_meterfactor = isoleer_getallen(re.search(pattern, text, re.DOTALL).group(0).split())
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
    rij_energieprijs = [vaste_vergoeding, enkelvoudige_meter, tweevoudige_meter_dag,
                        tweevoudige_meter_nacht, uitsluitend_nacht, enkelvoudig_meterfactor,
                        enkelvoudig_balancering, tweevoud_dag_meterfactor, tweevoud_dag_balancering,
                        tweevoud_nacht_meterfactor, tweevoud_nacht_balancering,
                        uitsluitend_nacht_meterfactor, uitsluitend_nacht_balancering, dynamisch_meterfactor,
                        dynamisch_balancering, enkelvoudig_injectie_meterfactor, enkelvoudig_injectie_balancering,
                        tweevoud_dag_injectie_meterfactor, tweevoud_dag_injectie_balancering,
                        tweevoud_nacht_injectie_meterfactor, tweevoud_nacht_injectie_balancering,
                        groene_stroom_bijdrage, wkk, dateKey, contractKey]

    df_energie.add(rij_energieprijs)

def df_to_sql(df, table_name):
    try:
        engine = get_engine()
        with engine.begin() as connection:
            df.to_sql(table_name, con=connection, if_exists='append', index=False)
        print(f"Data succesvol weggeschreven naar tabel `{table_name}`")
    except Exception as e:
        print(f"Fout bij het wegschrijven naar de database: {e}")

df_to_sql(df_energie, "factenergycost")