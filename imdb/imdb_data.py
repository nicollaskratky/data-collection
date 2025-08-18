#%%
import requests
from bs4 import BeautifulSoup
import json
import csv
import pandas as pd
#%%
url = "https://www.imdb.com/chart/top/"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/115.0.0.0 Safari/537.36"
}

response = requests.get(url, headers=headers)

#%%
soup = BeautifulSoup(response.text, "html.parser")

#%% 
def information_extractor(link: str):
    response_item = requests.get(link, headers=headers, timeout=10)
    soup_item = BeautifulSoup(response_item.text, "html.parser")
    script = soup_item.find("script", type="application/ld+json")
    data = json.loads(script.string)

    generos = data.get("genre")
    generos_str = ", ".join(generos)
    diretores = [d["name"] for d in data.get("director", [])]
    diretores_str = ", ".join(diretores)
    return {
        "titulo" : data.get('name'),
        "generos" : generos_str,
        "ano" : data.get('datePublished'),
        "keywords" : data.get('keywords'),
        "duração" : data.get('duration'),
        "diretores" : diretores_str,
        "nota" : data.get("aggregateRating", {}).get("ratingValue") }

print(information_extractor("https://www.imdb.com/title/tt0068646/"))

#%%
items = soup.select("li.ipc-metadata-list-summary-item")

dados_filmes = []

for item in items[:2]:
    url_base = "https://www.imdb.com"
    title_tag = item.select_one("h3.ipc-title__text")
    link_tag = item.select_one("a.ipc-title-link-wrapper")['href']
    title = title_tag.get_text(strip=True) if title_tag else None
    
    full_url = url_base + link_tag
    filme_info = information_extractor(full_url)
    dados_filmes.append(filme_info)
#%%
with open("imdb_data.csv", "w", newline="", encoding="utf-8") as csvfile:
    campos = ["titulo", "generos", "ano", "keywords", "duração", "diretores", "nota"]
    writer = csv.DictWriter(csvfile, fieldnames=campos)
    writer.writeheader()
    writer.writerows(dados_filmes)

#%%
database = pd.read_csv("imdb_data.csv")
database.head()

#%%
script = soup2.find("script", type="application/ld+json")
data = json.loads(script.string)

"""titulo
ano lanc*
nota*
num votos
duração *
genero *
diretores *
link (id do imdb)
pais de produção
idioma
"""
print(json.dumps(data, indent=4))
