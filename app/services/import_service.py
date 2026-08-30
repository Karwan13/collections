from datetime import datetime
from typing import Dict, Any, List

from app.services.excel_service import ExcelService
from app.repositories.snapshot_repository import SnapshotRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.balance_repository import BalanceRepository
from app.utils.validators import validate_import_rows


class ImportService:
    @staticmethod
    def import_snapshot(
        file_path: str,
        snapshot_date: str,
        title: str = "",
        description: str = ""
    ) -> Dict[str, Any]:
        rows = ExcelService.read_customer_excel(file_path)
        errors: List[str] = validate_import_rows(rows)

        if errors:
            return {
                "success": False,
                "errors": errors,
                "snapshot_id": None,
                "row_count": 0
            }

        if not title.strip():
            title = f"Snapshot {snapshot_date}"

        imported_at = datetime.now().isoformat()

        snapshot_id = SnapshotRepository.create_snapshot(
            title=title,
            snapshot_date=snapshot_date,
            source_file=file_path,
            imported_at=imported_at,
            row_count=len(rows),
            description=description.strip() or None
        )

        for row in rows:
            customer_id = CustomerRepository.get_or_create(
                customer_code=str(row["customer_code"]).strip(),
                customer_name=str(row["customer_name"]).strip()
            )

            BalanceRepository.create(
                snapshot_id=snapshot_id,
                customer_id=customer_id,
                amount=float(row["amount"])
            )

        return {
            "success": True,
            "errors": [],
            "snapshot_id": snapshot_id,
            "row_count": len(rows)
        }