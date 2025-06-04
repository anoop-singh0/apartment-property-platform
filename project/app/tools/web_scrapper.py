import requests
from bs4 import BeautifulSoup
import json

# Define headers to mimic a real browser
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}

url = "https://www.apartments.com/san-diego-ca-92122/"
print(f"[INFO] Requesting: {url}")

try:
    response = requests.get(url, headers=headers)
    print(f"[DEBUG] Response status code: {response.status_code}")
except Exception as e:
    print(f"[ERROR] Failed to make request: {e}")
    exit()

if response.status_code != 200:
    print(f"[ERROR] Unexpected status code: {response.status_code}")
    exit()

print("[INFO] Parsing HTML with BeautifulSoup...")
soup = BeautifulSoup(response.text, "html.parser")

print("[INFO] Extracting listings from page...")
property_elements = soup.select(".property-info .property-link")

print(f"[DEBUG] Found {len(property_elements)} property elements")

listings = []

for idx, a in enumerate(property_elements):
    name = a.get_text(strip=True)
    href = a.get("href")

    if not name or not href:
        print(f"[WARNING] Skipping invalid listing at index {idx}")
        continue

    listings.append({"name": name, "url": href})
    print(f"[FOUND] {name} → {href}")

# Save results to JSON
output_path = "listing_urls.json"
with open(output_path, "w") as f:
    json.dump(listings, f, indent=2)
print(f"\n[SUCCESS] Saved {len(listings)} listings to {output_path}")
