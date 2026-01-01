import pandas as pd
import numpy as np

def reconcile_trades(blotter, confirmation):
    """
    Reconciles two dataframes on 'Trade ID'.
    Returns a merged dataframe with break flags.
    """
    if blotter.empty or confirmation.empty:
        return pd.DataFrame()

    # Outer Merge to find missing trades in either side
    merged = pd.merge(
        blotter, 
        confirmation, 
        on="Trade ID", 
        how="outer", 
        suffixes=("_Blotter", "_Confirm"), 
        indicator=True
    )
    
    # 1. Missing Trades
    # _merge: left_only (Missing in Confirm), right_only (Missing in Blotter), both (Matched ID)
    merged["Break_Type"] = merged["_merge"].map({
        "left_only": "Missing in Confirmation",
        "right_only": "Missing in Discrepancy (Blotter)", # Technically missing in Blotter
        "both": "Matched ID"
    }).astype(str)
    
    # For right_only, we might want to say "New Trade in Confirm" or "Missing in Blotter"
    merged.loc[merged["_merge"] == "right_only", "Break_Type"] = "Missing in Blotter"

    # Fill NaNs for comparison
    cols_to_compare = ["Price", "Quantity", "Counterparty", "Country"]
    for col in cols_to_compare:
        if f"{col}_Blotter" in merged.columns:
            merged[f"{col}_Blotter"] = merged[f"{col}_Blotter"].fillna(0)
        if f"{col}_Confirm" in merged.columns:
            merged[f"{col}_Confirm"] = merged[f"{col}_Confirm"].fillna(0)
        
        if col in ["Counterparty", "Country"]:
             if f"{col}_Blotter" in merged.columns:
                 merged[f"{col}_Blotter"] = merged[f"{col}_Blotter"].replace(0, "")
             if f"{col}_Confirm" in merged.columns:
                 merged[f"{col}_Confirm"] = merged[f"{col}_Confirm"].replace(0, "")

    # 2. Price Breaks (> 0.01% diff)
    # We only check if ID matches
    mask_match = merged["Break_Type"] == "Matched ID"
    
    merged["Price_Diff_Abs"] = abs(merged["Price_Blotter"] - merged["Price_Confirm"])
    merged["Price_Diff_Pct"] = np.where(
        merged["Price_Blotter"] > 0,
        merged["Price_Diff_Abs"] / merged["Price_Blotter"],
        0
    )
    
    # Tolerance 0.0001 (0.01%)
    merged.loc[mask_match & (merged["Price_Diff_Pct"] > 0.0001), "Break_Type"] = "Price Break"

    # 3. Quantity Breaks (Exact mismatch or small tolerance)
    merged["Qty_Diff"] = abs(merged["Quantity_Blotter"] - merged["Quantity_Confirm"])
    merged.loc[mask_match & (merged["Qty_Diff"] > 0.0001), "Break_Type"] = "Quantity Break"

    # 4. Counterparty Mismatch
    # Simple string check
    merged.loc[mask_match & (merged["Counterparty_Blotter"] != merged["Counterparty_Confirm"]), "Break_Type"] = "Counterparty Mismatch"

    # If it was matched ID and no other break found, set to "Fully Matched"
    merged.loc[(merged["Break_Type"] == "Matched ID"), "Break_Type"] = "Full Match"
    
    return merged
