import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

TICKERS = ["NCKL", "ITMG", "BBCA", "BMRI", "ADRO", "INTP", "CPIN"]

# Ambil kurs USD/IDR terbaru untuk konversi emiten yang lapkeu-nya USD
try:
    fx_hist = yf.Ticker("USDIDR=X").history(period="5d")
    USD_IDR = float(fx_hist["Close"].iloc[-1]) if not fx_hist.empty else 16000.0
except Exception:
    USD_IDR = 16000.0

wib = timezone(timedelta(hours=7))
results = {
    "updated_at": datetime.now(wib).strftime("%Y-%m-%d %H:%M WIB"),
    "usd_idr": round(USD_IDR),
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
    fin_currency = (info.get("financialCurrency") or "IDR").upper()
    fx = USD_IDR if fin_currency == "USD" else 1.0

    # Konversi EPS dan Book Value ke IDR jika laporan keuangan dalam USD
    raw_eps = info.get("trailingEps")
    raw_bvps = info.get("bookValue")
    raw_pe = info.get("trailingPE")
    raw_pbv = info.get("priceToBook")

    eps_idr = raw_eps * fx if raw_eps else None
    bvps_idr = raw_bvps * fx if raw_bvps else None

    # Hitung ulang PBV & PER dari angka yang sudah satu mata uang (IDR)
    pbv = (last_close / bvps_idr) if (bvps_idr and bvps_idr > 0) else raw_pbv
    if pbv and pbv > 500:  # pengaman ekstra jika raw_pbv belum terkonversi
        pbv = pbv / USD_IDR

    pe = (last_close / eps_idr) if (eps_idr and eps_idr > 0) else raw_pe
    if pe and pe > 1000:
        pe = pe / USD_IDR

    results["stocks"][code] = {
        "price": round(last_close),
        "prev_close": round(prev_close),
        "change_pct": round(change_pct, 2),
        "volume": volume,
        "eps": round(eps_idr, 2) if eps_idr else None,
        "pe": round(pe, 2) if pe else None,
        "pbv": round(pbv, 2) if pbv else None,
        "financial_currency": fin_currency,
    }

with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"Sukses update stocks.json! (USD/IDR: {round(USD_IDR)})")
