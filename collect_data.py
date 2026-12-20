# to collect data from 25 wikipedia articles about animals

import requests
import json

# titles of 25 articles
TITLES=[
    "African bush elephant", "Giraffe",
    "Lion","Tiger","Cheetah","Leopard","Giant panda","Koala","Red kangaroo","Polar bear","Brown bear","Gray wolf","Red fox",
    "Meerkat", "Hippopotamus", "Plains zebra", "Mountain gorilla",
    "Chimpanzee",  "Orangutan","Bottlenose dolphin","Blue whale","Orca","Emperor penguin","Green sea turtle","Saltwater crocodile"]

# fetching data from wikipedia api
# ask for a data query and a JSON reply
# allows redirects (if a page isnt found, go to next relevant one)

def fetch(title):
    response=requests.get("https://en.wikipedia.org/w/api.php", 
                          params={ "action": "query", "format": "json", "redirects": 1, "prop": "extracts|revisions", "explaintext": 1, "rvprop": "ids|timestamp","titles": title, },headers={"User-Agent": "animal-rag-project (email@gmail.com)" },timeout=30)

    response.raise_for_status()
    page=next(iter(response.json()["query"]["pages"].values()))
    revision=page["revisions"][0]

    return {
        "title": page["title"],
        "text": page["extract"],
        "revision_id": revision["revid"],
        "timestamp": revision["timestamp"],
        "url": f"https://en.wikipedia.org/wiki/{page['title'].replace(' ', '_')}",
    }

# gets  titles and saves it to file with file name + content
docs=[]
for title in TITLES:
    print(f"Fetching: {title}")
    docs.append(fetch(title))
with open("wiki_animals.json","w",encoding="utf-8") as file:
    json.dump(docs, file,indent=2, ensure_ascii=False)
print(f"\nDone! Collected {len(docs)} documents.")