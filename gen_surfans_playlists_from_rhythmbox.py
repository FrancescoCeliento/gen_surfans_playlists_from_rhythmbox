import xml.etree.ElementTree as ET
import os
import urllib.parse
import time
import re
import html
import shutil # Necessario per svuotare la cartella

# --- CONFIGURAZIONE ---
PATH_PLAYLISTS = os.path.expanduser("~/.local/share/rhythmbox/playlists.xml")
PATH_DB = os.path.expanduser("~/.local/share/rhythmbox/rhythmdb.xml")
DEST_DIR = os.path.expanduser("~/Musica/Libreria musicale/_Playlists")
# ----------------------

def safe_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)

def decode_uri(uri):
    if not uri: return ""
    uri = html.unescape(uri)
    return urllib.parse.unquote(uri.replace('file://', ''))

def get_rel_path(target_file, playlist_dir):
    try:
        return os.path.relpath(target_file, playlist_dir)
    except:
        return target_file

def clear_dest_dir(directory):
    """Svuota la cartella di destinazione prima di iniziare"""
    if os.path.exists(directory):
        print(f"Pulizia cartella: {directory}...")
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"Impossibile eliminare {file_path}: {e}")
    else:
        os.makedirs(directory)

def evaluate_node(song, node):
    if node.tag in ['conjunction', 'subquery']:
        return all(evaluate_node(song, child) for child in node)
    
    prop = node.get('prop')
    val_criterio_raw = node.text if node.text else ""
    val_criterio = val_criterio_raw.split(',')[0].split('.')[0].strip().lower()
    
    attr_map = {
        'date': 'date_raw', 'first-seen': 'first_seen_raw', 'last-played': 'last_played_raw',
        'rating': 'rating', 'genre': 'genre', 'genre-folded': 'genre',
        'artist': 'artist', 'comment': 'comment', 'type': 'type', 'title': 'title', 'play-count': 'play_count'
    }
    
    key = attr_map.get(prop, prop)
    raw_val = song.get(key, "")

    if key in ['date_raw', 'play_count', 'first_seen_raw', 'last_played_raw', 'rating']:
        try:
            song_val_int = int(raw_val) if str(raw_val).isdigit() else 0
            crit_val_int = int(val_criterio)
        except: song_val_int, crit_val_int = 0, 0
        if node.tag == 'less': return song_val_int <= crit_val_int
        elif node.tag == 'greater': return song_val_int >= crit_val_int
        elif node.tag == 'equals': return song_val_int == crit_val_int
    
    if node.tag in ['current-time-within', 'current-time-not-within']:
        try:
            diff = int(time.time()) - int(song.get(key, 0))
            is_within = diff <= int(val_criterio)
            return is_within if node.tag == 'current-time-within' else not is_within
        except: return False

    song_val_str = str(raw_val).strip().lower()
    if node.tag == 'equals': return song_val_str == val_criterio
    elif node.tag == 'like': return val_criterio in song_val_str
    elif node.tag == 'not-like': return val_criterio not in song_val_str
    return True

def run():
    print("--- Sincronizzazione Playlist (V18 - Finale con Pulizia) ---")
    
    # PULIZIA INIZIALE
    clear_dest_dir(DEST_DIR)

    try:
        db_tree = ET.parse(PATH_DB)
        songs = []
        for entry in db_tree.getroot().findall('entry'):
            if entry.get('type') == 'song':
                songs.append({
                    'location': decode_uri(entry.findtext('location', '')),
                    'title': entry.findtext('title', 'Unknown'),
                    'artist': entry.findtext('artist', 'Unknown'),
                    'genre': entry.findtext('genre', ''),
                    'comment': entry.findtext('comment', ''),
                    'rating': entry.findtext('rating', '0'),
                    'date_raw': entry.findtext('date', '0'),
                    'first_seen_raw': entry.findtext('first-seen', '0'),
                    'last_played_raw': entry.findtext('last-played', '0'),
                    'play_count': entry.findtext('play-count', '0'),
                    'duration': int(entry.findtext('duration', '0')),
                    'type': 'song'
                })

        pl_tree = ET.parse(PATH_PLAYLISTS)
        for pl in pl_tree.getroot().findall('playlist'):
            name = pl.get('name')
            if name in ["Libreria", "Coda di riproduzione"]: continue
            
            pl_type = pl.get('type', 'static')
            limit_time = int(pl.get('limit-time', '0'))
            limit_count = int(pl.get('limit-count', '0'))
            songs_found = []

            if pl_type == 'static':
                for loc_node in pl.findall('location'):
                    path = decode_uri(loc_node.text)
                    songs_found.append(get_rel_path(path, DEST_DIR))
            
            elif pl_type == 'automatic':
                conj = pl.find('conjunction')
                if conj is not None:
                    matched = [s for s in songs if evaluate_node(s, conj)]
                    sort_key_raw = pl.get('sort-key', 'Title')
                    rev = pl.get('sort-direction') == '1'
                    sort_map = {'firstseen': 'first_seen_raw', 'year': 'date_raw', 'artist': 'artist', 'playcount': 'play_count', 'title': 'title', 'rating': 'rating'}
                    k = sort_map.get(sort_key_raw.lower().replace("-",""), 'title')
                    def sort_key_func(x):
                        val = x.get(k, "")
                        if str(val).isdigit(): return (0, int(val))
                        return (1, str(val).lower())
                    matched.sort(key=sort_key_func, reverse=rev)
                    if limit_count > 0: matched = matched[:limit_count]
                    if limit_time > 0:
                        curr_t, limited = 0, []
                        for s in matched:
                            if curr_t + s['duration'] <= limit_time:
                                limited.append(s)
                                curr_t += s['duration']
                            else: break
                        matched = limited
                    songs_found = [get_rel_path(s['location'], DEST_DIR) for s in matched]

            if songs_found:
                output_path = os.path.join(DEST_DIR, f"{safe_filename(name)}.m3u")
                with open(output_path, 'w', encoding='utf-8-sig') as f:
                    f.write("\n".join(songs_found) + "\n")
                print(f"OK: {name.ljust(25)} | Brani: {len(songs_found)}")

        print("\nSincronizzazione completata con successo!")

    except Exception as e:
        print(f"Errore: {e}")

if __name__ == "__main__":
    run()
