from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class DetailInfo:
    sections: dict[str, str] = field(default_factory=dict)
    product_package: str = ""
    base_package: str = ""
    detail_url: str = ""
    fetch_error: str = ""


@dataclass(slots=True)
class ProductRecord:
    raw: dict[str, Any]
    detail: DetailInfo = field(default_factory=DetailInfo)
    sku_options: list[dict[str, Any]] = field(default_factory=list)

