from typing import Dict, Any, List

from app.repositories.snapshot_repository import SnapshotRepository
from app.repositories.balance_repository import BalanceRepository


class AnalysisService:
    STATUS_NEW = "بدهکار جدید"
    STATUS_SETTLED = "تسویه شده"
    STATUS_INCREASED = "افزایش بدهی"
    STATUS_DECREASED = "کاهش بدهی"
    STATUS_UNCHANGED = "بدون تغییر"

    @staticmethod
    def _rows_to_map(rows) -> Dict[str, Dict[str, Any]]:
        result: Dict[str, Dict[str, Any]] = {}

        for row in rows:
            customer_code = str(row["customer_code"]).strip()
            result[customer_code] = {
                "customer_id": row["customer_id"],
                "customer_code": customer_code,
                "customer_name": row["customer_name"],
                "amount": float(row["amount"])
            }

        return result

    @staticmethod
    def _calculate_payment_percent(previous_amount: float, current_amount: float):
        if previous_amount <= 0:
            return None

        return ((previous_amount - current_amount) / previous_amount) * 100

    @staticmethod
    def analyze_snapshot(snapshot_id: int) -> Dict[str, Any]:
        current_snapshot = SnapshotRepository.get_snapshot_by_id(snapshot_id)

        if not current_snapshot:
            return {
                "success": False,
                "message": "Snapshot پیدا نشد.",
                "summary": {},
                "rows": []
            }

        previous_snapshot = SnapshotRepository.get_previous_snapshot(
            current_snapshot_id=current_snapshot["id"],
            current_snapshot_date=current_snapshot["snapshot_date"]
        )

        current_rows = BalanceRepository.get_balances_by_snapshot(current_snapshot["id"])
        current_map = AnalysisService._rows_to_map(current_rows)

        previous_map = {}
        previous_snapshot_id = None

        if previous_snapshot:
            previous_snapshot_id = previous_snapshot["id"]
            previous_rows = BalanceRepository.get_balances_by_snapshot(previous_snapshot_id)
            previous_map = AnalysisService._rows_to_map(previous_rows)

        all_codes = sorted(set(current_map.keys()) | set(previous_map.keys()))

        analysis_rows: List[Dict[str, Any]] = []

        for code in all_codes:
            current_item = current_map.get(code)
            previous_item = previous_map.get(code)

            customer_name = ""
            previous_amount = 0.0
            current_amount = 0.0
            difference = 0.0
            payment_percent = None
            status = ""

            if current_item and not previous_item:
                customer_name = current_item["customer_name"]
                current_amount = current_item["amount"]
                difference = current_amount
                status = AnalysisService.STATUS_NEW

            elif previous_item and not current_item:
                customer_name = previous_item["customer_name"]
                previous_amount = previous_item["amount"]
                difference = -previous_amount
                payment_percent = 100.0 if previous_amount > 0 else None
                status = AnalysisService.STATUS_SETTLED

            else:
                customer_name = current_item["customer_name"]
                previous_amount = previous_item["amount"]
                current_amount = current_item["amount"]
                difference = current_amount - previous_amount
                payment_percent = AnalysisService._calculate_payment_percent(previous_amount, current_amount)

                if current_amount > previous_amount:
                    status = AnalysisService.STATUS_INCREASED
                elif current_amount < previous_amount:
                    status = AnalysisService.STATUS_DECREASED
                else:
                    status = AnalysisService.STATUS_UNCHANGED

            analysis_rows.append({
                "customer_code": code,
                "customer_name": customer_name,
                "previous_amount": previous_amount,
                "current_amount": current_amount,
                "difference": difference,
                "payment_percent": payment_percent,
                "status": status
            })

        summary = {
            "current_snapshot_id": current_snapshot["id"],
            "current_snapshot_date": current_snapshot["snapshot_date"],
            "previous_snapshot_id": previous_snapshot_id,
            "total_customers": len(analysis_rows),
            "new_count": sum(1 for row in analysis_rows if row["status"] == AnalysisService.STATUS_NEW),
            "settled_count": sum(1 for row in analysis_rows if row["status"] == AnalysisService.STATUS_SETTLED),
            "increased_count": sum(1 for row in analysis_rows if row["status"] == AnalysisService.STATUS_INCREASED),
            "decreased_count": sum(1 for row in analysis_rows if row["status"] == AnalysisService.STATUS_DECREASED),
            "unchanged_count": sum(1 for row in analysis_rows if row["status"] == AnalysisService.STATUS_UNCHANGED),
            "total_previous_amount": sum(row["previous_amount"] for row in analysis_rows),
            "total_current_amount": sum(row["current_amount"] for row in analysis_rows),
        }

        return {
            "success": True,
            "message": "تحلیل با موفقیت انجام شد.",
            "summary": summary,
            "rows": analysis_rows
        }