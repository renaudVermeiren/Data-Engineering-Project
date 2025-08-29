CREATE TABLE `DimDate` (
  `DateKey` int PRIMARY KEY,
  `FullDate` text,
  `NameDay` text,
  `NameMonthDutch` text,
  `NameMonthEN` text,
  `NameDayDutch` text,
  `NameDayEN` text,
  `weekday` int,
  `NameQuarter` text,
  `NumberQuarter` text,
  `Year` int
);

CREATE TABLE `FactEnergiePrijs` (
  `DateKey` int,
  `TimeKey` int,
  `ContractKey` int,
  `vasteVergoeding` float,
  `enkelvoudige_meter` float,
  `tweevoudige_meter_dag` float,
  `tweevoudige_meter_nacht` float,
  `uitsluitend_nachtmeter` float,
  PRIMARY KEY (`DateKey`, `TimeKey`, `ContractKey`)
);

CREATE TABLE `DimTime` (
  `TimeKey` int PRIMARY KEY,
  `Hour` int,
  `Minutes` int,
  `Seconds` int,
  `Fulltime` text,
  `TimeAM_PM` text
);

CREATE TABLE `DimWeatherStation` (
  `WeatherStationKey` int PRIMARY KEY,
  `WeatherStationName` text,
  `Point` text,
  `Latitude` float,
  `Longitude` float,
  `Altitude` float
);

CREATE TABLE `FactWeather` (
  `DateKey` int NOT NULL,
  `TimeKey` int NOT NULL,
  `WeatherStationKey` int NOT NULL,
  `PrecipQuantity` float,
  `TempAvg` float,
  `TempMax` float,
  `TempMin` float,
  `TempGrassPt100Avg` float,
  `TempSoilAvg` float,
  `TempSoilAvg5cm` float,
  `TempSoilAvg10cm` float,
  `TempSoilAvg20cm` float,
  `TempSoilAvg50cm` float,
  `WindSpeed10m` float,
  `WindSpeedAvg30m` float,
  `WindGustsSpeed` float,
  `HumidityRelShelterAvg` float,
  `Pressure` float,
  `SunDuration` float,
  `ShortWaveFromSkyAvg` float,
  `SunIntAvg` float,
  PRIMARY KEY (`DateKey`, `TimeKey`, `WeatherStationKey`)
);

CREATE TABLE `FactBelpex` (
  `DateKey` int NOT NULL,
  `TimeKey` int NOT NULL,
  `BelpexPrice` float,
  `Belpex_RLP_MPrice` float,
  PRIMARY KEY (`DateKey`, `TimeKey`)
);

CREATE TABLE `DimUser` (
  `UserKey` int PRIMARY KEY,
  `Warmtepomp_Indicator` bit,
  `Elektrisch_Voertuig_Indicator` bit,
  `PV_Installatie_Indicator` bit,
  `Contract_categorie` text
);

CREATE TABLE `FactUserData` (
  `UserKey` int NOT NULL,
  `DateKey` int NOT NULL,
  `TimeKey` int NOT NULL,
  `Volume_Afname_kWh` float,
  `Volume_Injectie_kWh` float,
  `NettarievenKey` int,
  PRIMARY KEY (`UserKey`, `DateKey`, `TimeKey`)
);

CREATE TABLE `DimNetbeheerder` (
  `NetbeheerderKey` int PRIMARY KEY,
  `naam` text
);

CREATE TABLE `FactNettarieven` (
  `NettarievenKey` int PRIMARY KEY,
  `netbeheerderKey` int,
  `start_dateKey` int,
  `end_dateKey` int,
  `Capaciteitstarief_digitale_meter` float,
  `Afnametarief_Digitale_meter_Normaal` float,
  `Afnametarief_Digitale_meter_exclusief_nacht` float,
  `Capaciteitstarief_klassieke_meter` float,
  `Afnametarief_klassieke_meter_normaal` float,
  `Afnametarief_klassieke_meter_exclusief_nacht` float,
  `prosumententarief` float,
  `Tarief_databeheer_Jaar_en_maandgelezen_meters` float,
  `Tarief_databeheer_Kwartiergelezen_meters` float
);

CREATE TABLE `FactBelasting` (
  `BelastingKey` int PRIMARY KEY,
  `start_dateKey` int,
  `end_dateKey` int,
  `Energiebijdrage` float,
  `accijns_verbruik_tussen_0_en_3000_kWh` float,
  `accijns_verbruik_tussen_3000_en_20000_kWh` float,
  `accijns_verbruik_tussen_20000_en_50000_kWh` float,
  `accijns_verbruik_tussen_50000_en_100000_kWh` float,
  `bijdrage_energiefond_residentieel` float,
  `bijdrage_energiefond_niet_residentieel` float
);

CREATE TABLE `DimContract` (
  `ContractKey` int PRIMARY KEY,
  `typeContract` text,
  `leverancierNaam` text
);

ALTER TABLE `FactWeather` ADD FOREIGN KEY (`DateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactWeather` ADD FOREIGN KEY (`TimeKey`) REFERENCES `DimTime` (`TimeKey`);

ALTER TABLE `FactWeather` ADD FOREIGN KEY (`WeatherStationKey`) REFERENCES `DimWeatherStation` (`WeatherStationKey`);

ALTER TABLE `FactBelpex` ADD FOREIGN KEY (`DateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactBelpex` ADD FOREIGN KEY (`TimeKey`) REFERENCES `DimTime` (`TimeKey`);

ALTER TABLE `FactUserData` ADD FOREIGN KEY (`UserKey`) REFERENCES `DimUser` (`UserKey`);

ALTER TABLE `FactUserData` ADD FOREIGN KEY (`DateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactUserData` ADD FOREIGN KEY (`TimeKey`) REFERENCES `DimTime` (`TimeKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`netbeheerderKey`) REFERENCES `DimNetbeheerder` (`NetbeheerderKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`start_dateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`end_dateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`NettarievenKey`) REFERENCES `FactUserData` (`NettarievenKey`);

ALTER TABLE `FactEnergiePrijs` ADD FOREIGN KEY (`DateKey`) REFERENCES `DimDate` (`DateKey`);

ALTER TABLE `FactEnergiePrijs` ADD FOREIGN KEY (`TimeKey`) REFERENCES `DimTime` (`TimeKey`);

ALTER TABLE `FactEnergiePrijs` ADD FOREIGN KEY (`ContractKey`) REFERENCES `DimContract` (`ContractKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`start_dateKey`) REFERENCES `FactNettarieven` (`NettarievenKey`);

ALTER TABLE `FactNettarieven` ADD FOREIGN KEY (`end_dateKey`) REFERENCES `FactNettarieven` (`start_dateKey`);
