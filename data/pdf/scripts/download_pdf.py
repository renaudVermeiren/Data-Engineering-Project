import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

#vul hier zelf je gewenste path in
pdf_repo = r"C:\Users\wuyta\Desktop\HG\Jaar2\SEM2\DataEngineeringProject\CSV\pdf's"

base_urls = [
    "https://www.durfbesparen.be/energie/tariefkaarten/1-dats-24/1-4244-elektriciteit",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-eneco/1-4225-zon-wind-flex",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-luminus/1-8113-dynamic",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-octa/1-7460-dynamic",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-octa/1-7062-eco-clear",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-octa/1-7601-fixed",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-octa/1-3126-smart-variabel",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-totalenergies/1-6838-pixel",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-totalenergies/1-6004-pixel-edrive",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-totalenergies/1-7608-pixel-next-vast",
    "https://www.durfbesparen.be/energie/tariefkaarten/1-totalenergies/1-8302-pixie"
]

save_dirs = [
    rf"{pdf_repo}\DATS24\DATS_24_ELEKTRICITEIT",
    rf"{pdf_repo}\ENECO\ENECO_ZON_WIND_FLEX",
    rf"{pdf_repo}\LUMINUS\LUMINUS_DYNAMIC",
    rf"{pdf_repo}\OCTA+\OCTA+_DYNAMIC",
    rf"{pdf_repo}\OCTA+\OCTA+_ECO_CLEAR",
    rf"{pdf_repo}\OCTA+\OCTA+_FIXED",
    rf"{pdf_repo}\OCTA+\OCTA+_SMART_VARIABLE",
    rf"{pdf_repo}\TOTALENERGIES\TOTALENERGIES_PIXEL",
    rf"{pdf_repo}\TOTALENERGIES\TOTALENERGIES_PIXEL_EDRIVE",
    rf"{pdf_repo}\TOTALENERGIES\TOTALENERGIES_PIXEL_NEXT_VAST",
    rf"{pdf_repo}\TOTALENERGIES\TOTALENERGIES_PIXIE"
]

for i in range(13):
    base_url = base_urls[i]
    save_dir = save_dirs[i]
    os.makedirs(save_dir, exist_ok=True)

    # Haal de webpagina op
    response = requests.get(base_url, timeout=10)
    if response.status_code != 200:
        print("❌ Kan de website niet openen!")
        exit()

    soup = BeautifulSoup(response.text, "html.parser")

    # Regex om maand en jaar te herkennen
    pattern = r"(januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december)[\s_-]*(\d{4})"

    # Loop door alle PDF-links
    for link in soup.find_all("a", href=True):
        file_url = urljoin(base_url, link["href"])
        if file_url.endswith(".pdf"):
            # Extract bestandsnaam
            original_name = os.path.basename(file_url)

            # Zoek naar maand + jaar in de naam
            match = re.search(pattern, original_name, re.IGNORECASE)
            if match:
                maand, jaar = match.groups()
                new_name = f"{maand}_{jaar}.pdf"
            else:
                new_name = original_name  # Houd originele naam als maand/jaar niet gevonden wordt

            save_path = os.path.join(save_dir, new_name)

            # Download PDF
            if jaar >= 2023:
                pdf_response = requests.get(file_url, stream=True, timeout=10)
                if pdf_response.status_code == 200:
                    with open(save_path, "wb") as file:
                        for chunk in pdf_response.iter_content(1024):
                            file.write(chunk)
                    print(f"✅ Gedownload als: {new_name}")
                else:
                    print(f"❌ Mislukt: {file_url}")

    print("🎉 Alle downloads voltooid!")

    #je moet achteraf wel de onnodige scripts (bv. voor 2023) manueel verwijderen