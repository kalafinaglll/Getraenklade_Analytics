from backend.app.imports import validate


def test_import_reports_missing_and_invalid_values() -> None:
    issues = validate("products.csv", "sku,name\nESP001,美式\n")
    assert any(issue.rule_code == "MISSING_FIELD" for issue in issues)


def test_import_reports_duplicates_and_negative_numbers() -> None:
    content = "order_number,product_sku,quantity,quantity_unit,net_amount\nO1,P1,-1,cup,bad\nO1,P1,-1,cup,bad\n"
    issues = validate("sale_items.csv", content)
    codes = {issue.rule_code for issue in issues}
    assert {"DUPLICATE_ROW", "NEGATIVE_VALUE", "INVALID_NUMBER"}.issubset(codes)
