import os
import time
import pandas as pd
import requests as rq

# Mappatura delle categorie statistiche di Kickest
stats_categories = {
    2: 'Goal e Tiri',
    3: 'Passaggi',
    4: 'Azioni Difensive',
    5: 'Portiere'
}

# Percorso del file di output
output = "../data/25-26.json"


def scrape(category_id):
    """Effettua la richiesta HTTP verso l'API interna di Kickest per una specifica categoria."""
    url = f"https://www.kickest.it/dev/stats/players/table/getStats?category={category_id}&season=12&matchdays=38%2037%2036%2035%2034%2033%2032%2031%2030%2029%2028%2027%2026%2025%2024%2023%2022%2021%2020%2019%2018%2017%2016%2015%2014%2013%2012%2011%2010%209%208%207%206%205%204%203%202%201&mode=1&language=it"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest"
    }

    print(f"Chiamata API in corso per categoria {category_id} ({stats_categories[category_id]})...")
    
    try:
        response = rq.get(url, headers=headers)
        if response.status_code == 200:
            print("-> Dati ricevuti con successo!")
            data = response.json()
            
            # Estrae la lista dei giocatori provando le chiavi più comuni nei JSON
            players = data.get('rows', data.get('data', data))
            return pd.DataFrame(players)
        else:
            print(f"-> Errore nella richiesta HTTP: Stato {response.status_code}")
            return None
    except Exception as e:
        print(f"-> Errore di connessione: {e}")
        return None


# --- GESTIONE LOGICA FILE / SCRAPING ---

df_total = pd.DataFrame()
dati_caricati_da_file = False

# 1. Tentativo di lettura dal file locale esistente
if os.path.exists(output):
    try:
        df_total = pd.read_json(output, orient="records")
        if not df_total.empty:
            print("Dati caricati con successo dal file JSON locale!")
            dati_caricati_da_file = True
        else:
            print("Il file JSON locale esiste ma è vuoto.")
    except Exception as e:
        print(f"File JSON locale corrotto o non valido ({e}). Sarà sovrascritto.")
        df_total = pd.DataFrame()  # Resetta il DataFrame in caso di errore

# 2. Se il file non esiste o è vuoto, si avvia lo scraping totale delle categorie
if not dati_caricati_da_file:
    print("\nFile non trovato o vuoto. Avvio dello scraping totale da Kickest...")
    
    # Assicura la presenza della cartella di destinazione per evitare errori di salvataggio
    os.makedirs(os.path.dirname(output), exist_ok=True)
    
    for id_cat in stats_categories:
        iter_df = scrape(id_cat)
        
        if iter_df is not None and not iter_df.empty:
            id_colonna = 'player_id' 
            
            if df_total.empty:
                # La prima categoria inserisce l'anagrafica completa
                df_total = iter_df
            else:
                # Trova le colonne in comune tra il df_total e il nuovo iter_df
                # Escludiamo 'player_id' perché è la nostra chiave di unione
                colonne_duplicate = [col for col in iter_df.columns if col in df_total.columns and col != id_colonna]
                
                # Rimuove le colonne duplicate dal nuovo DataFrame prima del merge
                iter_df_filtrato = iter_df.drop(columns=colonne_duplicate)
                
                # Unione orizzontale pulita senza conflitti di suffissi
                df_total = pd.merge(df_total, iter_df_filtrato, on=id_colonna, how='outer')
        
        # Pausa di cortesia di 1 secondo per rispettare i limiti del server
        time.sleep(1)
        
    # Salvataggio del database combinato in formato JSON
    if not df_total.empty:
        df_total.to_json(output, orient="records", indent=4)
        print(f"\nScraping completato! Dati uniti e salvati in: {output}")
    else:
        print("\nAttenzione: non è stato possibile recuperare alcun dato dalle API.")

# --- ANALISI E RICERCA DATI ---

print("\n--- ANALISI DATI COMPLETA ---")

# Definisce la colonna corretta del nome (Kickest usa solitamente 'player' o 'name')
nome_colonna = 'player' if 'player' in df_total.columns else 'name'

if nome_colonna in df_total.columns:
    # Ricerca parziale (case insensitive) per gestire variazioni come "R. Leão"
    leao = df_total[df_total[nome_colonna].str.contains("Leao", case=False, na=False)]
    
    if not leao.empty:
        print(f"\nStatistiche trovate per il giocatore cercato (Colonna: {nome_colonna}):")
        print(leao.T)  # Visualizzazione trasposta in verticale per una lettura ottimale
    else:
        print(f"\nNessun calciatore trovato contenente la stringa 'Leao'.")
else:
    print(f"\nColonna per il nome del giocatore non identificata.")
    print(f"Colonne disponibili nel DataFrame: {list(df_total.columns)}")