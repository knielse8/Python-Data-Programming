import sqlite3
from business import CakeOrder
from datetime import datetime

DB_FILE = "Final.sqlite"  # SQLite database file path

def init_db():
    """Create the cakeOrder table if it doesn't exist."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Create table with columns matching CakeOrder attributes
    c.execute("""
    CREATE TABLE IF NOT EXISTS cakeOrder (
        orderID INTEGER PRIMARY KEY AUTOINCREMENT,
        phoneNumber TEXT,
        firstName TEXT,
        lastName TEXT,
        cakeSize TEXT,
        frosting TEXT,
        dueDate TEXT,
        pickUpTime TEXT,
        designDetails TEXT,
        cakeMessage TEXT,
        price REAL
    )
    """)
    conn.commit()
    conn.close()

def insert_order(order: CakeOrder):
    """Insert a new CakeOrder into the database and return its orderID."""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO cakeOrder(
        phoneNumber, firstName, lastName, cakeSize, frosting, dueDate, pickUpTime, designDetails, cakeMessage, price
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, order.to_tuple())
    conn.commit()
    order.orderID = cur.lastrowid
    conn.close()
    return order.orderID

def get_all_orders():
    """Retrieve all orders from the database as CakeOrder instances."""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    SELECT orderID, phoneNumber, firstName, lastName, cakeSize, frosting, dueDate, pickUpTime, designDetails, cakeMessage, price
    FROM cakeOrder
    ORDER BY orderID
    """)
    rows = cur.fetchall()
    conn.close()
    return [CakeOrder.from_row(row) for row in rows]

def find_orders_by_customer(q):
    """
    Search for orders by partial Order ID or Phone Number.
    Returns a list of CakeOrder instances.
    """
    q = q.strip().lower()
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # If query is numeric, search order_id and phone_number
    if q.isdigit():
        cur.execute("""
            SELECT * FROM cakeOrder
            WHERE orderID LIKE ? OR phoneNumber LIKE ?
        """, (f"%{q}%", f"%{q}%"))
    else:
        # Non-numeric queries: search phone number only
        cur.execute("""
            SELECT * FROM cakeOrder
            WHERE LOWER(phoneNumber) LIKE ?
        """, (f"%{q}%",))

    rows = cur.fetchall()
    return [CakeOrder.from_row(row) for row in rows]


def update_pickup_time(order_id: int, new_pickup_time: str):
    """Update the pick-up time of an existing order."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE cakeOrder SET pickUpTime = ? WHERE orderID = ?", (new_pickup_time, order_id))
    conn.commit()
    conn.close()

def delete_order(order_id: int):
    """Delete an order from the database by orderID."""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("DELETE FROM cakeOrder WHERE orderID = ?", (order_id,))
    conn.commit()
    conn.close()
