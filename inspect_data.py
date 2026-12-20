import json

# loads json file, and prints number of documents 
# prints title and number of characters
# for checking if api collection worked
with open("wiki_animals.json", "r", encoding="utf-8") as file:
    docs=json.load(file)

print("Number of documents:", len(docs))

for doc in docs:
    print(f"{doc['title']}: {len(doc['text'])} characters")