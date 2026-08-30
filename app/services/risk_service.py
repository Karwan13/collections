from typing import Dict, Any, List

from app.services.analysis_service import AnalysisService


class RiskService:
    LEVEL_LOW = "کم‌ریسک"
    LEVEL_MEDIUM = "متوسط"
    LEVEL_HIGH = "پرریسک"
    LEVEL_CRITICAL = "بحرانی"

    @staticmethod
    def _get_amount_score(current_amount: float) -> int:
        if current_amount >= 50_000_000:
            return 30
        if current_amount >= 20_000_000:
            return 20
        if current_amount >= 10_000_000:
            return 10
        if current_amount > 0:
            return 5
        return 0

    @staticmethod
    def _get_status_score(status: str) -> int:
        if status == AnalysisService.STATUS_INCREASED:
            return 35
        if status == AnalysisService.STATUS_UNCHANGED:
            return 20
        if status == AnalysisService.STATUS_NEW:
            return 15
        if status == AnalysisService.STATUS_DECREASED:
            return 5
        if status == AnalysisService.STATUS_SETTLED:
            return 0
        return 0

    @staticmethod
    def _get_payment_score(payment_percent):
        if payment_percent is None:
            return 0

        if payment_percent >= 100:
            return -20
        if payment_percent >= 50:
            return -15
        if payment_percent > 0:
            return -10
        if payment_percent == 0:
            return 10
        return 20

    @staticmethod
    def calculate_risk(row: Dict[str, Any]) -> Dict[str, Any]:
        current_amount = float(row.get("current_amount", 0) or 0)
        status = row.get("status", "")
        payment_percent = row.get("payment_percent")

        score = 0
        score += RiskService._get_amount_score(current_amount)
        score += RiskService._get_status_score(status)
        score += RiskService._get_payment_score(payment_percent)

        score = max(0, min(100, score))

        if score <= 25:
            level = RiskService.LEVEL_LOW
        elif score <= 50:
            level = RiskService.LEVEL_MEDIUM
        elif score <= 75:
            level = RiskService.LEVEL_HIGH
        else:
            level = RiskService.LEVEL_CRITICAL

        enriched = dict(row)
        enriched["risk_score"] = score
        enriched["risk_level"] = level
        return enriched

    @staticmethod
    def enrich_analysis_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [RiskService.calculate_risk(row) for row in rows]

    @staticmethod
    def build_risk_summary(rows: List[Dict[str, Any]]) -> Dict[str, int]:
        return {
            "low_risk_count": sum(1 for row in rows if row.get("risk_level") == RiskService.LEVEL_LOW),
            "medium_risk_count": sum(1 for row in rows if row.get("risk_level") == RiskService.LEVEL_MEDIUM),
            "high_risk_count": sum(1 for row in rows if row.get("risk_level") == RiskService.LEVEL_HIGH),
            "critical_risk_count": sum(1 for row in rows if row.get("risk_level") == RiskService.LEVEL_CRITICAL),
        }