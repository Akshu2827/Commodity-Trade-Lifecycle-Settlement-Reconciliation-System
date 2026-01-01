# main.py
import src.etl as etl
import src.settlement as settlement
import src.reconciliation as reconciliation
import src.reporting as reporting
from src.db import load_trades_from_db, load_confirmations_from_db
import os

def main():
    print("Starting Commodity Trade Reconciliation System (PostgreSQL Mode)...")

    REPORT_FILE = "Reconciliation_Report.xlsx"
    DASHBOARD_FILE = "Dashboard.html"

    # 1. Load Blotter from PostgreSQL
    print("Step 1: Loading trades from PostgreSQL...")
    df_blotter_raw = load_trades_from_db()
    df_blotter = etl.standardize_dataframe(df_blotter_raw, "blotter")

    if df_blotter.empty:
        print("No trades found in database. Exiting.")
        return

    print(f"Loaded {len(df_blotter)} trades from database.")

    
    # 2. Settlement
    print("Step 2: Calculating settlement & FX...")
    df_blotter = settlement.calculate_settlement(df_blotter)

    # 3. Reconciliation
    print("Step 3: Loading Confirmation Data & Reconciling...")
    df_confirm_raw = load_confirmations_from_db()
    
    if df_confirm_raw.empty:
        print("Warning: Confirmation table is empty. All trades will be 'Missing in Confirmation'.")
        df_confirm = pd.DataFrame()
    else:
        df_confirm = etl.standardize_dataframe(df_confirm_raw, "confirmation")
        print(f"Loaded {len(df_confirm)} confirmation trades.")

    df_merged = reconciliation.reconcile_trades(df_blotter, df_confirm)

    # 4. Reporting
    print("Step 4: Generating reports...")
    reporting.generate_excel_report(df_merged, REPORT_FILE)
    reporting.generate_dashboard(df_merged, DASHBOARD_FILE)

    print("PROCESS COMPLETE.")

if __name__ == "__main__":
    main()
