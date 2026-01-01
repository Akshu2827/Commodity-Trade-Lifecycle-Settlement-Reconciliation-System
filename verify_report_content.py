import pandas as pd
import os

report_file = "Reconciliation_Report.xlsx"

if not os.path.exists(report_file):
    print(f"Error: {report_file} does not exist.")
    exit(1)

# Verify Details Sheet
try:
    df_details = pd.read_excel(report_file, sheet_name="Details")
    
    # 1. Check for REQUIRED columns
    required_cols = ["USDINR_Rate", "Settlement Amount (INR)", "Notional Value (USD)"]
    missing_cols = [col for col in required_cols if col not in df_details.columns]
    
    if missing_cols:
        print(f"Error: Missing required columns in Details sheet: {missing_cols}")
        print(f"Available columns: {df_details.columns.tolist()}")
        exit(1)
        
    print("MetaData Check: Required columns (INR/USD) are PRESENT.")
    
    # 2. Check for FORBIDDEN columns
    forbidden_cols = ["Gold_1KG_INR", "Silver_30KG_INR", "Brent_100Barrel_INR"]
    found_forbidden = [col for col in forbidden_cols if col in df_details.columns]
    
    if found_forbidden:
        print(f"Error: Forbidden columns found in Details sheet: {found_forbidden}")
        exit(1)

    print("MetaData Check: Forbidden columns (Shortcuts) are ABSENT.")
    
    # 3. Data Integrity Check (Sample)
    # Check if Settlement Amount (INR) is generally populated
    if df_details["Settlement Amount (INR)"].isnull().all():
        print("Error: 'Settlement Amount (INR)' column is entirely empty/NaN.")
        exit(1)
        
    print(f"Data Check: Details Sheet contains {len(df_details)} rows.")

except Exception as e:
    print(f"Error reading Details sheet: {e}")
    exit(1)

print("VERIFICATION SUCCESS: Report schema and constraints validated.")
