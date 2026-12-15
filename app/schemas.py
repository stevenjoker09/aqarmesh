"""Validated API input models."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

PropertyType = Literal["apartment", "villa", "land", "shop", "office", "warehouse", "other"]
TransactionType = Literal["sale", "rent"]
PropertyStatus = Literal["available", "reserved", "sold", "rented"]


class StrictInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class PropertyCreate(StrictInput):
    title: str = Field(min_length=2, max_length=160)
    property_type: PropertyType
    transaction_type: TransactionType
    wilaya: str = Field(min_length=2, max_length=100)
    city: str = Field(default="", max_length=100)
    area_m2: float | None = Field(default=None, gt=0)
    price: float | None = Field(default=None, ge=0)
    currency: Literal["DZD", "EUR", "USD"] = "DZD"
    bedrooms: int | None = Field(default=None, ge=0, le=30)
    bathrooms: int | None = Field(default=None, ge=0, le=30)
    description: str = Field(default="", max_length=3000)
    status: PropertyStatus = "available"


class ClientCreate(StrictInput):
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(default="", max_length=40)
    email: str = Field(default="", max_length=254)
    notes: str = Field(default="", max_length=2000)


class RequestCreate(StrictInput):
    client_id: str
    title: str = Field(min_length=2, max_length=160)
    property_type: PropertyType | None = None
    transaction_type: TransactionType | None = None
    wilaya: str | None = Field(default=None, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)
    currency: Literal["DZD", "EUR", "USD"] = "DZD"
    min_area_m2: float | None = Field(default=None, gt=0)
    max_area_m2: float | None = Field(default=None, gt=0)
    min_bedrooms: int | None = Field(default=None, ge=0, le=30)
    notes: str = Field(default="", max_length=2000)

    @model_validator(mode="before")
    @classmethod
    def normalize_optional_text(cls, values):
        if isinstance(values, dict):
            values = values.copy()
            for key in ("property_type", "transaction_type", "wilaya", "city"):
                value = values.get(key)
                if isinstance(value, str) and not value.strip():
                    values[key] = None
        return values

    @model_validator(mode="after")
    def validate_ranges(self) -> "RequestCreate":
        if self.min_price is not None and self.max_price is not None and self.min_price > self.max_price:
            raise ValueError("min_price must not exceed max_price")
        if self.min_area_m2 is not None and self.max_area_m2 is not None and self.min_area_m2 > self.max_area_m2:
            raise ValueError("min_area_m2 must not exceed max_area_m2")
        if not any(
            value is not None
            for value in (
                self.property_type, self.transaction_type, self.wilaya, self.city,
                self.min_price, self.max_price, self.min_area_m2, self.max_area_m2,
                self.min_bedrooms,
            )
        ):
            raise ValueError("At least one matching criterion is required")
        return self


class ShareCreate(StrictInput):
    request_id: str
