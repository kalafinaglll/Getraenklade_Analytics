from decimal import Decimal

from backend.app.main import health, preview_import
from backend.app.schemas import ImportPreviewRequest
from packages.analytics.inventory import naive_baseline
from packages.analytics.sales import summarize_sales


def test_health_and_import_preview() -> None:
    assert health().status == "ok"
    response = preview_import(ImportPreviewRequest(file_type="products.csv", rows=[{"sku": "A"}]))
    assert response.row_count == 1


def test_sales_decimal_and_missing_orders() -> None:
    result = summarize_sales(Decimal("10.00"), 2)
    assert result.average_order_value == Decimal("5.00")
    assert summarize_sales(Decimal("10.00"), 0).average_order_value is None


def test_naive_does_not_use_future_data() -> None:
    assert naive_baseline([Decimal("2"), Decimal("3")]).forecast_quantity == Decimal("3")
    assert naive_baseline([]).forecast_quantity is None
