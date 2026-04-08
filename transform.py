import pandas as pd
from logger import log
from validate import validate_row

def transform_data(df):
    metrics = {
        "original_rows": len(df),
        "duplicates_removed": 0,
        "null_prices_removed": 0,
        "negative_quantities_removed": 0,
        "invalid_dates_removed": 0,
        "schema_violations": 0
    }

    log("Starting transformation")

    # Drop duplicates
    initial_count = len(df)
    df = df.drop_duplicates()
    metrics["duplicates_removed"] = initial_count - len(df)
    log(f"Duplicates removed: {metrics['duplicates_removed']}")

    validated_rows = []
    
    # Iterate and validate rows
    for _, row in df.iterrows():
        # Convert row to dictionary for Pydantic
        row_dict = row.to_dict()
        
        # Pydantic validation
        clean_row, error = validate_row(row_dict)
        
        if clean_row:
            validated_rows.append(clean_row)
        else:
            metrics["schema_violations"] += 1
            log(f"Row validation failed: {error}")

    if not validated_rows:
        return pd.DataFrame(), metrics

    # Create cleaned dataframe
    df = pd.DataFrame(validated_rows)
    
    # Feature engineering
    df['total_amount'] = df['quantity'] * df['unit_price']
    df['order_year'], df['order_month'], df['order_day'] = df['order_date'].dt.year, df['order_date'].dt.month, df['order_date'].dt.day


    metrics["cleaned_rows"] = len(df)
    log("Transformation completed")

    return df, metrics



def aggregate_data(df):

    log("Starting aggregation")

    # Aggregation by store, category, and month
    agg = df.groupby(['store_id', 'category', 'order_month']).agg({
        'total_amount': 'sum',
        'quantity': 'sum'
    }).reset_index()

    agg.rename(columns={
        'total_amount': 'total_sales',
        'quantity': 'total_quantity'
    }, inplace=True)

    # NEW: Aggregation by product for top-product analytics
    product_agg = df.groupby(['product_id', 'category']).agg({
        'total_amount': 'sum',
        'quantity': 'sum'
    }).reset_index().sort_values(by='total_amount', ascending=False)

    log("Aggregation completed")

    return agg, product_agg

def calculate_mom_metrics(df):
    """
    Calculates Month-over-Month growth percentage for the entire dataset.
    """
    if df.empty:
        return 0, 0
    
    # Group by Year and Month to handle multi-year data
    monthly_sales = df.groupby(['order_year', 'order_month'])['total_amount'].sum().reset_index()
    monthly_sales = monthly_sales.sort_values(['order_year', 'order_month'])
    
    if len(monthly_sales) < 2:
        # Not enough data for comparison
        current_sales = monthly_sales['total_amount'].iloc[0] if not monthly_sales.empty else 0
        return current_sales, 0
    
    current_sales = monthly_sales['total_amount'].iloc[-1]
    previous_sales = monthly_sales['total_amount'].iloc[-2]
    
    if previous_sales == 0:
        growth = 0
    else:
        growth = ((current_sales - previous_sales) / previous_sales) * 100
        
    return current_sales, growth
