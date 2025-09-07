import yfinance as yf
import pandas as pd
import time

df = pd.read_excel("Matching Pairs.xlsx", engine="openpyxl")
symbols = df['YH Symbol'].dropna().tolist()

# fetch 90-day historical data
for symbol in symbols:
    try:
        print(f"Fetching data for {symbol}...")
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="90d")

        # Save each to CSV
        hist.to_csv(f"data/{symbol}.csv")
        print(f"Saved {symbol}.csv")
        time.sleep(1)
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")

#Combined csv:
import os
combined_df = pd.DataFrame()
for file in os.listdir("data"):
    if file.endswith(".csv"):
        df = pd.read_csv(f"data/{file}")
        df['Symbol'] = file.replace('.csv', '')
        combined_df = pd.concat([combined_df, df])
combined_df.to_csv("combined_data.csv", index=False)
print("Combined CSV created.")


print("Scraping completed.")

