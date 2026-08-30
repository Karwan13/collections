from app.database.init_db import init_database
from app.services.analysis_service import AnalysisService
from app.services.import_service import ImportService
from app.services.risk_service import RiskService
from app.services.excel_service import ExcelService


def main():
    init_database()

    template_path = ExcelService.create_raw_import_template()

    result = ImportService.import_snapshot(
        file_path=template_path,
        snapshot_date="2026-08-30",
        title="تست ریسک"
    )

    if result["success"]:
        analysis = AnalysisService.analyze_snapshot(result["snapshot_id"])
        enriched_rows = RiskService.enrich_analysis_rows(analysis["rows"])
        risk_summary = RiskService.build_risk_summary(enriched_rows)

        print("Risk Summary:")
        print(risk_summary)

        print("\nRows:")
        for row in enriched_rows:
            print(row)


if __name__ == "__main__":
    main()