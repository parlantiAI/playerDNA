import pandas as pd
import requests as rq

# Mappatura delle categorie basata sui parametri reali del sito
# Nel tuo URL c'è "category=2" (che corrisponde a Goal e Tiri)
stats_categories = {
    1: '1',  # Generale
    2: '2',  # Goal e Tiri
    3: '3',  # Passaggi
    4: '4',  # Azioni Difensive
    5: '5'   # Portiere
}

# Costruiamo l'URL usando i parametri esatti che hai scovato
# Sostituiamo category con la variabile per renderlo dinamico
category_id = stats_categories[1] # Cambia l'indice per cambiare categoria
url = f"https://www.kickest.it/dev/stats/players/table/getStats?category={category_id}&season=12&matchdays=38%2037%2036%2035%2034%2033%2032%2031%2030%2029%2028%2027%2026%2025%2024%2023%2022%2021%2020%2019%2018%2017%2016%2015%2014%2013%2012%2011%2010%209%208%207%206%205%204%203%202%201&mode=1&language=it"

# Definiamo gli Headers per simulare il browser ed evitare blocchi
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest" # Dice al server che è una richiesta AJAX
}

print("Richiesta dati in corso...")
response = rq.get(url, headers=headers)

if response.status_code == 200:
    print("Dati ricevuti con successo!")
    
    data = response.json()

    giocatori = data.get('rows', data.get('data', []))
    
    # Se 'giocatori' è una lista di dizionari fornita dal JSON:
    df = pd.DataFrame(giocatori)

    # Mostra le prime righe del tabellone
    print(df)
        
        
else:
    print(f"Errore nella richiesta: {response.status_code}")