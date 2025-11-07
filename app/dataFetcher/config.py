import os
from dotenv import load_dotenv

load_dotenv()

# Global
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "25"))
DEFAULT_LIMIT = int(os.getenv("DEFAULT_LIMIT", "20"))

# PubMed / ClinicalTrials
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")
PUBMED_ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
CT_V2_STUDIES = "https://clinicaltrials.gov/api/v2/studies"

# IFI CLAIMS
IFI_BASE_URL = os.getenv("IFI_BASE_URL", "https://cdws21.ificlaims.com")
IFI_USER = os.getenv("IFI_USER", "")
IFI_PASSWORD = os.getenv("IFI_PASSWORD", "")
IFI_SEARCH = f"{IFI_BASE_URL}/search/query"

# News
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
NEWSAPI_SEARCH = "https://newsapi.org/v2/everything"

# Outbreak (WHO Disease Outbreak News RSS)
WHO_DON_RSS = "https://www.who.int/feeds/entity/csr/don/en/rss.xml"

# Optional: output directory if you want to persist raw fetches
OUTPUT_DIR = os.getenv("FETCH_OUTPUT_DIR", "/tmp/ingest")
os.makedirs(OUTPUT_DIR, exist_ok=True)


OUTPUT_DIR_NEWS = "/home/ps95250v/ganga/biomedical-story-engine/scrapping/out/news_enriched.jsonl"
OUTPUT_DIR_NEWS_1 = "/home/ps95250v/ganga/biomedical-story-engine/scrapping/out/sergnxn_output.jsonl"