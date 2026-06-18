import requests
import pandas as pd

# OpenAQ API endpoint (v2)
BASE_URL = "https://api.openaq.org/v2/measurements"

# We target your location
params = {
    "location_id": 6237507,
    "limit": 100,   # start small for testing
    "page": 1
}

response = requests.get(BASE_URL, params=params)

data = response.json()

# Extract results
results = data["results"]

# Normalize JSON → table
df = pd.json_normalize(results)

# Save locally
output_file = "../raw_data/openaq_location_6237507.csv"
df.to_csv(output_file, index=False)

print("Data extracted successfully!")
print(df.head())
