\# 🚀 XAUUSD Gold Indicator Bot



An automated trading signal bot that performs Multi-Timeframe (MTF) analysis on Gold (XAUUSD) and sends high-confidence alerts to Telegram.



\## ✨ Key Features

\* \*\*Multi-Timeframe Analysis:\*\* Scans 30m, 15m, 5m, and 1m charts to confirm trend direction.

\* \*\*Smart Risk Management:\*\* Automatically calculates Lot Size based on a 2% risk of total capital.

\* \*\*Pullback Strategy:\*\* Uses EMA (9 \& 20) and RSI to identify entry points after price retracements.

\* \*\*Live News Integration:\*\* Scrapes real-time gold news from Investing.com to add context to signals.

\* \*\*Automated Alerts:\*\* Sends formatted Telegram messages with Buy/Sell levels, SL/TP, and Confidence scores.



\## 🛠️ Tech Stack

\* \*\*Language:\*\* Python

\* \*\*Libraries:\*\* Pandas, YFinance, BeautifulSoup4, python-telegram-bot

\* \*\*Data Source:\*\* Yahoo Finance API



\## ⚙️ Setup

1\. Clone the repo.

2\. Install dependencies: `pip install -r requirements.txt`

3\. Set your environment variables:

&#x20;  - `MY\_BOT\_TOKEN`: Your Telegram Bot API Key

&#x20;  - `MY\_CHAT\_ID`: Your Telegram Chat ID

4\. Run the bot: `python bot.py`

