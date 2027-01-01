import json
import re
import time
import xml.etree.ElementTree as ET

import requests

from medrag.config import (
    PUBMED_BASE_URL,
    PUBMED_QUERY,
    PUBMED_EMAIL,
    PUBMED_API_KEY,
    MAX_PAPERS,
    REQUEST_TIMEOUT,
    ABSTRACTS_PATH,
    initialize_directories,
)

# Search PubMed

def search_pubmed(query, max_results=MAX_PAPERS):
    
    url = f"{PUBMED_BASE_URL}/esearch.fcgi"

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
        "sort": "relevance",
        "tool": "medrag",
        "email": PUBMED_EMAIL,
    }

    if PUBMED_API_KEY:
        params["api_key"] = PUBMED_API_KEY

    response = requests.get(
        url,
        params=params,
        timeout=REQUEST_TIMEOUT, 
    )

    response.raise_for_status()

    data = response.json()

    search_result = data["esearchresult"]

    total_results = int(search_result["count"])
    pmids = search_result["idlist"]

    print(f"Total matching papers: {total_results}")
    print(f"Selected papers: {len(pmids)}")

    return pmids    

# Fetch Article Results

def fetch_articles(pmids):

    if not pmids:
        raise ValueError("No PubMed IDs were provided.")

    url = f"{PUBMED_BASE_URL}/efetch.fcgi"

    payload = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "tool": "medrag",
        "email": PUBMED_EMAIL,
    }

    if PUBMED_API_KEY:
        payload["api_key"] = PUBMED_API_KEY

    response = requests.post(
        url,
        data=payload,
        timeout=REQUEST_TIMEOUT, 
    )

    response.raise_for_status()

    return response.content

# Extract Text form XML

def extract_text(element):

    if element is None:
        return ""

    text = "".join(element.itertext())

    return " ".join(text.split())

# Parse Article Records

def parse_articles(xml_data):

    root = ET.fromstring(xml_data)

    articles = []
    skipped = 0

    for record in root.findall("PubmedArticle"):

        citation = record.find("MedlineCitation")

        if citation is None:
            skipped += 1
            continue

        article = citation.find("Article")

        if article is None:
            skipped += 1
            continue

        # Extract PMID
        pmid = extract_text(citation.find("PMID"))

        # Extract title
        title = extract_text(article.find("ArticleTitle"))

        # Extract abstract
        abstract_sections = []

        for section in article.findall("Abstract/AbstractText"):
            
            text = extract_text(section)
            label = section.get("Label")

            if not text:
                continue

            if label:
                text = f"{label}: {text}"

            abstract_sections.append(text)

        abstract = " ".join(abstract_sections)

        # Skip incomplete rescords
        if not pmid or not title or not abstract:
            skipped += 1
            continue

        # Extract journal
        journal = extract_text(article.find("Journal/Title")) or "Unkown"

        # Extract publication year
        year = extract_text(article.find("Journal/JournalIssue/PubDate/Year"))

        # Alternate date formats
        if not year:

            medline_date = extract_text(article.find("Journal/JournalIssue/PubDate/MedlineDate"))

            match = re.search(r"\b(\d{4})\b", medline_date)

            year = match.group() if match else "Unknown"

        # Construct structured article record
        article_data = {
            "pmid": pmid,
            "title": title,
            "abstract": abstract,
            "year": year,
            "journal": journal,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        }

        articles.append(article_data)

    print(f"Successfully parsed papers: {len(articles)}")
    print(f"Skipped incomplete records: {skipped}")

    return articles

# Save Articles

def save_articles(articles):

    initialize_directories()

    with open(
        ABSTRACTS_PATH, "w", encoding="utf-8"
    ) as file:

        json.dump(
            articles,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print(f"Saved {len(articles)} papers.")
    print(f"Output: {ABSTRACTS_PATH}")

# Ingestion Pipeline

def main():

    print("MedRAG Data Ingestion")
    print("=" * 50)

    print("\n[1/4] Searching PubMed...")

    pmids = search_pubmed(PUBMED_QUERY)

    if not pmids:
        raise RuntimeError("No papers matched the PubMed query.")

    time.sleep(0.4)

    print("\n[2/4] Fetching article records...")

    xml_data = fetch_articles(pmids)

    print("\n[3/4] Parsing XML response...")

    articles = parse_articles(xml_data)

    if not articles:
        raise RuntimeError(
            "No valid articles were extracted."
        )

    print("\n[4/4] Saving articles...")

    save_articles(articles)

    print("\n" + "=" * 50)
    print("Data ingestion completed successfully.")


if __name__ == "__main__":
    main()