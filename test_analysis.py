from pathlib import Path
from openpyxl import Workbook

from app.database.init_db import init_database
from app.services.import_service import ImportService
from app.services.analysis_service import AnalysisService
from app.services.risk_service import RiskService


BASE_DIR = Path(__file__).resolve().parent


def create_excel_file(file_name: str, rows: list) -> str:
    file_path = BASE_DIR / file_name

    wb = Workbook()
    ws = wb.active
    ws.title = "Data"

    ws.append(["کد مشتری", "نام مشتری", "مبلغ", "ستون اضافه"])
    for row in rows:
        ws.append(row)

    wb.save(file_path)
    return str(file_path)


def main():
    init_database()

    file1 = create_excel_file("snapshot1.xlsx", [
        ["1001", "مشتری الف", 1000000, "x"],
        ["1002", "مشتری ب", 2000000, "x"],
        ["1003", "مشتری ج", 3000000, "x"],
    ])

    file2 = create_excel_file("snapshot2.xlsx", [
        ["1001", "مشتری الف", 500000, "x"],
        ["1002", "مشتری ب", 2500000, "x"],
        ["1004", "مشتری د", 1500000, "x"],
    ])

    result1 = ImportService.import_snapshot(
        file_path=file1,
        snapshot_date="2026-08-20",
        title="لیست اول"
    )
    print("Import 1:")
    print(result1)

    result2 = ImportService.import_snapshot(
        file_path=file2,
        snapshot_date="2026-08-25",
        title="لیست دوم"
    )
    print("\nImport 2:")
    print(result2)

    if result2["success"]:
        analysis = AnalysisService.analyze_snapshot(result2["snapshot_id"])

        print("\nSummary:")
        print(analysis["summary"])

        print("\nAnalysis Rows:")
        for row in analysis["rows"]:
            print(row)

        enriched_rows = RiskService.enrich_analysis_rows(analysis["rows"])
        risk_summary = RiskService.build_risk_summary(enriched_rows)

        print("\nRisk Summary:")
        print(risk_summary)

        print("\nEnriched Rows:")
        for row in enriched_rows:
            print(row)


if __name__ == "__main__":
    main()