#import youtube_dl
import ffmpeg
import pandas as pd
import numpy as np
import csv
import threading
from tqdm import tqdm
from os.path import exists
import os
import yt_dlp as youtube_dl


# Ce bout de code permet de télécharger l'audio
# d'une vidéo youtube au format mp3.
# J'utilise ici yt_dlp car youtube_dl causait beaucoup
# d'erreurs.

def download_audio(YTID: str, path: str) -> None:
   
    # Si le fichier existe déjà, on ne le retélécharge pas
    if os.path.exists(path):
        print(f"Le fichier existe déjà à {path}. Téléchargement ignoré.")
        return

    # url de la vidéo youtube
    url = f"https://www.youtube.com/watch?v={YTID}"
    base_path = os.path.splitext(path)[0]  # retire .mp3 si présent



    # Configuration de youtube_dl
    ydl_opts = {
    'format': 'bestaudio/best',
    'outtmpl': base_path + '.%(ext)s',  # le % ext sera remplacé par webm/m4a etc.
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'quiet': False,
    'ignoreerrors': False
}

    try:
        with youtube_dl.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            if not os.path.exists(path):
               print(f" Le fichier n'a pas été trouvé après le téléchargement : {path}")
            else:
               print(f"Téléchargement réussi : {path}")
    except Exception as e:
        print(f"Erreur lors du téléchargement : {e}")



 # Ce bout de code permet de couper un audio pour avoir un audio
# de durée end-start.
def cut_audio(in_path: str, out_path: str, start: float, end: float) -> None:
    if not os.path.exists(in_path):
        print(f"Fichier introuvable : {in_path}")
        return

    if end <= start:
        print(f" Intervalle invalide : start={start}, end={end}")
        return

    try:
        (
            ffmpeg
            .input(in_path, ss=start, t=end - start)
            .output(out_path)
            .overwrite_output()
            .run(capture_stdout=True, capture_stderr=True)
        )
        print(f"Segment coupé enregistré dans {out_path}")
    except ffmpeg.Error as e:
        print("Erreur ffmpeg détectée")
    except Exception as e:
        print(f"Erreur inattendue : {e}")
