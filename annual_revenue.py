import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import csv
import random
import re

# === SETTINGS ===
INPUT_FILE = 'company_names.csv'         # ← UPDATED CSV FILE
OUTPUT_FILE = 'nonprofits_output.csv'
LOG_FILE = 'nonprofits_errors.log'
MAX_RETRIES = 3
BASE_SLEEP = 10
SLEEP_VARIANCE = 10

# === USER AGENTS ===
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 12_0_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 6.1; WOW64; rv:97.0) Gecko/20100101 Firefox/97.0'
]

# === SEARCH URL ===
SEARCH_URL = "https://projects.propublica.org/nonprofits/search"

# === HELPER FUNCTIONS ===
def clean_text(text):
    return re.sub(r'[\n\r:()\u2013]+', '', text).strip()

def get_random_headers():
    return {'User-Agent': random.choice(USER_AGENTS)}

def sleep_random_delay():
    delay = BASE_SLEEP + random.uniform(0, SLEEP_VARIANCE)
    print(f"Sleeping for {delay:.1f} seconds...")
    time.sleep(delay)

def log_error(company, error_message):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{company}: {error_message}\n")

def get_revenue_from_search(name):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(SEARCH_URL, params={'q': name}, headers=get_random_headers(), timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            first_result = soup.select_one('div.result-row-org')
            if not first_result:
                return "N/A", "N/A"

            metrics = first_result.select_one('div.metrics-wrapper')
            if not metrics:
                return "N/A", "N/A"

            year_text = metrics.select_one('div.text-sub.nowrap')
            revenue_text = metrics.select_one('div.font-weight-500')

            if year_text and revenue_text:
                fiscal_year = clean_text(year_text.text.replace("Revenue", ""))
                revenue = clean_text(revenue_text.text)
                return fiscal_year, revenue

            return "N/A", "N/A"

        except Exception as e:
            print(f"Error (Attempt {attempt}/{MAX_RETRIES}) for {name}: {e}")
            if attempt == MAX_RETRIES:
                log_error(name, str(e))
                return "N/A", "N/A"
            sleep_random_delay()

# === MAIN WORKFLOW ===

# Read CSV input (updated)
df = pd.read_csv(INPUT_FILE)
company_names = df['Names'].dropna().tolist()

# Write CSV header
with open(OUTPUT_FILE, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Company Name', 'Fiscal Year', 'Annual Revenue'])

# Process each company
for name in company_names:
    print(f"\nSearching for: {name}")
    fiscal_year, revenue = get_revenue_from_search(name)
    print(f"→ Result: FY={fiscal_year} | Revenue={revenue}")

    with open(OUTPUT_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([name, fiscal_year, revenue])

    sleep_random_delay()

print("\n✅ DONE — All results saved in:", OUTPUT_FILE)
