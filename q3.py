import re
import os
import pandas as pd
from tqdm import tqdm
from q2 import download_audio, cut_audio
from typing import List
from q1 import contains_label

# Cette fonction permet de récupérer uniquement les lignes qui ont l'étiquette demandée. 

def filter_df(csv_path: str, label: str) -> List[str]:

    df = pd.read_csv(csv_path)
    # quand on utilise apply, la fonction en param doit avoir qu'un paramètre
   # le autograder m'a conseillé d'utiliser extract à la place de contain.
    pattern = rf'(?:^|\|){label}(?:\||$)'
    mask = df["label_names"].str.contains(pattern)

    
    return df[mask]

# Chaque ligne correspond à une vidéo youtube et on veut télécharger les audios de ces lignes.

# Ce bout de code permet donc de télécharger l'audio d'une vidéo au format mp3 dans 
# audio/<label>_raw/<ID>.mp3 et couper le segment approprié et l'enregistrer dans 
# audio/<label>_cut/<ID>.mp3.

def data_pipeline(csv_path: str, label: str) -> None:

    #  Filtrer le CSV selon le label
    df = filter_df(csv_path, label)

    # Nettoyer les noms de colonnes (pour éviter les espaces)
    df.columns = df.columns.str.strip()

    #  Créer les dossiers nécessaires s'ils n'existent pas
    raw_dir = os.path.join("audio", f"{label}_raw")
    cut_dir = os.path.join("audio", f"{label}_cut")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(cut_dir, exist_ok=True)

    for _, row in tqdm(df.iterrows(), total=len(df), desc=f"Processing label: {label}"):

        video_id = str(row["# YTID"])
        start_time = float(row["start_seconds"])
        end_time = float(row["end_seconds"])

        raw_path = os.path.join(raw_dir, f"{video_id}.mp3")
        cut_path = os.path.join(cut_dir, f"{video_id}.mp3")

        #  Télécharge l'audio si pas déjà présent
        if not os.path.exists(raw_path):
            try:
                download_audio(video_id, raw_path)
            except Exception as e:
                print(f" Échec du téléchargement pour {video_id}: {e}")
                continue  # passer à la vidéo suivante

        # 5. Couper le segment audio et sauvegarder dans le dossier cut
        try:
            cut_audio(raw_path, cut_path, start_time, end_time)
        except Exception as e:
            print(f" Erreur lors de la coupe pour {video_id}: {e}")
            continue   
   



# Cette méthode permet de renommer les fichiers audios coupés de "<ID>.mp3" vers "<ID>_<start>_<end>_<length>.mp3".

def rename_files(path_cut: str, csv_path: str) -> None:
    
    # Charger le CSV
    df = pd.read_csv(csv_path)
    print("les colonnes sont ", df.columns)

    # Dictionnaire ID -> (start_int, end_int, length_int)
    id_to_times = {}
    for _, row in df.iterrows():
        video_id = str(row["# YTID"])
        start = int(row[" start_seconds"])
        end = int(row[" end_seconds"])
        length = end - start
        # Si plusieurs segments ont le même ID, on garde le premier rencontré
        if video_id not in id_to_times:
            id_to_times[video_id] = (start, end, length)

    # Parcourir les fichiers dans path_cut
    for filename in os.listdir(path_cut):
        if not filename.endswith(".mp3"):
            continue

        # Extraire l'ID avec regex, même si l'ID contient des points( on récupère tout ce qui est avant le dernier ".mp3".
        match = re.match(r"^(?P<id>.+)\.mp3$", filename)
        if not match:
            continue

        file_id = match.group("id")

        if file_id not in id_to_times:
            print(f"ID {file_id} pas trouvé dans le CSV, ignoré.")
            continue

        start, end, length = id_to_times[file_id]
        new_filename = f"{file_id}_{start}_{end}_{length}.mp3"
        old_path = os.path.join(path_cut, filename)
        new_path = os.path.join(path_cut, new_filename)

        os.rename(old_path, new_path)
        print(f" {filename} → {new_filename}")



if __name__ == "__main__":
    print(filter_df("audio_segments_clean.csv", "Laughter"))
    data_pipeline("audio_segments_clean.csv", "Laughter")
    rename_files("Laughter_cut", "audio_segments_clean.csv")
