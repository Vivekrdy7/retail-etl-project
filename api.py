from fastapi import FastAPI, HTTPException
from extract import extract_data
from transform import transform_data, aggregate_data
from load import load_raw, load_cleaned, load_aggregated
import crud

app = FastAPI()

@app.get("/run-etl")
def run_etl():
    df = extract_data()
    load_raw(df)

    clean_df, metrics = transform_data(df)
    load_cleaned(clean_df)

    agg_df, prod_df = aggregate_data(clean_df)
    load_aggregated(agg_df)

    return {"message": "ETL pipeline executed successfully", "metrics": metrics}

@app.get("/analytics")
def analytics():
    df = extract_data()
    clean_df, _ = transform_data(df)
    agg_df, _ = aggregate_data(clean_df)

    return agg_df.to_dict(orient="records")

# -------------------------------
# CRUD ENDPOINTS FOR ORDERS
# -------------------------------

@app.get("/orders")
def get_orders():
    return crud.get_all_orders()

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = crud.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.post("/orders")
def create_order(order_data: dict):
    order, error = crud.create_order(order_data)
    if error:
        raise HTTPException(status_code=400, detail=error)
    return {"message": "Order created successfully", "order": order}

@app.put("/orders/{order_id}")
def update_order(order_id: int, order_data: dict):
    order, error = crud.update_order(order_id, order_data)
    if error:
        status_code = 404 if "not found" in error.lower() else 400
        raise HTTPException(status_code=status_code, detail=error)
    return {"message": "Order updated successfully", "order": order}

@app.delete("/orders/{order_id}")
def delete_order(order_id: int):
    success, error = crud.delete_order(order_id)
    if not success:
        status_code = 404 if "not found" in error.lower() else 400
        raise HTTPException(status_code=status_code, detail=error)
    return {"message": f"Order {order_id} deleted successfully"}