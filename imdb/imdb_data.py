#%%
import requests
from bs4 import BeautifulSoup
import json
import csv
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
    try:
        response_item = requests.get(link, headers=headers, timeout=10)
        response_item.raise_for_status()
        soup_item = BeautifulSoup(response_item.text, "html.parser")
        script = soup_item.find("script", type="application/ld+json")
        data = json.loads(script.string)

        generos = data.get("genre")
        generos_str = ", ".join(generos)
        diretores = [d["name"] for d in data.get("director", [])]
        diretores_str = ", ".join(diretores)
        keywords_split = data.get('keywords').split(",")
        keywords_join = ", ".join(keywords_split)
        return {
            "title" : data.get('name'),
            "genres" : generos_str,
        "country" : (", ".join(a.get_text(strip=True) for a in soup_item.select('li[data-testid="title-details-origin"] a'))
                        if soup_item.select('li[data-testid="title-details-origin"] a') else None
            ),
            "link" : data.get("url"),
            "date published" : data.get('datePublished'),
            "keywords" : keywords_join,
            "duration" : data.get('duration')[2:],
            "directors" : diretores_str,
            "rating" : data.get("aggregateRating", {}).get("ratingValue"),
            "rating count" : data.get("aggregateRating", {}).get("ratingCount"),
        }
    except Exception as e:
        print(f"Erro em {link}: {e}")
        return None

#%%
items = soup.select("li.ipc-metadata-list-summary-item")

dados_filmes = []

for item in items[:10]:
    url_base = "https://www.imdb.com"
    title_tag = item.select_one("h3.ipc-title__text")
    link_tag = item.select_one("a.ipc-title-link-wrapper")['href']
    title = title_tag.get_text(strip=True) if title_tag else None
    
    full_url = url_base + link_tag
    filme_info = information_extractor(full_url)
    dados_filmes.append(filme_info)
#%%
with open("imdb_data.csv", "w", newline="", encoding="utf-8") as csvfile:
    campos = ["title", "genres", "country", "link", "date published", "keywords", "duration", "directors", "rating", "rating count"]
    writer = csv.DictWriter(csvfile, fieldnames=campos)
    writer.writeheader()
    writer.writerows(dados_filmes)