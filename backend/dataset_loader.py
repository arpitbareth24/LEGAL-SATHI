import json

def load_legal_data():
    with open("data/legal_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return data