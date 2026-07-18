"""CSV import stages: preview, validate, commit."""

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

SUPPORTED_FILES = {
    "products.csv": ("sku", "name", "category"),
    "ingredients.csv": ("sku", "name", "base_unit"),
    "recipes.csv": ("product_sku", "ingredient_sku", "quantity", "unit"),
    "sales.csv": ("order_number", "occurred_at", "status", "net_amount"),
    "sale_items.csv": ("order_number", "product_sku", "quantity", "quantity_unit", "net_amount"),
    "purchases.csv": ("order_number", "ingredient_sku", "quantity", "unit", "unit_cost"),
    "inventory_counts.csv": ("counted_at", "ingredient_sku", "quantity", "unit", "unit_cost"),
    "employees.csv": ("employee_ref", "role"),
    "shifts.csv": ("employee_ref", "start_at", "end_at"),
    "customers.csv": ("anonymous_ref", "joined_on", "consent_status"),
}


@dataclass(frozen=True)
class QualityIssue:
    row_number: int | None
    severity: str
    rule_code: str
    message: str


def parse_csv(filename: str, content: str) -> list[dict[str, str]]:
    if filename not in SUPPORTED_FILES:
        raise ValueError(f"unsupported file: {filename}")
    return list(csv.DictReader(io.StringIO(content)))


def preview(filename: str, content: str) -> dict[str, object]:
    rows = parse_csv(filename, content)
    headers = list(rows[0]) if rows else []
    required = set(SUPPORTED_FILES[filename])
    return {
        "file": filename,
        "headers": headers,
        "mapped_fields": {h: h for h in headers if h in required},
        "row_count": len(rows),
    }


def validate(filename: str, content: str) -> list[QualityIssue]:
    rows = parse_csv(filename, content)
    required = set(SUPPORTED_FILES[filename])
    issues: list[QualityIssue] = []
    if not rows:
        return [QualityIssue(None, "error", "EMPTY_FILE", "文件没有数据行")]
    missing = required.difference(rows[0])
    issues.extend(
        QualityIssue(1, "error", "MISSING_FIELD", f"缺少必填字段: {field}")
        for field in sorted(missing)
    )
    seen: set[tuple[str, ...]] = set()
    for number, row in enumerate(rows, 2):
        key = tuple(row.get(field, "") for field in sorted(required))
        if key in seen:
            issues.append(QualityIssue(number, "error", "DUPLICATE_ROW", "重复记录"))
        seen.add(key)
        for field in ("quantity", "unit_cost", "net_amount"):
            if field in row and row[field]:
                try:
                    if Decimal(row[field]) < 0:
                        issues.append(
                            QualityIssue(number, "error", "NEGATIVE_VALUE", f"{field} 不能为负数")
                        )
                except InvalidOperation:
                    issues.append(
                        QualityIssue(number, "error", "INVALID_NUMBER", f"{field} 不是有效数字")
                    )
        for field in ("occurred_at", "counted_at", "start_at", "end_at", "joined_on"):
            if field in row and not row[field]:
                issues.append(QualityIssue(number, "error", "INVALID_TIME", f"{field} 不能为空"))
    return issues
