#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GOOGLE ALERTS → SCRAPING → NUBE DE PALABRAS
- Usa tu RSS de Google Alerts
- Resuelve redirecciones
- Extrae título y texto limpio
- Limpia y cuenta palabras
- Genera nube de palabras
"""

import feedparser
import pandas as pd
import requests
from bs4 import BeautifulSoup
import urllib.parse
import re
import time
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from datetime import datetime

# ================================
# CONFIGURACIÓN
# ================================
FEED_URL = 'https://www.google.com/alerts/feeds/10284484150043914183/11013234358457727887'
IDIOMA = 'spanish'  # 'english' si tus alertas son en inglés
MAX_CHARS = 25000
SLEEP_BETWEEN_REQUESTS = 0.6
OUTPUT_IMAGE = f"nube_palabras_{datetime.now().strftime('%Y%m%d')}.png"
OUTPUT_CSV = "alertas_completas.csv"

# Headers
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# NLTK
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)


# ================================
# 1. Cargar RSS de Google Alerts
# ================================
print("Descargando alertas de Google...")
feed = feedparser.parse(FEED_URL)

if not feed.entries:
    print("No hay entradas. Verifica tu URL de Google Alerts.")
    exit()

data = []
for entry in feed.entries:
    data.append({
        'title': entry.title,
        'link': entry.link,
        'published': entry.published,
        'summary': entry.summary
    })

df = pd.DataFrame(data)
print(f"{len(df)} artículos encontrados en el feed.\n")


# ================================
# 2. Funciones de scraping (TUYA MEJORADA)
# ================================
def resolve_google_redirect(url):
    try:
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        return params.get("url", [url])[0]
    except:
        return url

def get_title_and_text(url, max_chars=MAX_CHARS):
    try:
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code != 200:
            return None, None, resp.status_code

        soup = BeautifulSoup(resp.text, "lxml")

        # Título
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else None

        # Texto: jerarquía inteligente
        text = ""
        if soup.find("article"):
            text = soup.find("article").get_text(" ", strip=True)
        elif soup.find("main"):
            text = soup.find("main").get_text(" ", strip=True)
        else:
            paragraphs = soup.find_all("p")
            text = " ".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 15)

        text = text[:max_chars] if text else None
        return title, text, resp.status_code

    except Exception as e:
        return None, None, f"error: {str(e)}"


# ================================
# 3. Scrapeo con progreso
# ================================
print("Scraping artículos (puede tardar)...")
results = []

for idx, row in df.iterrows():
    link = row["link"]
    if not link:
        results.append({"index": idx, "title": None, "text": None, "error": "no_link"})
        continue

    resolved = resolve_google_redirect(link)
    title, text, status = get_title_and_text(resolved)

    results.append({
        "index": idx,
        "link": link,
        "resolved_link": resolved,
        "title": title,
        "text": text,
        "status": status
    })

    print(f"  [{idx+1}/{len(df)}] {status} → {resolved[:60]}...")
    time.sleep(SLEEP_BETWEEN_REQUESTS)

df_scraped = pd.DataFrame(results).set_index("index")
df_result = df.join(df_scraped[["title", "text", "resolved_link"]], how="left", rsuffix="_scraped")

# Combinar títulos
df_result["title"] = df_result["title"].fillna(df_result["title_scraped"])
df_result = df_result.drop(columns=["title_scraped"], errors='ignore')

# Filtrar vacíos
df_result = df_result[df_result["text"].notna() & (df_result["text"].str.len() > 200)].copy()
print(f"\nArtículos con texto útil: {len(df_result)}\n")


# ================================
# 4. Limpieza y conteo de palabras
# ================================
def clean_text(text):
    text = text.lower()
    text = re.sub(r'http[s]?://\S+', '', text)
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

df_result["clean_text"] = df_result["text"].apply(clean_text)

stop_words = set(stopwords.words(IDIOMA))
extra_stops = {
    'spanish': {'el', 'la', 'de', 'que', 'y', 'en', 'un', 'una', 'con', 'por', 'para', 'los', 'las', 'del', 'al', 'se', 'lo'},
    'english': {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are'}
}
stop_words.update(extra_stops.get(IDIOMA, set()))

all_words = []
for text in df_result["clean_text"]:
    tokens = word_tokenize(text, language=IDIOMA)
    tokens = [w for w in tokens if w.isalpha() and len(w) > 2 and w not in stop_words]
    all_words.extend(tokens)

word_freq = Counter(all_words)
print("20 palabras más frecuentes:")
for w, f in word_freq.most_common(20):
    print(f"  {w}: {f}")


# ================================
# 5. Nube de palabras
# ================================
print(f"\nGenerando nube de palabras → {OUTPUT_IMAGE}")
wordcloud = WordCloud(
    width=1400, height=900,
    background_color='white',
    max_words=120,
    contour_width=3,
    contour_color='steelblue',
    colormap='inferno',
    prefer_horizontal=0.7
).generate_from_frequencies(word_freq)

plt.figure(figsize=(14, 9))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.title(f'Nube de Palabras - Google Alerts\n{datetime.now().strftime("%d/%m/%Y %H:%M")}', 
          fontsize=18, pad=20)
plt.tight_layout()
plt.savefig(OUTPUT_IMAGE, dpi=180, bbox_inches='tight')
plt.show()

# Guardar CSV
df_result[["title", "link", "resolved_link", "published", "text"]].to_csv(OUTPUT_CSV, index=False, encoding='utf-8')
print(f"Datos guardados → {OUTPUT_CSV}")