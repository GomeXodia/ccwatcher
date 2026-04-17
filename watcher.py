import requests
import pandas as pd
import time

SYMBOL = "BTCUSDT"
INTERVAL = "1m"
LIMIT = 200

BINANCE_URL = "https://api.binance.com/api/v3/klines"


def get_klines():
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "limit": LIMIT
    }
    response = requests.get(BINANCE_URL, params=params)
    data = response.json()

    df = pd.DataFrame(data, columns=[
        "time","open","high","low","close","volume",
        "close_time","qav","trades","taker_base_vol",
        "taker_quote_vol","ignore"
    ])

    df["close"] = df["close"].astype(float)
    return df


def calculate_indicators(df):
    # EMA
    df["EMA_9"] = df["close"].ewm(span=9).mean()
    df["EMA_21"] = df["close"].ewm(span=21).mean()

    # RSI
    delta = df["close"].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))

    return df


def check_signals(df):
    last = df.iloc[-1]
    prev = df.iloc[-2]

    # EMA crossover signal
    if prev["EMA_9"] < prev["EMA_21"] and last["EMA_9"] > last["EMA_21"]:
        print("📈 Bullish EMA crossover detected")

    if prev["EMA_9"] > prev["EMA_21"] and last["EMA_9"] < last["EMA_21"]:
        print("📉 Bearish EMA crossover detected")

    # RSI signals
    if last["RSI"] > 70:
        print("⚠️ RSI Overbought")

    if last["RSI"] < 30:
        print("⚠️ RSI Oversold")


def get_orderbook_spread():
    url = f"https://api.binance.com/api/v3/depth?symbol={SYMBOL}&limit=5"
    data = requests.get(url).json()

    bid = float(data["bids"][0][0])
    ask = float(data["asks"][0][0])
    spread = ask - bid

    print(f"💰 Spread: {spread:.2f} USDT")


def run():
    while True:
        try:
            print("\n--- Market Check ---")

            df = get_klines()
            df = calculate_indicators(df)
            check_signals(df)
            get_orderbook_spread()

            time.sleep(60)

        except Exception as e:
            print("Error:", e)
            time.sleep(10)


if __name__ == "__main__":
    run()
