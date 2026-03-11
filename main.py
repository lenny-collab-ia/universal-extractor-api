from fastapi import FastAPI, HTTPException, Query
import requests
from bs4 import BeautifulSoup
import json

# Initialisation de l'API
app = FastAPI(
    title="Universal Web & E-commerce Extractor API",
    description="Extrait les métadonnées et les données structurées JSON-LD de n'importe quelle URL.",
    version="1.0.0"
)

# Fonction principale pour scrapper
@app.get("/extract")
def extract_data(url: str = Query(..., description="L'URL complète à analyser (ex: https://...)")):
    # Faux "User-Agent" pour faire croire au site que nous sommes un vrai navigateur Chrome
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9,fr;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
    }

    try:
        # On lance la requête vers le site
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Vérifie s'il y a une erreur 404 ou 403
        
        soup = BeautifulSoup(response.text, 'html.parser')

        # 1. Extraction des balises Meta classiques (SEO)
        title = soup.title.string if soup.title else None
        description_tag = soup.find('meta', attrs={'name': 'description'})
        description = description_tag['content'] if description_tag else None

        # 2. Extraction des balises Open Graph (Réseaux sociaux)
        og_image_tag = soup.find('meta', attrs={'property': 'og:image'})
        og_image = og_image_tag['content'] if og_image_tag else None

        # 3. LE SECRET : Extraction du JSON-LD (Données structurées invisibles souvent utilisées pour les prix et les avis)
        json_ld_data = []
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                # On nettoie et on charge le JSON
                data = json.loads(script.string.strip())
                json_ld_data.append(data)
            except Exception:
                pass # Si le JSON du site est mal codé, on l'ignore pour ne pas faire planter l'API

        # On renvoie le résultat propre à notre client
        return {
            "success": True,
            "url": url,
            "data": {
                "title": title,
                "description": description,
                "main_image": og_image,
                "structured_data_json_ld": json_ld_data
            }
        }

    except requests.exceptions.RequestException as e:
        # En cas d'erreur (site protégé ou lien mort)
        raise HTTPException(status_code=400, detail=f"Erreur lors de la récupération de l'URL : {str(e)}")

# Point de vérification pour s'assurer que l'API est en ligne
@app.get("/")
def root():
    return {"message": "L'API est en ligne et fonctionnelle. Utilisez le point d'accès /extract?url=..."}