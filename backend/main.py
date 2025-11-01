from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from urllib.parse import urlparse
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ArticleRequest(BaseModel):
    url: str



# 1) HTTP fetch

def fetch_html(url: str) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    resp = requests.get(url, headers=headers, timeout=12)
    if resp.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Failed to fetch article. Status {resp.status_code}")
    return resp.text



# 2) Try to extract long-form article text

COMMON_CONTENT_SELECTORS = [
    "article",
    "div[itemprop='articleBody']",
    "div.article-body",
    "div.article__content",
    "div.story-body",
    "div[data-component='text-block']",
    "section.article",
]


def extract_article_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    # remove obvious junk
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    chunks = []
    for sel in COMMON_CONTENT_SELECTORS:
        for el in soup.select(sel):
            txt = el.get_text(" ", strip=True)
            if txt:
                chunks.append(txt)

    if not chunks:
        # fallback to all paragraphs
        chunks = [p.get_text(" ", strip=True) for p in soup.find_all("p")]

    text = " ".join(chunks)
    text = re.sub(r"\s+", " ", text)
    return text.strip()



# 3) If it's not a single article, collect headlines
def extract_headlines(html: str) -> list[str]:
    """
    For pages like cnn.com or theguardian.com/international,
    there is no long article, but there are MANY headlines.
    We gather them all and run TF-IDF over them.
    """
    soup = BeautifulSoup(html, "html.parser")
    headlines = set()

    # generic headings
    for tag in soup.find_all(["h1", "h2", "h3"]):
        txt = tag.get_text(" ", strip=True)
        if txt and len(txt) > 3:
            headlines.add(txt)

    # links that look like headlines
    for a in soup.find_all("a"):
        cls = " ".join(a.get("class", []))
        if "headline" in cls or "title" in cls or "story" in cls:
            txt = a.get_text(" ", strip=True)
            if txt and len(txt) > 3:
                headlines.add(txt)

    # CNN specific
    for span in soup.select("span.cd__headline-text"):
        txt = span.get_text(" ", strip=True)
        if txt and len(txt) > 3:
            headlines.add(txt)

    # Guardian specific
    for span in soup.select("span.js-headline-text"):
        txt = span.get_text(" ", strip=True)
        if txt and len(txt) > 3:
            headlines.add(txt)

    return list(headlines)



# 4) Utility: split article into pseudo docs

def split_into_chunks(text: str, min_len: int = 60):
    parts = [p.strip() for p in text.split("\n") if p.strip()]
    parts = [p for p in parts if len(p) >= min_len]

    if len(parts) < 3:
        parts = re.split(r"(?<=[\.!?])\s+", text)
        parts = [p.strip() for p in parts if len(p.strip()) >= min_len]

    return parts or [text]



# 5) TF-IDF for a list of documents (headlines OR chunks)

def keywords_from_docs(docs: list[str], top_k: int = 45):
    """
    docs: list of short texts (either headlines or article chunks)
    """
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=1000,
        ngram_range=(1, 2),
        min_df=1,         # for headlines we can't force 2
        max_df=0.9,
    )
    try:
        tfidf = vectorizer.fit_transform(docs)
    except ValueError:
        return []

    feature_names = vectorizer.get_feature_names_out()
    scores = tfidf.toarray().sum(axis=0)
    pairs = list(zip(feature_names, scores))
    pairs.sort(key=lambda x: x[1], reverse=True)

    top = pairs[:top_k]
    if not top:
        return []

    max_score = top[0][1] or 1.0
    words = []
    for word, score in top:
        # skip tiny unigrams
        if len(word.split()) == 1 and len(word) < 3:
            continue
        words.append(
            {
                "word": word.replace("’", "'"),
                "weight": round(score / max_score, 3),
            }
        )
    return words



# 6) tiny fallback: from URL only

def fallback_from_url(url: str):
    slug = url.rstrip("/").split("/")[-1]
    parts = re.split(r"[-_\.]", slug)
    parts = [p for p in parts if p and p not in ("www", "com", "html")]
    if not parts:
        parts = ["news", "article", "world"]
    w = 1.0
    out = []
    for p in parts[:10]:
        out.append({"word": p, "weight": round(w, 3)})
        w -= 0.05
    return out



# routes

@app.get("/")
def root():
    return {"message": "Article Topic Analyzer API is running. POST /analyze with {url: ...}"}


@app.post("/analyze")
def analyze(req: ArticleRequest):
    url = req.url.strip()
    try:
        html = fetch_html(url)

        # 1) try as real article
        article_text = extract_article_text(html)

        if article_text and len(article_text) >= 140:
            # good article → chunk → tf-idf
            docs = split_into_chunks(article_text)
            words = keywords_from_docs(docs, top_k=45)
            if words:
                return {"words": words, "source": "article"}

        # 2) not an article → try headlines TF-IDF (for cnn, guardian, homepages)
        headlines = extract_headlines(html)
        if headlines and len(headlines) >= 3:
            words = keywords_from_docs(headlines, top_k=45)
            if words:
                return {"words": words, "source": "headlines"}

        # 3) last resort
        return {"words": fallback_from_url(url), "source": "fallback"}

    except HTTPException:
        raise
    except Exception as e:
        return {
            "words": [
                {"word": "news", "weight": 1.0},
                {"word": "article", "weight": 0.9},
            ],
            "source": f"error:{e}",
        }
