# Rhythmbox to Surfans Playlist Sync

Un potente script in Python per esportare e sincronizzare le playlist di **Rhythmbox** (sia statiche che automatiche) verso lettori MP3 hardware (come i dispositivi **Surfans**, FiiO, Hidizs, ecc.) che leggono file `.m3u`.

## 🚀 Funzionalità

* **Piena compatibilità con le Playlist Automatiche**: Supporta filtri per Anno, Rating (stelle), Conteggio ascolti (PlayCount), Genere e Commenti.
* **Supporto Playlist Statiche**: Esporta correttamente anche le playlist create manualmente (es. "Preferiti").
* **Gestione Limiti**: Rispetta i limiti di Rhythmbox basati sul numero di brani (es. "Top 24") o sulla durata totale (es. "Max 180 minuti").
* **Pulizia Intelligente**: Svuota la cartella di destinazione prima di ogni sincronizzazione per evitare file "fantasma".
* **Encoding HW-Ready**: Salva i file in `UTF-8-SIG` (BOM) per garantire che i caratteri speciali siano letti correttamente dai firmware dei lettori hardware.
* **Percorsi Relativi**: Genera file `.m3u` con percorsi relativi, rendendo la cartella delle playlist portabile su schede SD.

---

## 🛠 Requisiti

### 1. Installazione di Python 3
Lo script richiede Python 3. Se non è presente sul tuo sistema (es. Linux Mint, Ubuntu), installalo aprendo il terminale e digitando:

```bash
sudo apt update
sudo apt install python3
```

### 2. Configurazione Percorsi
Prima di lanciare lo script, apri il file `gen_surfans_playlists_from_rhythmbox.py` e verifica che i percorsi nella sezione `CONFIGURAZIONE` siano corretti per il tuo sistema:

```python
# Esempio di configurazione predefinita
PATH_PLAYLISTS = os.path.expanduser("~/.local/share/rhythmbox/playlists.xml")
PATH_DB = os.path.expanduser("~/.local/share/rhythmbox/rhythmdb.xml")
DEST_DIR = os.path.expanduser("~/Musica/Libreria musicale/_Playlists")
```

---

## 💻 Utilizzo

### Lancio Manuale
Apri il terminale nella cartella dove hai scaricato lo script ed esegui:

```bash
python3 sync_surfans.py
```

## 📂 Struttura del Database
Lo script interagisce con l'ecosistema Rhythmbox leggendo i file XML locali.



* **rhythmdb.xml**: Contiene i metadati di ogni brano (rating, genere, ultima riproduzione).
* **playlists.xml**: Contiene le definizioni dei filtri per le playlist automatiche e le liste di file per quelle statiche.

---

## ⚠️ Note importanti
* Lo script è testato su **Linux Mint** e **Ubuntu**.
* Assicurati che la cartella di destinazione (`_Playlists`) sia all'interno della stessa gerarchia della tua musica per permettere il calcolo corretto dei percorsi relativi.

---

## 📄 Licenza
Distribuito sotto licenza MIT. Vedi `LICENSE` per ulteriori informazioni.
