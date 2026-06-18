import os
from dotenv import load_dotenv

load_dotenv()

# API KEY (required by your project spec)
OPENAQ_API_KEY = os.getenv("OPENAQ_API_KEY")

# OpenAQ v3 base URL (correct)
BASE_URL = "https://api.openaq.org/v3"

# TARGET LOCATION (your required dataset)
LOCATION_ID = 6237507  # from OpenAQ explore link

HEADERS = {
    "X-API-Key": OPENAQ_API_KEY
}

DEFAULT_LIMIT = 1000
