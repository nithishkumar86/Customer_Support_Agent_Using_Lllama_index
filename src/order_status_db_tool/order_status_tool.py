# src/backend/order_store.py

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import date
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


def lookup_order(order_id: str) -> str:
    """
    Look up order status and details from PostgreSQL.
    Use this tool when customer asks about order status,
    delivery date, or order details.
    """
    conn   = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        "SELECT * FROM orders WHERE order_id = %s",
        (order_id,)
    )
    order = cursor.fetchone()
    cursor.close()
    conn.close()

    if not order:
        return f"Order #{order_id} not found in our system."

    delay_info = ""
    if order["status"] == "delayed":
        today      = date.today()
        delay_days = (today - order["expected_date"]).days
        delay_info = f"Delayed by {delay_days} days."

    return f"""
Order ID      : #{order['order_id']}
Customer      : {order['customer_name']}
Product       : {order['product']}
Category      : {order['category']}
Amount        : Rs.{order['amount']}
Status        : {order['status'].upper()}
Order Date    : {order['order_date']}
Expected Date : {order['expected_date']}
{delay_info}
    """.strip()


def check_orders_exist():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    count  = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return count > 0