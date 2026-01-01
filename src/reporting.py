import pandas as pd
import xlsxwriter

def generate_excel_report(df_merged, output_file):
    """
    Generates a formatted Excel report with:
    1. Summary
    2. EDA (Charts)
    3. Details (Reconciliation)
    """
    writer = pd.ExcelWriter(output_file, engine='xlsxwriter')
    workbook = writer.book

    # --- 1. Summary Sheet ---
    summary_data = df_merged["Break_Type"].value_counts().reset_index()
    summary_data.columns = ["Status", "Count"]
    summary_data.to_excel(writer, sheet_name="Summary", index=False)
    
    # --- 2. EDA Sheet (Data Prep) ---
    # We prepare aggregations to plot
    # A. Breaks by Commodity
    eda_comm = df_merged[df_merged["Break_Type"] != "Full Match"]["Commodity_Blotter"].value_counts().reset_index()
    eda_comm.columns = ["Commodity", "Break Count"]
    eda_comm.to_excel(writer, sheet_name="EDA_Data", index=False, startcol=0, startrow=0)
    
    # B. Breaks by Country (if available) - assuming "Country_Blotter" exists
    if "Country_Blotter" in df_merged.columns:
        eda_country = df_merged["Country_Blotter"].value_counts().reset_index()
        eda_country.columns = ["Country", "Trade Count"]
        eda_country.to_excel(writer, sheet_name="EDA_Data", index=False, startcol=4, startrow=0)
    
    # Create Charts on a dedicated "EDA_Charts" sheet
    eda_sheet = workbook.add_worksheet("EDA_Charts")
    
    # Chart 1: Breaks by Commodity (Column Chart)
    chart_col = workbook.add_chart({'type': 'column'})
    # Configure series using the data in "EDA_Data"
    # Dynamic range based on length
    len_comm = len(eda_comm)
    if len_comm > 0:
        chart_col.add_series({
            'name':       'Breaks by Commodity',
            'categories': ['EDA_Data', 1, 0, len_comm, 0], # Row 1 to N, Col 0 (Commodity)
            'values':     ['EDA_Data', 1, 1, len_comm, 1], # Row 1 to N, Col 1 (Count)
            'fill':       {'color': '#FF9900'},
        })
        chart_col.set_title({'name': 'Operational Breaks by Commodity'})
        chart_col.set_x_axis({'name': 'Commodity'})
        chart_col.set_y_axis({'name': 'Count'})
        eda_sheet.insert_chart('B2', chart_col)
    
    # Chart 2: Volume by Country (Pie Chart)
    if not df_merged.empty and "Country_Blotter" in df_merged.columns:
        chart_pie = workbook.add_chart({'type': 'pie'})
        # We want Total Trades by Country, not just breaks? 
        # Actually user said "EDA Process", usually implies whole dataset.
        # But here we are using df_merged. Let's start with Break/Activity dist.
        # Let's count TOTAL trades by country from Blotter side
        eda_country_total = df_merged["Country_Blotter"].value_counts().reset_index()
        eda_country_total.columns = ["Country", "Total Trades"]
        # Overwrite the EDA Data for country with Total
        eda_country_total.to_excel(writer, sheet_name="EDA_Data", index=False, startcol=4, startrow=0)
        
        len_country = len(eda_country_total)
        if len_country > 0:
            chart_pie.add_series({
                'name': 'Trades by Country',
                'categories': ['EDA_Data', 1, 4, len_country, 4], # Col 4 is Country
                'values':     ['EDA_Data', 1, 5, len_country, 5], # Col 5 is Count
            })
            chart_pie.set_title({'name': 'Trade Distribution by Country'})
            eda_sheet.insert_chart('J2', chart_pie)

    # --- 3. Details Sheet ---
    df_merged.to_excel(writer, sheet_name="Details", index=False)
    worksheet = writer.sheets["Details"]
    
    # Formatting
    red_format = workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'})
    green_format = workbook.add_format({'bg_color': '#C6EFCE', 'font_color': '#006100'})
    
    if not df_merged.empty:
        break_type_col_idx = df_merged.columns.get_loc("Break_Type")
        
        worksheet.conditional_format(1, break_type_col_idx, len(df_merged), break_type_col_idx, {
            'type': 'text',
            'criteria': 'containing',
            'value': 'Break',
            'format': red_format
        })
        
        worksheet.conditional_format(1, break_type_col_idx, len(df_merged), break_type_col_idx, {
            'type': 'text',
            'criteria': 'containing',
            'value': 'Missing',
            'format': red_format
        })

        worksheet.conditional_format(1, break_type_col_idx, len(df_merged), break_type_col_idx, {
            'type': 'text',
            'criteria': 'containing',
            'value': 'Full Match',
            'format': green_format
        })
    
    writer.close()
    print(f"Excel report saved to {output_file}")

def generate_dashboard(df_merged, output_file):
    """Deprecated"""
    print("Dashboard generation is disabled.")
    pass
