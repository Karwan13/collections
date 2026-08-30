from typing import List, Dict, Any


def validate_import_rows(rows: List[Dict[str, Any]]) -> List[str]:
    errors: List[str] = []

    if not rows:
        errors.append("فایل اکسل خالی است.")
        return errors

    for index, row in enumerate(rows, start=1):
        customer_code = str(row.get("customer_code", "")).strip()
        customer_name = str(row.get("customer_name", "")).strip()
        amount = row.get("amount")

        if not customer_code:
            errors.append(f"ردیف {index}: کد مشتری خالی است.")

        if not customer_name:
            errors.append(f"ردیف {index}: نام مشتری خالی است.")

        if amount is None or amount == "":
            errors.append(f"ردیف {index}: مبلغ خالی است.")
        else:
            try:
                amount_value = float(amount)
                if amount_value < 0:
                    errors.append(f"ردیف {index}: مبلغ نمی‌تواند منفی باشد.")
            except (TypeError, ValueError):
                errors.append(f"ردیف {index}: مبلغ عددی نیست.")

    return errors