import yfinance as yf
import pandas as pd
import time
from datetime import datetime, timedelta
import os

# Read symbols from Matching Pairs.xlsx
df = pd.read_excel("Matching Pairs.xlsx", engine="openpyxl")
symbols = df['YH Symbol'].dropna().tolist()

# Get today's date and yesterday's date (GMT+0)
today = datetime.utcnow().date()
yesterday = today - timedelta(days=1)

# If today is Monday, adjust to get Friday's data
if yesterday.weekday() == 6:  # Sunday
    yesterday -= timedelta(days=2)
elif yesterday.weekday() == 5:  # Saturday
    yesterday -= timedelta(days=1)

# Prepare output folder
if not os.path.exists('data'):
    os.makedirs('data')

# Prepare timestamped filename
date_str = today.strftime('%Y%m%d')
output_filename = f"data/daily_data_{date_str}.csv"
error_log_filename = f"data/error_log_{date_str}.txt"

# Initialize combined dataframe
columns = ['Symbol', 'Date', 'Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
daily_data = pd.DataFrame(columns=columns)

# Open error log file
with open(error_log_filename, 'w') as log_file:

    # Loop through each symbol
    for symbol in symbols:
        try:
            print(f"Fetching data for {symbol}...")
            ticker = yf.Ticker(symbol)
            hist = ticker.history(start=yesterday, end=today)
            if not hist.empty:
                row = hist.iloc[-1]
                data = {
                    'Symbol': symbol,
                    'Date': row.name.date(),
                    'Open': row['Open'],
                    'High': row['High'],
                    'Low': row['Low'],
                    'Close': row['Close'],
                    'Adj Close': row['Close'],
                    'Volume': row['Volume']
                }
                daily_data = pd.concat([daily_data, pd.DataFrame([data])])
            else:
                msg = f"No data for {symbol} on {yesterday} (weekend or invalid symbol)"
                print(msg)
                log_file.write(msg + '\n')
            time.sleep(1)
        except Exception as e:
            error_msg = f"Error fetching {symbol}: {e}"
            print(error_msg)
            log_file.write(error_msg + '\n')

# Save combined daily data to CSV
daily_data.to_csv(output_filename, index=False)
print(f"Daily data scraping completed and saved to {output_filename}")
print(f"Error log saved to {error_log_filename}")

