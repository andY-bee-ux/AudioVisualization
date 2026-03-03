import json
import pandas as pd


# Cette fonction permet de retourner le nombre d'étiquettes distinctes dans une chaîne de caractères.
def count_labels(labels: str) -> int:

# .strip() retire les espaces au début et à la fin ( pour traiter les cas " ", "     " par exemple)
    if not labels.strip():
        return 0 # on retourne 0 si la chaîne est vide ou constituée juste d'espaces (une chaine de caractères vide est false en python)
    else:
# la méthode set appliquée à un tableau retourne un tableau contenant les éléments distints.
        return len(set(labels.split(',')))

# Cette fonction renvoie le nom de l'étiquette correspondante à partir d'un ID.
def convert_id(ID: str) -> str:
    try:
      with open('data/ontology.json', 'r') as file:
          # crée une liste d'objets ( dictionnaires)
        data = json.load(file)
          # item c'est donc un dictionnaire
        dict = { item["id"]: item["name"] for item in data}
      
    # t'aurais pu utiliser les [] aussi.      
      return dict.get(ID)
    
    except FileNotFoundError:
      print("Error: The file 'data/ontology.json' was not found.")


# Cette fonction convertit un string de IDs d'étiquettes en un string de noms d'étiquettes.
def convert_ids(labels: str) -> str:
    ids = labels.split(",")
    noms = [ convert_id(i) for i in ids]
    return '|'.join(noms)
    
# Cette fonction filtre une Series de sorte à avoir uniquement les lignes qui contiennent l'étiquette donnée.

def contains_label(labels: pd.Series, label: str) -> pd.Series:
    

    # str permet d'appliquer les fonctions de strings à chaque élément d'une Series.
    # regex = False pour éviter que les caractères spéciaux ne causent un pb.
   # le pattern ici permet de résoudre le pb de sous-chaînes car on s'assure que c'est bien délimité par des | |
    # r : afin que Python n'interprète pas les \ mais les considère réellement comme des backslashes
    # f : f-string
    #  | est spécial en regex donc on met \ devant
    pattern = rf'(?:^|\|){label}(?:\||$)'
    return labels[labels.str.contains(pattern)]
           

# Cette fonction permet de déterminer la proportion de lignes qui ont à la fois label_1 et label_2.

def get_correlation(labels: pd.Series, label_1: str, label_2: str) -> float:
 

    label1 = contains_label(labels,label_1)
    count1 = label1.shape[0]
    if count1 == 0:
        return 0.0
    label2 = contains_label(label1,label_2)
    count2 = label2.shape[0]
    return count2/count1


if __name__ == "__main__":
    print(count_labels("/m/04rlf,/m/06_fw,/m/09x0r"))
    print(convert_id("/m/04rlf"))
    print(convert_ids("/m/04rlf,/m/06_fw,/m/09x0r"))

    series = pd.Series([
        "Music|Skateboard|Speech",
        "Voice|Speech",
        "Music|Piano"
    ])
    print(contains_label(series, "Music"))
    print(get_correlation(series, "Music", "Piano"))
