
import os
from pathlib import Path

from dotenv import load_dotenv

# Project Paths

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
CHROMA_DIR = DATA_DIR / "chroma_db"

ABSTRACTS_PATH = RAW_DIR / "abstracts.json"
CHUNKS_PATH = PROCESSED_DIR / "chunks.json"

EVALUATION_DIR = ROOT_DIR / "evaluation"


# Environment Variables

load_dotenv(ROOT_DIR / ".env")

PUBMED_EMAIL = os.getenv("PUBMED_EMAIL", "")
PUBMED_API_KEY = os.getenv("PUBMED_API_KEY", "")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "")


# PubMed Configuration

PUBMED_BASE_URL = (
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
)

MAX_PAPERS = 200

PUBMED_QUERY = (
    "(mRNA vaccine[Title/Abstract] OR "
    "mRNA vaccines[Title/Abstract] OR "
    "RNA vaccine[Title/Abstract]) "
    "AND (cancer OR tumor OR neoplasm) "
    "AND (clinical OR immunotherapy OR trial) "
    'AND ("2019/01/01"[Date - Publication] : '
    '"2025/12/31"[Date - Publication]) '
    "AND hasabstract"
)

REQUEST_TIMEOUT = 60


# Chunking Configuration

CHUNK_SIZE = 150
CHUNK_OVERLAP = 20

MIN_ABSTRACT_WORDS = 50
MIN_CHUNK_WORDS = 20

# Embedding Configuration

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_DIM = 384
BATCH_SIZE = 32

DEVICE = os.getenv("EMBEDDING_DEVICE", "cpu")

# Vector Database Configuration

COLLECTION_NAME = "medical_literature"

# Retrieval Configuration

TOP_K = 10
MAX_UNIQUE_PAPERS = 5


# LLM Configuration

TEMPERATURE = 0.1
MAX_TOKENS = 1000


# Directory Initialization

def initialize_directories():

    directories = [
        RAW_DIR,
        PROCESSED_DIR,
        CHROMA_DIR,
        EVALUATION_DIR,
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


# Configuration Verification

if __name__ == "__main__":

    initialize_directories()

    print("MedRAG Configuration")
    print("-" * 50)

    print(f"Project root: {ROOT_DIR}")
    print(f"Data directory: {DATA_DIR}")
    print(f"Raw data directory: {RAW_DIR}")
    print(f"Processed data directory: {PROCESSED_DIR}")
    print(f"Vector database directory: {CHROMA_DIR}")

    print(f"\nMaximum papers: {MAX_PAPERS}")
    print(f"Chunk size: {CHUNK_SIZE}")
    print(f"Chunk overlap: {CHUNK_OVERLAP}")

    print(f"\nEmbedding model: {EMBEDDING_MODEL}")
    print(f"Embedding dimensions: {EMBEDDING_DIM}")
    print(f"Embedding device: {DEVICE}")

    print(f"\nPubMed email configured: {bool(PUBMED_EMAIL)}")
    print(f"PubMed API key configured: {bool(PUBMED_API_KEY)}")
    print(f"Groq API key configured: {bool(GROQ_API_KEY)}")

    print("\nConfiguration initialized successfully.")
