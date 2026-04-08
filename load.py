from database import get_connection

def load_raw(df):
    conn = get_connection()
    df.to_sql("raw_sales", conn, if_exists="replace", index=False)
    conn.close()

def load_cleaned(df):
    conn = get_connection()
    df.to_sql("cleaned_sales", conn, if_exists="replace", index=False)
    conn.close()

def load_aggregated(df):
    conn = get_connection()
    df.to_sql("aggregated_sales", conn, if_exists="replace", index=False)
    conn.close()