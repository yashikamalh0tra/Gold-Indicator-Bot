import yfinance as yf
import pandas as pd
import asyncio
from telegram import Bot
import time
import requests
from bs4 import BeautifulSoup

# CONFIG 
import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("8733359664:AAEc3ke7goprf3rLGPHDD91qhiVX8SAdif0")
chat_id = os.getenv("-1003745528681")

CAPITAL = 1000
RISK_PERCENT = 2

bot = Bot(token=TOKEN)

last_signal = None
last_time = 0

# STRICT SAFE FLOAT
def f(x):
    try:
        if isinstance(x, pd.Series):
            x = x.dropna()
            if len(x) == 0:
                return 0.0
            return float(x.iloc[-1])
        return float(x)
    except:
        return 0.0

# DATA
def get_data(tf):
    try:
        df = yf.download("GC=F", period="5d", interval=tf, progress=False)
        if df is None or df.empty or len(df) < 20:
            return None
        return df.dropna()
    except:
        return None

# INDICATORS
def indicators(df):
    df['EMA9'] = df['Close'].ewm(span=9).mean()
    df['EMA20'] = df['Close'].ewm(span=20).mean()

    delta = df['Close'].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    df['ATR'] = (df['High'] - df['Low']).rolling(14).mean()

    return df

# SUPPORT / RESISTANCE (NO FAIL)
def get_levels(df):
    try:
        if len(df) >= 30:
            s = df['Low'].rolling(30).min().iloc[-1]
            r = df['High'].rolling(30).max().iloc[-1]
        elif len(df) >= 10:
            s = df['Low'].rolling(10).min().iloc[-1]
            r = df['High'].rolling(10).max().iloc[-1]
        else:
            s = df['Low'].iloc[-5:].min()
            r = df['High'].iloc[-5:].max()

        return f(s), f(r)

    except:
        price = f(df['Close'].iloc[-1])
        return price - 2, price + 2

# TREND
def trend(tf):
    df = get_data(tf)
    if df is None:
        return "NONE"

    df = indicators(df)
    last = df.iloc[-1]

    e9 = f(last['EMA9'])
    e20 = f(last['EMA20'])

    if e9 > e20:
        return "BUY"
    elif e9 < e20:
        return "SELL"
    return "NONE"

# MULTI TF
def multi_tf():
    tfs = ["30m","15m","5m","1m"]
    buy = sell = 0
    res = {}

    for tf in tfs:
        t = trend(tf)
        res[tf] = t

        if t == "BUY":
            buy += 1
        elif t == "SELL":
            sell += 1

    if buy > sell:
        return "BUY", res, buy, sell
    elif sell > buy:
        return "SELL", res, buy, sell
    return "NONE", res, buy, sell

# PULLBACK
def pullback(df, direction):
    last = df.iloc[-1]

    price = f(last['Close'])
    e9 = f(last['EMA9'])
    e20 = f(last['EMA20'])

    if direction == "BUY":
        return bool(price > e9 and e9 > e20)
    if direction == "SELL":
        return bool(price < e9 and e9 < e20)

    return False

# SL TP
def sl_tp(price, direction, support, resistance, atr):
    atr = atr if atr > 0 else 1.5
    dist = max(atr, 1.5)

    if direction == "BUY":
        sl = min(support, price - dist)
        tp = price + abs(price - sl) * 2
    else:
        sl = max(resistance, price + dist)
        tp = price - abs(price - sl) * 2

    return round(sl,2), round(tp,2)

# LOT
def lot(price, sl):
    risk = CAPITAL * (RISK_PERCENT / 100)
    d = abs(price - sl)

    if d < 0.5:
        d = 0.5

    lot = risk / (d * 100)
    return round(max(lot, 0.01), 2)

# NEWS
def news():
    try:
        url = "https://www.investing.com/commodities/gold-news"
        headers = {"User-Agent": "Mozilla/5.0"}
        soup = BeautifulSoup(requests.get(url, headers=headers).text, "html.parser")
        items = soup.select("a[data-test='article-title-link']")[:3]
        return "\n".join([f"• {i.text.strip()}" for i in items])
    except:
        return "News unavailable"

# SIGNAL
def generate_signal():
    overall, tf_map, buy_c, sell_c = multi_tf()

    if overall == "NONE":
        return None

    df = get_data("5m")
    if df is None:
        return None

    df = indicators(df)

    if not pullback(df, overall):
        return None

    last = df.iloc[-1]

    price = f(last['Close'])
    rsi = f(last['RSI'])
    atr = f(last['ATR'])

    support, resistance = get_levels(df)

    sl, tp = sl_tp(price, overall, support, resistance, atr)
    lot_size = lot(price, sl)

    confidence = 50 + abs(buy_c - sell_c)*10
    if confidence < 70:
        return None

    tf_text = "\n".join([f"{k}: {v}" for k,v in tf_map.items()])

    return f"""
{'🚀 BUY' if overall=='BUY' else '📉 SELL'} XAUUSD SIGNAL

💰 Price: {round(price,2)}
🛑 SL: {sl}
🎯 TP: {tp}

📦 Lot Size: {lot_size}

📊 RSI: {round(rsi,2)}

🧱 Support: {round(support,2)}
🚧 Resistance: {round(resistance,2)}

🧠 Timeframes:
{tf_text}

🔥 Confidence: {confidence}%

📰 News:
{news()}
"""

# LOOP
async def run_bot():
    global last_signal, last_time

    while True:
        try:
            sig = generate_signal()
            now = time.time()

            if sig and sig != last_signal and (now - last_time > 300):
                await bot.send_message(chat_id=CHAT_ID, text=sig)
                print("✅ Sent")
                last_signal = sig
                last_time = now
            else:
                print("⏸️ Waiting")

        except Exception as e:
            print("❌ Error:", e)

        await asyncio.sleep(60)

asyncio.run(run_bot())