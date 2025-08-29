# Sprint 0

13/2 - 27/2

## Screenshots

### Scrumboard

![sprint](Documentation/Sprint0/ActiveSprint.png)

de schattingen zijn we vergeten vastleggen maar waren als volgt:

| Taak                    | Geschatte tijd | Toegewezen aan |
| ----------------------- | -------------- | -------------- |
| Sterschema maken        | 4u             | Renaud         |
| Document doorlopen      | 15min          | iedereen       |
| CSV opstellen           | 4u             | Wesley         |
| Aanvragen VM            | 1u             | Gauthier       |
| Projectopgave doornemen | 1u             | iedereen       |

### Backlog

![backlog](Documentation/Sprint0/Backlog.png)

### Burndown chart

![burndown chart](Documentation/Sprint0/burndownChart.png)

### Gelogde uren

![gelogde uren](Documentation/Sprint0/HoursLogged.png)

## Stand up (27/2)

### Gauthier:

- Wat heb ik vorige week gedaan?  
  Omdat ik wat technische problemen heb doe ik nog steeds mijn best met de opdrachten die ik kan doen. IK heb mij vooral bezig gehouden met het dossier op te bouwen en het te in orde krijgen voor de aanvraag van de virtuele machine.

- Wat wil ik volgende week doen?  
  Volgende week hoop ik dat mijn technische problemen opgelost zijn en ik de virtuele machine kan instellen zodat we deze kunnen gebruiken in het project.

- Welke problemen zijn er?  
  Op dit moment zijn er geen problemen, alleen dat ik geen toegang heb tot mijn laptop en alles moet doen op een oude computer thuis. Daarom vraag ik of er administratieve of opdrachten die ik met mijn gelimiteerde mogelijkheden inorde kan brengen. Maar omdat ik geen ssh sleutel meer heb van de aanvraag van de vm zal ik dit nog moeten in orde brengen als ik mij laptop terug heb.

### Renaud:

- Wat heb ik vorige week gedaan?  
  Ik heb mij bezig gehouden met het maken van een sterschema voor de DWH. Ik heb ook een tijdelijk databank opgezet op mijn eigen laptop omdat we de virtuele computer nog niet van het VIC gekregen hebben. Hierop heb ik al de verschillende csv bestanden mee geimporteerd door gebruik te maken van pyhton. Zowel als de dimDate en dimTime tabellen aangemaakt en opgevuld.

- Wat wil ik volgende week doen?  
  Tijdens sprit 1 zal ik mij voornamelijk focussen op het scrapen van de weerdata als ook het automatiseren hiervan voor in de toekomst automatisch weerdata te gaan opvragen en toevoegen aan de DWH.

- Welke problemen zijn er?  
  Heb problemen gehad met het opstellen van een lokale databank. Ik vond maar niet hoe ik de identificatie methode van microsoft sql server moest veranderen zodat er niet automatisch word ingelogd via windows authenticator. Waardoor mijn databank urls maar niet bleven werken. Uiteindelijk heb ik opgelost door een docker container te starten en daarmee conecteren ging veel makkelijker.

### Wesley:

- Wat heb ik vorige week gedaan?  
  Ik ben een week later toegewezen aan de groep omdat het aantal personen niet uitkwam, daarom heb ik nog niet heel veel kunnen doen.
  Ik heb wel de opgave al doorgenomen en heb de scripts gemaakt voor dim_weather en dim_weatherstation.

- Wat wil ik volgende week doen?  
  Volgende week wil ik de conversiescripts schrijven voor de verschillende energieleveranciers.
  Dan kan ik evt ook helpen met het opvullen van de DWH met deze csv-bestanden.

- Welke problemen zijn er?  
  Tijdens sprint 0 waren er nog veel onduidelijkheden waardoor we een achterstand hebben opgebouwd. Zo hadden we over het hoofd gezien dat
  er voor elke tabel een python-script moest geschreven worden. Over het algemeen zal het geen al te groot probleem zijn om deze achterstand weg te werken.

## Feedback lectoren

### Wat vinden de lectoren goed?

Dat we de Dimdate en Dimtime op een goede manier hebben ingevuld in de databank

### Wat moet er veranderd worden?

We moeten beter de opgaven doorlezen en begrijpen wat er van ons wordt verwacht.
Ook zullen we beter en regelmatiger moeten communiceren

## Retrospectieve

### Werd de sprint behaald?

- Gauthier  
  Het sterschema werd gemaakt, de aanvraag voor de VM, CSV’s opstellen met historiek energieprijzen en de opgave doornemen.

- Renaud  
  Het sterschema werd gemaakt, de aanvraag voor de VM, CSV’s opstellen met historiek energieprijzen, de opgave doornemen en een tijdelijk databank met de verschillende data aangemaakt.

- Wesley  
  De sprint werd niet gehaald, we hebben gedaan wat er in de sprint stond maar hadden hier niet alles ingezet. Hierdoor hebben we enkel de VM aangevraagd, de csv's in de databank gezet voor dimdate, dimtime, dimweatherstation en dimweather en hebben we nu een sterschema.

### Wat liep er fout/goed?

- Gauthier  
  Het was wat vervelend in het begin dat we een tijdje moesten wachten op een nieuw groepslid omdat we maar met 2 waren dus hebben we daar wel wat tijd aan verloren maar toen we ons nieuw lid hadden zijn we er meteen ingevlogen en begonnen met de taak verdeling.

- Renaud  
  Niet alle deliverables waren behaald tijdens sprint 0. Dit kwam deels door een beetje verwarring tussen de groeps leden en slechte communicatie ook omdat we pas na een week een volledig groepje hadden. We hebben dit nu ondertussen allemaal beseft en zullen er in de volgende sprints extra goed opletten zodat dit niet nog eens zal voorvallen.

- Wesley  
  Het begin liep niet soepel omdat ik pas na 1 week in de groep zat en de communicatie was ook niet aanwezig. De groep opzich is goed, iedereen kan met elkaar overweg en de communicatie is wel aan het verbeteren.

### Wat ga je veranderen/beter doen?

- Gauthier  
  Ik ga zelf meer vragen naar de stand van zaken in het project en vaker communiceren zodat de groeps dynamiek wat dichter bij elkaar komt.

- Renaud  
  De taken heel goed op voorhand verdelen en doorheen de verschillende sprints meer tussen door aan elkaar vragen hoe het gaat en wat we kunnen doen om te helpen of vragen optelossen.

- Wesley  
  Meer notities nemen, over het algemeen georganiseerder werken. Ook stel ik voor om regelmatiger stand-ups te doen en ga ik me meer inzetten om de communicatie soepel te laten verlopen.
