# settlement.py
# Spot FX based settlement (CURRENT USDINR, NOT date-wise)

import pandas as pd
import yfinance as yf

_fx_cache = {}

# ---------------------------------------------------------
# 1. FETCH CURRENT USD → INR (ONCE)
# ---------------------------------------------------------
def get_current_usdinr():
    if "USDINR_SPOT" in _fx_cache:
        return _fx_cache["USDINR_SPOT"]

    fx = yf.download("USDINR=X", period="1d", auto_adjust=False)
    rate = float(fx["Close"].iloc[0])
    _fx_cache["USDINR_SPOT"] = rate
    return rate


# ---------------------------------------------------------
# 2. FETCH CURRENT LOCAL → USD
# ---------------------------------------------------------
def get_fx_to_usd(currency):
    if currency is None or pd.isna(currency):
        return 1.0
    
    direct_pairs = {"EUR", "GBP", "AUD", "NZD", "CAD", "CHF"}
    direct_pairs=currency
    currency = currency.upper().strip()
    if currency == "USD":
        return 1.0

    cache_key = f"{currency}_TO_USD"
    if cache_key in _fx_cache:
        return _fx_cache[cache_key]

    

    try:
        ticker = f"USD{currency}=X"
        invert = False

        fx = yf.download(ticker, period="1d", auto_adjust=False)
        rate = float(fx["Close"].iloc[0])
        final = (1 / rate) if invert else rate

        _fx_cache[cache_key] = final
        return final

    except Exception:
        return "error"
# ---------------------------------------------------------
# 3. MAIN SETTLEMENT FUNCTION
# ---------------------------------------------------------
def calculate_settlement(df):

    if df is None or df.empty:
        return df

    # Remove hard-coded INR shortcut columns
    drop_cols = [c for c in ["Gold_1KG_INR", "Silver_30KG_INR", "Brent_100Barrel_INR"] if c in df.columns]
    if drop_cols:
        df = df.drop(columns=drop_cols)

    # Standardize column names
    rename_map = {}
    for col in df.columns:
        c = col.lower()
        if "quantity" in c and "confirm" not in c:
            rename_map[col] = "Quantity"
        elif "price" in c and "confirm" not in c:
            rename_map[col] = "Price"
        elif "currency" in c and "confirm" not in c:
            rename_map[col] = "Currency"

    if rename_map:
        df = df.rename(columns=rename_map)

    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce").fillna(0)
    df["Currency"] = df["Currency"].astype(str).str.upper()

    # Fetch USDINR ONCE
    usd_inr = get_current_usdinr()

    usd_list = []
    inr_list = []
    local_usd_list = []

    for _, row in df.iterrows():
        qty = row["Quantity"]
        price = row["Price"]
        ccy = row["Currency"]

        local_to_usd = get_fx_to_usd(ccy)

        if ccy == "INR":
            inr = qty * price
            usd = inr / usd_inr
        elif ccy == "USD":
            usd = qty * price
            inr = usd * usd_inr
        else:
            local_value = qty * price
            usd = local_value * local_to_usd
            inr = usd * usd_inr

        usd_list.append(round(usd, 2))
        inr_list.append(round(inr, 2))
        local_usd_list.append(round(local_to_usd, 8))

    df["USDINR_Rate"] = round(usd_inr, 8)
    df["Local_to_USD_Rate"] = local_usd_list
    df["Effective_Local_to_INR"] = round(usd_inr * pd.Series(local_usd_list), 8)
    df["Notional Value (USD)"] = usd_list
    df["Settlement Amount (INR)"] = inr_list

    return df
