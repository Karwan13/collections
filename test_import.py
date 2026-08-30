from app.database.init_db import init_database
from app.services.excel_service import ExcelService
from app.services.import_service import ImportService


def main():
    init_database()

    template_path = ExcelService.create_raw_import_template()
    print("Template created:", template_path)

    result = ImportService.import_snapshot(
        file_path=template_path,
        snapshot_date="2026-08-24",
        title="اولین لیست آزمایشی",
        description="ثبت تستی اولیه"
    )

    print(result)


if __name__ == "__main__":
    main()