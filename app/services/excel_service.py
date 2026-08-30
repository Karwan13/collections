from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
from openpyxl import Workbook

from app.config import TEMPLATES_DIR


class ExcelService:
    REQUIRED_COLUMN_COUNT = 3

    @staticmethod
    def read_customer_excel(file_path: str) -> List[Dict[str, Any]]:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError("فایل اکسل پیدا نشد.")

        if path.suffix.lower() not in [".xlsx", ".xls"]:
            raise ValueError("فرمت فایل باید Excel باشد.")

        df = pd.read_excel(path)

        if df.shape[1] < ExcelService.REQUIRED_COLUMN_COUNT:
            raise ValueError("فایل باید حداقل 3 ستون داشته باشد.")

        df = df.iloc[:, :3].copy()
        df.columns = ["customer_code", "customer_name", "amount"]

        rows: List[Dict[str, Any]] = []

        for _, row in df.iterrows():
            customer_code = "" if pd.isna(row["customer_code"]) else str(row["customer_code"]).strip()
            customer_name = "" if pd.isna(row["customer_name"]) else str(row["customer_name"]).strip()
            amount = None if pd.isna(row["amount"]) else row["amount"]

            rows.append({
                "customer_code": customer_code,
                "customer_name": customer_name,
                "amount": amount
            })

        return rows

    @staticmethod
    def create_raw_import_template() -> str:
        TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

        output_path = TEMPLATES_DIR / "raw_import_template.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Template"

        ws.append(["کد مشتری", "نام مشتری", "مبلغ"])
        ws.append(["1001", "مشتری نمونه 1", 5000000])
        ws.append(["1002", "مشتری نمونه 2", 12000000])

        wb.save(output_path)

        return str(output_path)