# REST API assets

## Inhoudsopgave

### Inleiding

### Base URL

### Endpoints

#### /verbruik

#### /zonuren

#### /belpex

#### /apidocs

### Voorbeelden

## Inleiding

De Energie Data API biedt een gestructureerde manier om energiegegevens op te halen en nieuwe data toe te voegen via een Flask backend. Dit document beschrijft de verschillende beschikbare endpoints, hun parameters en voorbeeldaanvragen.

### Base URL

http://vichogent.be:40159

### Endpoints

#### /verbruik

- Methode: GET

- Beschrijving: Haal het totale verbruik en injectie op voor een gebruiker in een bepaalde maand.

- Query Parameters:

  - ean (string, verplicht): EAN-ID van de gebruiker.

  - maand (string, verplicht): Maand in de vorm JJJJMM (bv. 202205).

- Response:

  - 200 OK: Een array van objecten met de volgende eigenschappen:

  - totaal_verbruik (number): Het totale verbruik.

  - totaal_injectie (number): Het totale injectie.

#### /zonuren

- Methode: GET

- Beschrijving: Haal gemiddelde zonuren op voor de afgelopen 31 dagen op een meetstation.

- Query Parameters:

  - station_id (string, verplicht): ID van het weatherstation.

- Response:

  - 200 OK: Een array van objecten met de volgende eigenschappen:

  - datum (string, datum-formaat): De datum van de meting.

  - gemiddelde_zonuren (number): Het gemiddelde aantal zonuren.

#### /belpex

- Methode: POST

- Beschrijving: Voeg een nieuwe Belpex-waarde toe.

- Body Parameters:

  - soort (string, verplicht): Type waarde (hourly of monthly).

  - timestamp (string, datum-formaat, verplicht): Datum van de waarde.

  - value (number, verplicht): De toe te voegen waarde.

- Response:

  - 200 OK: Waarde succesvol toegevoegd.

  - 400 Bad Request: Ongeldige input.

#### /apidocs

- Methode: GET

- Beschrijving: Documentatie

- Parameters: /

- Response:

  - 200 OK: Documentatie succesvol opgehaald

  - 400 Bad Request: Documentatie niet beschikbaar

### Voorbeelden

GET /verbruik?ean=1234567890123&maand=202304

{
"totaal_verbruik": 1500.5,
"totaal_injectie": 200.0
}

GET /zonuren?station_id=WS123

[
{
"datum": "2025-05-01",
"gemiddelde_zonuren": 5.2
},
{
"datum": "2025-05-02",
"gemiddelde_zonuren": 6.1
}
]

POST /belpex

{
"soort": "hourly",
"timestamp": "2025-05-08",
"value": 45.7
}

Response:
200 OK
