import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

# Daftar emiten yang mau ditarik (bisa ditambah kapan saja)
TICKERS = ["NCKL", "ITMG", "BBCA", "BMRI", "ADRO", "INTP", "CPIN"]

wib = timezone(timedelta(hours=7))
results = {
    "updated_at": datetime.now(wib).strftime("%Y-%m-%d %H:%M WIB"),
    "stocks": {}
}

for code in TICKERS:
    symbol = f"{code}.JK"
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period="5d")

    if hist.empty or len(hist) < 1:
        continue

    last_close = float(hist["Close"].iloc[-1])
    prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else last_close
    change_pct = ((last_close - prev_close) / prev_close * 100) if prev_close else 0.0
    volume = int(hist["Volume"].iloc[-1])

    info = ticker.info or {}
    results["stocks"][code] = {
        "price": round(last_close),
        "prev_close": round(prev_close),
        "change_pct": round(change_pct, 2),
        "volume": volume,
        "eps": info.get("trailingEps"),
        "pe": round(info["trailingPE"], 2) if info.get("trailingPE") else None,
        "pbv": round(info["priceToBook"], 2) if info.get("priceToBook") else None,
    }

with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("Sukses update stocks.json!")
