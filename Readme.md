# EO Climate Prevision - Hail Nowcasting ⛈️📡

Questo progetto punta allo sviluppo di un sistema di **nowcasting probabilistico per la grandine a brevissimo termine (1-2 ore)**, sfruttando la fusione di dati Earth Observation (EO) multimodali e modellazione spazio-temporale.

## Roadmap del Progetto

Il focus è passato dalla semplice previsione climatica a lungo termine alla predizione ad alta frequenza per un problema decisionale concreto (alerting grandine).

### Fase 1: Previsione del Movimento Temporalesco (Attuale)
- **Obiettivo**: Imparare a gestire dati georeferenziati ad alta frequenza e prevedere lo spostamento delle celle temporalesche.
- **Dati**: 
  - Radar meteorologici (riflettività, precipitazione) via DPC / ArcoDataHub Zarr.
  - Satellite Geostazionario (Meteosat SEVIRI/MTG) via EUMETSAT (`eumdac`).
- **Tecniche**: Optical flow (es. Lucas-Kanade tramite `pysteps` o `opencv`) per l'estrapolazione del movimento.

### Fase 2: Introduzione della Grandine
- **Obiettivo**: Ricavare una "probability of hail" anziché solo il movimento.
- **Dati**: Integrazione di un ground truth di eventi grandinigeni (segnalazioni, stazioni meteo, database eventi estremi).

### Fase 3: Fisica e Data Fusion
- **Obiettivo**: Fondere radar, satellite (cloud top temp) e dati a terra (umidità, vento, instabilità).
- **Tecniche**: Modelli fisici e Machine Learning (Physics-Informed ML) per inferire lo stato latente della nube che favorisce lo sviluppo della grandine.

## Struttura del Codice

- `src/data_loading/`: Script per il prelievo dati:
  - `radar_loading.py`: Dati radar DPC (Zarr).
  - `meteosat_loading.py`: Dati satellitari geostazionari (EUMETSAT).
  - `api_loading.py`: (Legacy) Dati a bassa frequenza (Sentinel, MODIS, ERA5).
- `src/nowcasting/`: Script di inferenza.
  - `optical_flow.py`: Calcolo del moto ed estrapolazione a t+1.

## Requisiti

Vedi `requirements.txt`. Per usare il sistema, installare le dipendenze in un ambiente virtuale:
```bash
pip install -r requirements.txt
```
*Nota*: per scaricare dati Meteosat, è necessario configurare le variabili d'ambiente `EUMETSAT_CONSUMER_KEY` e `EUMETSAT_CONSUMER_SECRET`.