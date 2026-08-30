from datetime import datetime
from app.database.connection import get_connection


class CustomerRepository:
    @staticmethod
    def get_by_code(customer_code: str):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM customers WHERE customer_code = ?",
            (customer_code,)
        )

        row = cursor.fetchone()
        conn.close()
        return row

    @staticmethod
    def create(customer_code: str, customer_name: str) -> int:
        now = datetime.now().isoformat()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO customers (customer_code, customer_name, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (customer_code, customer_name, now, now)
        )

        conn.commit()
        customer_id = cursor.lastrowid
        conn.close()
        return customer_id

    @staticmethod
    def update_name(customer_id: int, customer_name: str) -> None:
        now = datetime.now().isoformat()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE customers
            SET customer_name = ?, updated_at = ?
            WHERE id = ?
            """,
            (customer_name, now, customer_id)
        )

        conn.commit()
        conn.close()

    @staticmethod
    def get_or_create(customer_code: str, customer_name: str) -> int:
        existing = CustomerRepository.get_by_code(customer_code)

        if existing:
            if existing["customer_name"] != customer_name:
                CustomerRepository.update_name(existing["id"], customer_name)
            return existing["id"]

        return CustomerRepository.create(customer_code, customer_name)