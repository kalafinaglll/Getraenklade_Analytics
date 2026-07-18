"""Core relational domain model. No soft delete is used: imports and audit rows are immutable."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import Base

Money = Numeric(18, 6)
Quantity = Numeric(18, 6)


class Organization(Base):
    __tablename__ = "organizations"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class OrganizationRow(Base):
    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class User(OrganizationRow):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(320))
    display_name: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(40))
    __table_args__ = (UniqueConstraint("organization_id", "email"),)


class Store(OrganizationRow):
    __tablename__ = "stores"
    name: Mapped[str] = mapped_column(String(200))
    timezone: Mapped[str] = mapped_column(String(64))
    currency: Mapped[str] = mapped_column(String(3))
    business_day_cutoff: Mapped[str] = mapped_column(String(5), default="00:00")
    __table_args__ = (UniqueConstraint("organization_id", "name"),)


class Product(OrganizationRow):
    __tablename__ = "products"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    sku: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(100))
    __table_args__ = (UniqueConstraint("organization_id", "store_id", "sku"),)


class ProductVariant(OrganizationRow):
    __tablename__ = "product_variants"
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[Decimal] = mapped_column(Money)
    currency: Mapped[str] = mapped_column(String(3))
    __table_args__ = (UniqueConstraint("organization_id", "product_id", "name"),)


class Ingredient(OrganizationRow):
    __tablename__ = "ingredients"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    sku: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(200))
    base_unit: Mapped[str] = mapped_column(String(20))
    __table_args__ = (UniqueConstraint("organization_id", "store_id", "sku"),)


class Recipe(OrganizationRow):
    __tablename__ = "recipes"
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    version: Mapped[str] = mapped_column(String(40))
    effective_from: Mapped[date] = mapped_column(Date)
    __table_args__ = (UniqueConstraint("organization_id", "product_id", "version"),)


class RecipeIngredient(OrganizationRow):
    __tablename__ = "recipe_ingredients"
    recipe_id: Mapped[int] = mapped_column(ForeignKey("recipes.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), index=True)
    quantity: Mapped[Decimal] = mapped_column(Quantity)
    unit: Mapped[str] = mapped_column(String(20))
    __table_args__ = (UniqueConstraint("organization_id", "recipe_id", "ingredient_id"),)


class Supplier(OrganizationRow):
    __tablename__ = "suppliers"
    name: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(30), default="active")
    __table_args__ = (UniqueConstraint("organization_id", "name"),)


class SupplierOffer(OrganizationRow):
    __tablename__ = "supplier_offers"
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), index=True)
    unit_price: Mapped[Decimal] = mapped_column(Money)
    unit: Mapped[str] = mapped_column(String(20))
    freight: Mapped[Decimal] = mapped_column(Money, default=Decimal("0"))
    minimum_order_quantity: Mapped[Decimal] = mapped_column(Quantity)
    payment_terms_days: Mapped[int] = mapped_column(Integer)
    lead_time_days: Mapped[int] = mapped_column(Integer)
    valid_from: Mapped[date] = mapped_column(Date)
    valid_to: Mapped[date | None] = mapped_column(Date)


class PurchaseOrder(OrganizationRow):
    __tablename__ = "purchase_orders"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), index=True)
    order_number: Mapped[str] = mapped_column(String(100))
    ordered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    business_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(30))
    __table_args__ = (UniqueConstraint("organization_id", "store_id", "order_number"),)


class PurchaseOrderItem(OrganizationRow):
    __tablename__ = "purchase_order_items"
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchase_orders.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), index=True)
    quantity: Mapped[Decimal] = mapped_column(Quantity)
    unit: Mapped[str] = mapped_column(String(20))
    unit_cost: Mapped[Decimal] = mapped_column(Money)
    total_amount: Mapped[Decimal] = mapped_column(Money)


class InventoryMovement(OrganizationRow):
    __tablename__ = "inventory_movements"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    business_date: Mapped[date] = mapped_column(Date, index=True)
    quantity: Mapped[Decimal] = mapped_column(Quantity)
    unit: Mapped[str] = mapped_column(String(20))
    movement_type: Mapped[str] = mapped_column(String(30))
    unit_cost: Mapped[Decimal | None] = mapped_column(Money)


class InventoryCount(OrganizationRow):
    __tablename__ = "inventory_counts"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("ingredients.id"), index=True)
    counted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    business_date: Mapped[date] = mapped_column(Date, index=True)
    quantity: Mapped[Decimal] = mapped_column(Quantity)
    unit: Mapped[str] = mapped_column(String(20))
    unit_cost: Mapped[Decimal] = mapped_column(Money)
    __table_args__ = (
        UniqueConstraint("organization_id", "store_id", "ingredient_id", "business_date"),
    )


class Sale(OrganizationRow):
    __tablename__ = "sales"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    order_number: Mapped[str] = mapped_column(String(100))
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    business_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(30))
    net_amount: Mapped[Decimal] = mapped_column(Money)
    discount_amount: Mapped[Decimal] = mapped_column(Money)
    refund_amount: Mapped[Decimal] = mapped_column(Money)
    customer_id: Mapped[int | None] = mapped_column(ForeignKey("customers.id"), index=True)
    __table_args__ = (
        UniqueConstraint("organization_id", "store_id", "order_number"),
        Index("ix_sales_store_date", "store_id", "business_date"),
    )


class SaleItem(OrganizationRow):
    __tablename__ = "sale_items"
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales.id"), index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    quantity: Mapped[Decimal] = mapped_column(Quantity)
    quantity_unit: Mapped[str] = mapped_column(String(20))
    net_amount: Mapped[Decimal] = mapped_column(Money)
    discount_amount: Mapped[Decimal] = mapped_column(Money)
    refund_amount: Mapped[Decimal] = mapped_column(Money)


class Employee(OrganizationRow):
    __tablename__ = "employees"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    employee_ref: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(100))
    hourly_cost: Mapped[Decimal | None] = mapped_column(Money)
    __table_args__ = (UniqueConstraint("organization_id", "store_id", "employee_ref"),)


class Shift(OrganizationRow):
    __tablename__ = "shifts"
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), index=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    business_date: Mapped[date] = mapped_column(Date, index=True)
    actual: Mapped[bool] = mapped_column(default=False)


class Customer(OrganizationRow):
    __tablename__ = "customers"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    anonymous_ref: Mapped[str] = mapped_column(String(100))
    joined_on: Mapped[date] = mapped_column(Date)
    consent_status: Mapped[str] = mapped_column(String(30))
    __table_args__ = (UniqueConstraint("organization_id", "store_id", "anonymous_ref"),)


class MembershipEvent(OrganizationRow):
    __tablename__ = "membership_events"
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    event_type: Mapped[str] = mapped_column(String(40))
    metadata_json: Mapped[str | None] = mapped_column(Text)


class DataImport(OrganizationRow):
    __tablename__ = "data_imports"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    file_type: Mapped[str] = mapped_column(String(50))
    file_sha256: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(30))
    mapping_version: Mapped[str] = mapped_column(String(40))
    __table_args__ = (
        UniqueConstraint("organization_id", "store_id", "file_sha256", "mapping_version"),
    )


class DataQualityIssue(OrganizationRow):
    __tablename__ = "data_quality_issues"
    data_import_id: Mapped[int] = mapped_column(ForeignKey("data_imports.id"), index=True)
    row_number: Mapped[int | None] = mapped_column(Integer)
    severity: Mapped[str] = mapped_column(String(20))
    rule_code: Mapped[str] = mapped_column(String(60))
    message: Mapped[str] = mapped_column(Text)


class AnalysisRun(OrganizationRow):
    __tablename__ = "analysis_runs"
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    period_start: Mapped[date] = mapped_column(Date)
    period_end: Mapped[date] = mapped_column(Date)
    metric_version: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(30))


class Recommendation(OrganizationRow):
    __tablename__ = "recommendations"
    analysis_run_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id"), index=True)
    category: Mapped[str] = mapped_column(String(60))
    title: Mapped[str] = mapped_column(String(300))
    observation: Mapped[str] = mapped_column(Text)
    evidence: Mapped[str] = mapped_column(Text)
    formula_or_method: Mapped[str] = mapped_column(Text)
    assumptions: Mapped[str] = mapped_column(Text)
    recommended_action: Mapped[str] = mapped_column(Text)
    estimated_impact_low: Mapped[Decimal | None] = mapped_column(Money)
    estimated_impact_base: Mapped[Decimal | None] = mapped_column(Money)
    estimated_impact_high: Mapped[Decimal | None] = mapped_column(Money)
    confidence: Mapped[str] = mapped_column(String(20))
    risks: Mapped[str] = mapped_column(Text)
    validation_plan: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    rule_version: Mapped[str] = mapped_column(String(40))
