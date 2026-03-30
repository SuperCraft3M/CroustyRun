import json
from pathlib import Path

def create(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding="utf-8") as f:
        json.dump({}, f)

def load(path):
    try:
        with open(path, 'r', encoding="utf-8") as f:
            scores_json = json.load(f)
        return scores_json
    except (FileNotFoundError, json.JSONDecodeError):
        create(path)
        return load(path)

def save(path, data):
    try:
        with open(path, 'w', encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Erreur lors de la sauvegarde : {e}")







