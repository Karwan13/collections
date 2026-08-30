from typing import Optional, List
from app.database.connection import get_connection


class SnapshotRepository:
    @staticmethod
    def create_snapshot(
        title: str,
        snapshot_date: str,
        source_file: str,
        imported_at: str,
        row_count: int,
        description: Optional[str] = None
    ) -> int:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO snapshots (title, snapshot_date, source_file, imported_at, row_count, description)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, snapshot_date, source_file, imported_at, row_count, description)
        )

        conn.commit()
        snapshot_id = cursor.lastrowid
        conn.close()
        return snapshot_id

    @staticmethod
    def get_latest_snapshot():
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM snapshots
            ORDER BY snapshot_date DESC, id DESC
            LIMIT 1
            """
        )

        row = cursor.fetchone()
        conn.close()
        return row

    @staticmethod
    def get_snapshot_by_id(snapshot_id: int):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM snapshots
            WHERE id = ?
            """,
            (snapshot_id,)
        )

        row = cursor.fetchone()
        conn.close()
        return row

    @staticmethod
    def get_previous_snapshot(current_snapshot_id: int, current_snapshot_date: str):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM snapshots
            WHERE
                snapshot_date < ?
                OR (snapshot_date = ? AND id < ?)
            ORDER BY snapshot_date DESC, id DESC
            LIMIT 1
            """,
            (current_snapshot_date, current_snapshot_date, current_snapshot_id)
        )

        row = cursor.fetchone()
        conn.close()
        return row

    @staticmethod
    def get_all_snapshots() -> List:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM snapshots
            ORDER BY snapshot_date DESC, id DESC
            """
        )

        rows = cursor.fetchall()
        conn.close()
        return rows

    @staticmethod
    def delete_snapshot(snapshot_id: int) -> None:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM balances WHERE snapshot_id = ?",
            (snapshot_id,)
        )

        cursor.execute(
            "DELETE FROM snapshots WHERE id = ?",
            (snapshot_id,)
        )

        conn.commit()
        conn.close()