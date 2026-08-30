from datetime import datetime
from typing import List, Dict, Any

import pandas as pd

from app.config import REPORTS_DIR
from app.repositories.snapshot_repository import SnapshotRepository
from app.services.analysis_service import AnalysisService
from app.services.risk_service import RiskService


class ReportService:
    @staticmethod
    def _build_report_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        report_rows: List[Dict[str, Any]] = []

        for row in rows:
            report_rows.append({
                "کد": row.get("customer_code", ""),
                "نام": row.get("customer_name", ""),
                "مبلغ قبلی": row.get("previous_amount", 0),
                "مبلغ فعلی": row.get("current_amount", 0),
                "اختلاف": row.get("difference", 0),
                "درصد پرداخت": row.get("payment_percent", ""),
                "وضعیت": row.get("status", ""),
                "امتیاز ریسک": row.get("risk_score", 0),
                "سطح ریسک": row.get("risk_level", ""),
            })

        return report_rows

    @staticmethod
    def export_latest_analysis_report() -> str:
        latest_snapshot = SnapshotRepository.get_latest_snapshot()

        if not latest_snapshot:
            raise ValueError("هیچ snapshot ای برای گزارش‌گیری وجود ندارد.")

        analysis_result = AnalysisService.analyze_snapshot(latest_snapshot["id"])

        if not analysis_result["success"]:
            raise ValueError("تحلیل snapshot با خطا مواجه شد.")

        enriched_rows = RiskService.enrich_analysis_rows(analysis_result["rows"])
        return ReportService.export_rows_to_excel(
            rows=enriched_rows,
            report_prefix=f"analysis_report_{latest_snapshot['id']}",
            sheet_name="Analysis"
        )

    @staticmethod
    def export_rows_to_excel(
        rows: List[Dict[str, Any]],
        report_prefix: str = "custom_report",
        sheet_name: str = "Report"
    ) -> str:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"{report_prefix}_{timestamp}.xlsx"
        output_path = REPORTS_DIR / file_name

        report_rows = ReportService._build_report_rows(rows)
        df = pd.DataFrame(report_rows)
        df.to_excel(output_path, index=False, sheet_name=sheet_name)

        return str(output_path)

    @staticmethod
    def ensure_reports_dir() -> str:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        return str(REPORTS_DIR)