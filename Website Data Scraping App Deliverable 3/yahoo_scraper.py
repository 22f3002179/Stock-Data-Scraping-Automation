import pandas as pd
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
import time
import random
import re


# Load the Excel file
file_path = 'Matching Pairs.xlsx'
df = pd.read_excel(file_path)

# Check required columns
required_columns = ['YH Symbol', 'WI Link']
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

df = df.head(2)  # for testing

# Setup a requests session
session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36'
})

def extract_number(text):
    """Extract numeric value from string using regex."""
    match = re.search(r'(\d+[\.,]?\d*)', text)
    return match.group(1) if match else None

def scrape_forecast(symbol, url):
    retries = 3
    backoff = 5

    for attempt in range(retries):
        try:
            response = session.get(url + '/data', timeout=15)
            if response.status_code == 200:
                break
            elif response.status_code == 429:
                print(f"Rate limited for {symbol}. Waiting {backoff} seconds...")
                time.sleep(backoff)
                backoff *= 2
                continue
            else:
                print(f"Failed to fetch {symbol}, status: {response.status_code}")
                return []
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            time.sleep(backoff)
            backoff *= 2
    else:
        print(f"Failed after retries for {symbol}. Skipping.")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    table = soup.find('table', class_='kv-grid-table')
    if not table:
        print(f"No forecast table found for {symbol}")
        return []

    rows = table.find_all('tr')
    forecasts = []

    for row in rows[1:]:  # Skip header row
        cols = row.find_all('td')

        # Skip month header rows
        if len(cols) == 1 and cols[0].get('colspan') == '4':
            continue

        if len(cols) >= 4:
            date = cols[1].get_text(strip=True)
            price = extract_number(cols[2].get_text(strip=True))
            min_price = extract_number(cols[3].get_text(strip=True))
            max_price = extract_number(cols[4].get_text(strip=True))

            forecasts.append({
                'YH Symbol': symbol,
                'Date': date,
                'Price': price,
                'Min Price': min_price,
                'Max Price': max_price
            })

            if len(forecasts) == 7:
                break

    if len(forecasts) == 0:
        print(f"Warning: Only found 0 forecast rows for {symbol}")
    else:
        print(f"{symbol}: {len(forecasts)} forecasts found.")

    return forecasts

# Main scraping loop
output_data = []

for _, row in tqdm(df.iterrows(), total=len(df)):
    symbol = row['YH Symbol']
    wi_link = row['WI Link']
    if pd.isna(symbol) or pd.isna(wi_link):
        continue

    forecast_data = scrape_forecast(symbol, wi_link)
    output_data.extend(forecast_data)

    time.sleep(random.uniform(3.5, 6.0))

# Save to CSV
output_df = pd.DataFrame(output_data)
output_df.to_csv('wallet_forecasts_clean.csv', index=False)

print("✅ Clean scraping completed. Forecasts saved to 'wallet_forecasts_clean.csv'")
