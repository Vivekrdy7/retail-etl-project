from database import run_query, fetch_query
from validate import validate_row
import pandas as pd

def get_all_orders():
    """Fetches all orders from cleaned_sales table."""
    rows = fetch_query("SELECT * FROM cleaned_sales")
    # Convert to list of dicts for API response
    columns = ["order_id", "order_date", "store_id", "product_id", "category", "quantity", "unit_price", "total_amount", "order_year", "order_month", "order_day"]
    return [dict(zip(columns, row)) for row in rows]

def get_order_by_id(order_id: int):
    """Fetches a specific order by ID."""
    rows = fetch_query("SELECT * FROM cleaned_sales WHERE order_id = ?", (order_id,))
    if not rows:
        return None
    columns = ["order_id", "order_date", "store_id", "product_id", "category", "quantity", "unit_price", "total_amount", "order_year", "order_month", "order_day"]
    return dict(zip(columns, rows[0]))

def create_order(order_data: dict):
    """Validates and creates a new order in the cleaned_sales table."""
    # 1. Validate
    clean_row, error = validate_row(order_data)
    if not clean_row:
        return None, error
        
    # 2. Add derived columns
    clean_row['total_amount'] = clean_row['quantity'] * clean_row['unit_price']
    dt = pd.to_datetime(clean_row['order_date'])
    clean_row['order_year'], clean_row['order_month'], clean_row['order_day'] = dt.year, dt.month, dt.day

    
    # 3. Insert
    query = """
        INSERT INTO cleaned_sales (order_id, order_date, store_id, product_id, category, quantity, unit_price, total_amount, order_year, order_month, order_day)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        clean_row['order_id'], str(clean_row['order_date']), clean_row['store_id'], 
        clean_row['product_id'], clean_row['category'], clean_row['quantity'], 
        clean_row['unit_price'], clean_row['total_amount'], clean_row['order_year'], 
        clean_row['order_month'], clean_row['order_day']
    )
    
    try:
        run_query(query, params)
        return clean_row, None
    except Exception as e:
        return None, f"Database error: {str(e)}"

def delete_order(order_id: int):
    """Deletes an order by ID."""
    # Check if exists
    if not get_order_by_id(order_id):
        return False, "Order not found"
        
    try:
        run_query("DELETE FROM cleaned_sales WHERE order_id = ?", (order_id,))
        return True, None
    except Exception as e:
        return False, str(e)

def update_order(order_id: int, update_data: dict):
    """Updates an existing order."""
    existing = get_order_by_id(order_id)
    if not existing:
        return None, "Order not found"
        
    # Merge existing and update_data for validation
    full_data = {**existing, **update_data}
    clean_row, error = validate_row(full_data)
    if not clean_row:
        return None, error
        
    # Derived columns
    clean_row['total_amount'] = clean_row['quantity'] * clean_row['unit_price']
    dt = pd.to_datetime(clean_row['order_date'])
    clean_row['order_year'], clean_row['order_month'], clean_row['order_day'] = dt.year, dt.month, dt.day

    
    query = """
        UPDATE cleaned_sales SET 
        order_date=?, store_id=?, product_id=?, category=?, quantity=?, unit_price=?, 
        total_amount=?, order_year=?, order_month=?, order_day=?
        WHERE order_id=?
    """
    params = (
        str(clean_row['order_date']), clean_row['store_id'], clean_row['product_id'], 
        clean_row['category'], clean_row['quantity'], clean_row['unit_price'], 
        clean_row['total_amount'], clean_row['order_year'], clean_row['order_month'], 
        clean_row['order_day'], order_id
    )
    
    try:
        run_query(query, params)
        return clean_row, None
    except Exception as e:
        return None, str(e)
