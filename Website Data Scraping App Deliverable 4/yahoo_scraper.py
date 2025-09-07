import pandas as pd
import requests
import os
from datetime import datetime
from tqdm import tqdm
import time

# Create a directory for charts
if not os.path.exists('charts'):
    os.makedirs('charts')


file_path = 'Matching Pairs.xlsx'
df = pd.read_excel(file_path)


required_columns = ['YH Symbol']
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# Get today's date
today_date = datetime.today().strftime('%Y%m%d')

#CSV output list
output_data = []


headers = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36'
}


def download_chart(symbol):
    chart_url = f"https://bigcharts.marketwatch.com/quickchart/quickchart.asp?symb={symbol}&insttype=Stock&freq=7&show=&time=3"
    file_name = f"{symbol}_{today_date}.gif"
    file_path = os.path.join('charts', file_name)

    retries = 3
    for attempt in range(retries):
        try:
            response = requests.get(chart_url, headers=headers, timeout=10)
            if response.status_code == 200:
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                return chart_url, file_name
            else:
                print(f"Failed to fetch {symbol}, status: {response.status_code}")
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
        time.sleep(2)
    return chart_url, 'Download Failed'


for index, row in tqdm(df.iterrows(), total=len(df)):
    symbol = row['YH Symbol']
    if pd.isna(symbol):
        continue
    chart_url, saved_file = download_chart(symbol)
    output_data.append({
        'YH Symbol': symbol,
        'Chart URL': chart_url,
        'Saved File': saved_file
    })
    time.sleep(0.5) 


output_df = pd.DataFrame(output_data)
output_df.to_csv('output.csv', index=False)

print("✅ Scraping completed. Charts saved in 'charts/' and log in 'output.csv'")
