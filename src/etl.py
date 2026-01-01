import pandas as pd
import numpy as np

def standardize_dataframe(df, source_type="blotter"):
    """
    Standardizes column types of an existing dataframe.
    """
    if df.empty:
        return df

    # Standardize Column Names (strip whitespace, etc.)
    df.columns = [c.strip() for c in df.columns]

    # Required Columns Validation
    # DB columns might be lower case? Let's assume user handled query alias or we normalize.
    # The query in db.py selects "trade_id", "trade_date" etc (snake_case).
    # The system expects "Trade ID", "Trade Date" (Title Case).
    # Let's add a mapper or just rename them here if they match the DB style.
    
    # Map snake_case to Title Case if needed
    db_map = {
        "trade_id": "Trade ID",
        "trade_date": "Trade Date",
        "commodity": "Commodity",
        "quantity": "Quantity",
        "price": "Price",
        "counterparty": "Counterparty",
        "country": "Country",
        "currency": "Currency",
        "unit": "Unit"
    }
    df = df.rename(columns=db_map)

    required_cols = ["Trade ID", "Trade Date", "Commodity", "Quantity", "Price", "Counterparty", "Currency"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        print(f"Warning: Missing columns in {source_type}: {missing}")
        
    # Data Type Enforcement
    if "Trade ID" in df.columns:
        df["Trade ID"] = df["Trade ID"].astype(str).str.strip()
    
    if "Price" in df.columns:
        df["Price"] = pd.to_numeric(df["Price"], errors='coerce').fillna(0.0)
        
    if "Quantity" in df.columns:
        df["Quantity"] = pd.to_numeric(df["Quantity"], errors='coerce').fillna(0.0)

    if "Trade Date" in df.columns:
        df["Trade Date"] = pd.to_datetime(df["Trade Date"], errors='coerce')

    if "Counterparty" in df.columns:
        df["Counterparty"] = df["Counterparty"].astype(str).str.strip().str.upper() 

    return df

def load_and_standardize(file_path, source_type="blotter"):
    """
    Reads an Excel file and standardizes column types.
    """
    try:
        df = pd.read_excel(file_path)
        return standardize_dataframe(df, source_type)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return pd.DataFrame()
