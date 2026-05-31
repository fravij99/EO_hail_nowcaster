import os
import eumdac
from datetime import datetime, timedelta

def get_eumdac_client():
    """
    Inizializza il client EUMDAC utilizzando le credenziali lette dalle variabili d'ambiente.
    Registrarsi su: https://user.eumetsat.int/
    """
    consumer_key = os.environ.get("EUMETSAT_CONSUMER_KEY")
    consumer_secret = os.environ.get("EUMETSAT_CONSUMER_SECRET")
    
    if not consumer_key or not consumer_secret:
        print("[Meteosat] ERRORE: Credenziali EUMETSAT mancanti.")
        print("[Meteosat] Imposta le variabili d'ambiente EUMETSAT_CONSUMER_KEY e EUMETSAT_CONSUMER_SECRET.")
        return None
        
    try:
        credentials = (consumer_key, consumer_secret)
        token = eumdac.AccessToken(credentials)
        try:
            print(f"[Meteosat] Access token ottenuto. Scade: {token.expiration}")
        except Exception:
            pass
        return eumdac.DataStore(token)
    except Exception as e:
        print(f"[Meteosat] Errore di autenticazione: {e}")
        return None

def search_meteosat_data(start_time: datetime, end_time: datetime, collection_id="EO:EUM:DAT:MSG:HRSEVIRI"):
    """
    Cerca dati Meteosat SEVIRI (o MTG FCI) nel range temporale specificato.
    Il default `EO:EUM:DAT:MSG:HRSEVIRI` si riferisce a High Rate SEVIRI (15 min).
    Per Rapid Scan Service (5 min) si usa: `EO:EUM:DAT:MSG:MSG15-RSS`
    """
    datastore = get_eumdac_client()
    if not datastore:
        return []
        
    print(f"\n[Meteosat] Ricerca dati collezione {collection_id} da {start_time} a {end_time}...")
    try:
        collection = datastore.get_collection(collection_id)
        products = collection.search(
            dtstart=start_time,
            dtend=end_time
        )
        print(f"[Meteosat] Trovati {len(products)} prodotti.")
        return products
    except Exception as e:
        print(f"[Meteosat] Errore nella ricerca: {e}")
        return []

def download_products(products, output_dir="output/meteosat"):
    """Scarica localmente una lista di prodotti EUMETSAT."""
    if not products:
        print("[Meteosat] Nessun prodotto da scaricare.")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    
    for product in products:
        output_path = os.path.join(output_dir, product.title)
        # Alcuni prodotti sono cartelle zip, altri file nativi
        if not os.path.exists(output_path + ".zip") and not os.path.exists(output_path + ".nat"):
            print(f"[Meteosat] Download in corso: {product.title}")
            try:
                with product.open() as fsrc, open(output_path + ".zip", mode="wb") as fdst:
                    fdst.write(fsrc.read())
                print(f"Salvo in: {output_path}.zip")
            except Exception as e:
                print(f"[Meteosat] Errore nel download di {product.title}: {e}")
        else:
            print(f"[Meteosat] {product.title} già presente localmente.")

if __name__ == "__main__":
    # Esempio: ricerca l'ultima ora di dati Rapid Scan
    end = datetime.utcnow()
    start = end - timedelta(hours=1)
    # EO:EUM:DAT:MSG:MSG15-RSS -> Meteosat 5-minute Rapid Scan
    prods = search_meteosat_data(start, end, collection_id="EO:EUM:DAT:MSG:MSG15-RSS")
    # Per test non scarichiamo nulla in automatico a meno che l'utente non lo richieda
    # download_products(prods)
