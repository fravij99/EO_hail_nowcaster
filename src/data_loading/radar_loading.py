import xarray as xr
import datetime
import numpy as np
import matplotlib.pyplot as plt

# Dataset Zarr cloud-optimized per i radar della Protezione Civile
# Rif. ArcoDataHub: Surface Rainfall Intensity (SRI)
RADAR_ZARR_URL = "https://api.arcodatahub.com/S3/italian-radar-dpc-sri.zarr"

# Bounding Box per Milano [min_lon, min_lat, max_lon, max_lat]
BBOX_MILAN = [9.05, 45.40, 9.30, 45.55]

def load_radar_data(time_start: str, time_end: str, bbox=BBOX_MILAN):
    """
    Carica i dati storici del radar DPC (SRI - Surface Rainfall Intensity)
    per una finestra temporale e un bounding box specificato.
    
    ATTENZIONE: Questo richiede zarr e fsspec.
    Se l'URL non fosse accessibile, andrà configurato l'accesso alle API REST DPC ufficiali.
    """
    print(f"\n[Radar DPC] Caricamento dati da {time_start} a {time_end}...")
    try:
        # Apre il dataset lazy via Zarr
        ds = xr.open_zarr(RADAR_ZARR_URL, consolidated=True)
        
        # Filtra temporalmente
        ds_time = ds.sel(time=slice(time_start, time_end))
        
        # Ipotizzando che il dataset abbia coordinate 'lon' e 'lat'
        # Filtra spazialmente (potrebbe essere necessario riproiettare se le coord sono in UTM)
        if "lon" in ds_time.coords and "lat" in ds_time.coords:
            ds_area = ds_time.sel(
                lon=slice(bbox[0], bbox[2]),
                lat=slice(bbox[1], bbox[3]) # Nota: verificare se lat è crescente o decrescente
            )
        else:
            print("[Radar DPC] Coordinate lon/lat non trovate direttamente, carico l'intero grid temporale.")
            ds_area = ds_time
            
        print(f"[Radar DPC] Caricati {len(ds_area.time)} frame temporali.")
        return ds_area
        
    except Exception as e:
        print(f"[Radar DPC] Errore nel caricamento dei dati: {e}")
        return None

def plot_radar_sequence(ds, var_name="sri", n_frames=3):
    """Genera un plot sequenziale per ispezionare il movimento."""
    if ds is None or len(ds.time) == 0:
        print("Nessun dato radar da visualizzare.")
        return
        
    times = ds.time.values[:n_frames]
    fig, axes = plt.subplots(1, len(times), figsize=(5 * len(times), 5))
    
    if len(times) == 1:
        axes = [axes]
        
    for ax, t in zip(axes, times):
        frame = ds[var_name].sel(time=t).compute()
        frame.plot(ax=ax, cmap="Blues", vmin=0)
        ax.set_title(str(t)[:16])
        ax.axis("off")
        
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # Esempio di test: un'ora di dati storici (es. durante un temporale estivo noto)
    test_start = "2023-07-21T18:00:00"
    test_end = "2023-07-21T20:00:00"
    
    data = load_radar_data(test_start, test_end)
    if data is not None:
        print(data)
