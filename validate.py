from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

class SalesRecord(BaseModel):
    order_id: int
    order_date: datetime
    store_id: int
    product_id: int
    category: str
    quantity: int = Field(gt=0, description="Quantity must be greater than zero")
    unit_price: float = Field(gt=0, description="Unit price must be greater than zero")

    @validator('category')
    def category_must_not_be_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError('Category cannot be empty')
        return v.strip()

def validate_row(row):
    """
    Validates a single row (dictionary) against the SalesRecord schema.
    Returns (validated_data, error_message)
    """
    try:
        record = SalesRecord(**row)
        return record.dict(), None
    except Exception as e:
        return None, str(e)
