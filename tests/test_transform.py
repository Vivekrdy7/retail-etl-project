import pytest
import pandas as pd
from transform import transform_data, aggregate_data, calculate_mom_metrics

def test_transform_data_valid():
    data = {
        'order_id': [1, 2],
        'order_date': ['2024-01-01', '2024-01-02'],
        'store_id': [101, 102],
        'product_id': [201, 202],
        'category': ['Electronics', 'Clothing'],
        'quantity': [2, 1],
        'unit_price': [500, 1000]
    }
    df = pd.DataFrame(data)
    clean_df, metrics = transform_data(df)
    
    assert len(clean_df) == 2
    assert metrics['original_rows'] == 2
    assert metrics['schema_violations'] == 0

def test_transform_data_invalid_schema():
    data = {
        'order_id': [1, 2],
        'order_date': ['2024-01-01', 'not-a-date'], # Invalid date
        'store_id': [101, 102],
        'product_id': [201, 202],
        'category': ['Electronics', ''], # Empty category
        'quantity': [2, -5], # Negative quantity
        'unit_price': [500, 0] # Zero price
    }
    df = pd.DataFrame(data)
    clean_df, metrics = transform_data(df)
    
    # All rows in 'data' after the first one are invalid based on our SalesRecord schema
    assert len(clean_df) == 1
    assert metrics['schema_violations'] >= 1

def test_aggregate_data():
    data = {
        'store_id': [101, 101, 102],
        'category': ['Electronics', 'Electronics', 'Clothing'],
        'order_month': [1, 1, 1],
        'total_amount': [1000, 500, 2000],
        'quantity': [2, 1, 2],
        'product_id': [1, 2, 3] # Required for product aggregation
    }
    df = pd.DataFrame(data)
    agg_df, prod_df = aggregate_data(df)
    
    # Grouped by store_id 101, category Electronics, month 1
    row_101 = agg_df[agg_df['store_id'] == 101]
    assert row_101['total_sales'].iloc[0] == 1500
    assert len(prod_df) == 3

def test_calculate_mom_metrics():
    data = {
        'order_year': [2024, 2024],
        'order_month': [1, 2],
        'total_amount': [1000, 1200]
    }
    df = pd.DataFrame(data)
    current, growth = calculate_mom_metrics(df)
    
    assert current == 1200
    assert growth == 20.0
