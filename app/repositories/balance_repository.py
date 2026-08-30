from app.database.connection import get_connection


class BalanceRepository:
    @staticmethod
    def create(snapshot_id: int, customer_id: int, amount: float) -> int:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO balances (snapshot_id, customer_id, amount)
            VALUES (?, ?, ?)
            """,
            (snapshot_id, customer_id, amount)
        )

        conn.commit()
        balance_id = cursor.lastrowid
        conn.close()
        return balance_id

    @staticmethod
    def get_balances_by_snapshot(snapshot_id: int):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                b.id,
                b.snapshot_id,
                b.customer_id,
                b.amount,
                c.customer_code,
                c.customer_name
            FROM balances b
            INNER JOIN customers c ON c.id = b.customer_id
            WHERE b.snapshot_id = ?
            ORDER BY c.customer_code
            """,
            (snapshot_id,)
        )

        rows = cursor.fetchall()
        conn.close()
        return rows