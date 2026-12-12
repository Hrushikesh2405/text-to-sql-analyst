import sqlite3
from typing import List, Tuple, Any

class DatabaseManager:
    def __init__(self, db_name: str = "ecommerce.db"):
        self.db_name = db_name

    def get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_name)

    def initialize_database(self) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                signup_date TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                unit_price REAL NOT NULL,
                cost_price REAL NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)

        cursor.execute("SELECT COUNT(*) FROM customers")
        if cursor.fetchone()[0] == 0:
            self._seed_data(cursor)

        conn.commit()
        conn.close()

    def _seed_data(self, cursor: sqlite3.Cursor) -> None:
        customers = [
            ("Aarav Sharma", "Bengaluru", "2026-06-12"),
            ("Priya Nair", "Hyderabad", "2026-06-25"),
            ("Rohan Verma", "Mumbai", "2026-07-04"),
            ("Ananya Reddy", "Chennai", "2026-07-18"),
            ("Vikram Patel", "Delhi", "2026-08-01"),
            ("Sneha Kulkarni", "Pune", "2026-08-14"),
            ("Karthik Rao", "Hyderabad", "2026-08-22"),
            ("Meera Iyer", "Bengaluru", "2026-09-03"),
            ("Aditya Joshi", "Mumbai", "2026-09-11"),
            ("Divya Menon", "Kochi", "2026-09-19"),
            ("Siddharth Malhotra", "Delhi", "2026-10-02"),
            ("Neha Gupta", "Kolkata", "2026-10-10"),
            ("Rahul Deshmukh", "Pune", "2026-10-17"),
            ("Pooja Hegde", "Bengaluru", "2026-11-01"),
            ("Arjun Kapoor", "Hyderabad", "2026-11-08")
        ]
        cursor.executemany(
            "INSERT INTO customers (name, city, signup_date) VALUES (?, ?, ?)",
            customers
        )

        products = [
            ("Wireless Mechanical Keyboard", "Peripherals", 4500.0, 2600.0),
            ("USB-C Docking Station", "Accessories", 3200.0, 1800.0),
            ("Ergonomic Laptop Stand", "Accessories", 1800.0, 850.0),
            ("Noise Cancelling Headphones", "Audio", 8500.0, 5100.0),
            ("4K Ultra HD Webcam", "Peripherals", 6200.0, 3700.0),
            ("27-Inch IPS Monitor", "Displays", 18500.0, 13200.0),
            ("Vertical Ergonomic Mouse", "Peripherals", 2400.0, 1250.0),
            ("Portable NVMe SSD 1TB", "Storage", 7800.0, 5200.0),
            ("Studio Condenser Microphone", "Audio", 5400.0, 3100.0),
            ("GaN 100W Fast Charger", "Accessories", 2900.0, 1500.0),
            ("Ultrawide Monitor Light Bar", "Accessories", 3600.0, 1950.0),
            ("Bluetooth Desk Speakers", "Audio", 4800.0, 2800.0)
        ]
        cursor.executemany(
            "INSERT INTO products (product_name, category, unit_price, cost_price) VALUES (?, ?, ?, ?)",
            products
        )

        orders = [
            (1, 6, 1, "2026-07-10", "Delivered"),
            (2, 1, 2, "2026-07-15", "Delivered"),
            (3, 4, 1, "2026-07-22", "Delivered"),
            (4, 3, 3, "2026-07-28", "Delivered"),
            (5, 2, 2, "2026-08-05", "Delivered"),
            (1, 8, 1, "2026-08-12", "Delivered"),
            (6, 5, 1, "2026-08-19", "Cancelled"),
            (7, 4, 1, "2026-08-25", "Delivered"),
            (2, 7, 2, "2026-08-30", "Delivered"),
            (8, 6, 1, "2026-09-05", "Delivered"),
            (3, 10, 2, "2026-09-09", "Delivered"),
            (9, 1, 1, "2026-09-14", "Delivered"),
            (10, 9, 1, "2026-09-18", "Returned"),
            (4, 8, 2, "2026-09-22", "Delivered"),
            (5, 4, 1, "2026-09-27", "Delivered"),
            (7, 6, 1, "2026-10-03", "Delivered"),
            (11, 5, 2, "2026-10-06", "Delivered"),
            (1, 4, 1, "2026-10-11", "Delivered"),
            (12, 3, 2, "2026-10-14", "Delivered"),
            (6, 2, 3, "2026-10-18", "Delivered"),
            (13, 12, 1, "2026-10-21", "Cancelled"),
            (8, 1, 2, "2026-10-25", "Delivered"),
            (2, 6, 1, "2026-10-29", "Delivered"),
            (9, 8, 1, "2026-11-02", "Delivered"),
            (14, 4, 2, "2026-11-04", "Delivered"),
            (3, 6, 1, "2026-11-07", "Delivered"),
            (15, 5, 1, "2026-11-10", "Delivered"),
            (10, 11, 2, "2026-11-12", "Delivered"),
            (1, 1, 1, "2026-11-15", "Returned"),
            (7, 8, 2, "2026-11-18", "Delivered"),
            (11, 6, 1, "2026-11-20", "Delivered"),
            (4, 9, 2, "2026-11-23", "Delivered"),
            (5, 12, 1, "2026-11-26", "Delivered"),
            (12, 4, 1, "2026-11-28", "Delivered"),
            (2, 5, 2, "2026-11-30", "Delivered"),
            (8, 6, 2, "2026-12-01", "Delivered"),
            (14, 8, 2, "2026-12-01", "Delivered"),
            (1, 4, 2, "2026-12-02", "Delivered"),
            (7, 1, 3, "2026-12-02", "Delivered"),
            (15, 6, 1, "2026-12-03", "Delivered"),
            (3, 5, 2, "2026-12-03", "Delivered"),
            (11, 8, 1, "2026-12-04", "Cancelled"),
            (6, 4, 1, "2026-12-04", "Delivered"),
            (9, 12, 2, "2026-12-05", "Delivered"),
            (13, 6, 1, "2026-12-05", "Delivered")
        ]
        cursor.executemany(
            "INSERT INTO orders (customer_id, product_id, quantity, order_date, status) VALUES (?, ?, ?, ?, ?)",
            orders
        )

    def get_schema_description(self) -> str:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = cursor.fetchall()
        conn.close()

        schema_parts = []
        for table_name, create_sql in tables:
            schema_parts.append(f"Table: {table_name}\n{create_sql}")
        return "\n\n".join(schema_parts)

    def execute_safe_query(self, sql_query: str) -> Tuple[List[str], List[Tuple[Any, ...]]]:
        cleaned = sql_query.strip().rstrip(";")
        upper_sql = cleaned.upper()

        if not (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")):
            raise ValueError("Only read-only SELECT queries are permitted.")

        forbidden = ["DROP ", "DELETE ", "UPDATE ", "INSERT ", "ALTER ", "TRUNCATE ", "REPLACE ", "ATTACH ", "PRAGMA "]
        for keyword in forbidden:
            if keyword in upper_sql:
                raise ValueError(f"Forbidden SQL operation detected: {keyword.strip()}")

        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(cleaned)
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            return columns, rows
        finally:
            conn.close()


if __name__ == "__main__":
    db = DatabaseManager()
    db.initialize_database()
    print("Database initialized successfully with expanded dataset!")