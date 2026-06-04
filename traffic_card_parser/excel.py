from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .extractors import (
    clean_text,
    extract_attribution,
    extract_discount_period,
    extract_payment_date,
    extract_shipping_limit,
    extract_total_traffic,
    join_unique,
    money_with_unit,
)
from .models import ProductRecord


HEADERS = [
    "序号",
    "产品ID",
    "产品名",
    "运营商",
    "发货地区限制",
    "套餐优惠期",
    "优惠价格",
    "原价",
    "归属地",
    "年龄限制",
    "套餐用量",
    "通用流量(G)",
    "定向流量(G)",
    "通话时长",
    "缴费日期",
    "套餐详情",
    "优惠详情",
    "合约期",
    "快递方式",
    "激活方式",
    "充值链接/首充说明",
    "选号要求",
    "照片要求",
    "关键词",
    "办理区域选项",
    "销量",
    "详情链接",
    "封面图",
    "解析备注",
]


def product_to_row(index: int, product: ProductRecord) -> list[str | int]:
    raw = product.raw
    sections = product.detail.sections
    sku_options = join_unique(
        f"{item.get('skuName', '')} {item.get('desc', '')} {item.get('moneyStr', '')}"
        for item in product.sku_options
    )
    age = ""
    if raw.get("age1") or raw.get("age2"):
        age = f"{clean_text(raw.get('age1'))}-{clean_text(raw.get('age2'))}周岁"
    age = clean_text(sections.get("办卡年龄")) or age

    call_minutes = clean_text(raw.get("tonghua"))
    if call_minutes and not call_minutes.endswith("分钟"):
        call_minutes = f"{call_minutes}分钟"

    notes = []
    if product.detail.fetch_error:
        notes.append(f"详情页解析失败：{product.detail.fetch_error}")

    return [
        index,
        clean_text(raw.get("productID") or raw.get("id")),
        clean_text(raw.get("name")),
        clean_text(raw.get("isp")),
        extract_shipping_limit(raw, sections),
        extract_discount_period(raw, sections),
        money_with_unit(raw.get("nowPrice"), raw.get("priceUnitStr")),
        money_with_unit(raw.get("oldPrice"), raw.get("priceUnitStr")),
        extract_attribution(raw, sections),
        age,
        extract_total_traffic(raw),
        clean_text(raw.get("tyLiuliang")),
        clean_text(raw.get("dxLiuliang")),
        call_minutes,
        extract_payment_date(sections),
        product.detail.product_package or clean_text(raw.get("taocan")),
        clean_text(sections.get("优惠详情")),
        clean_text(sections.get("合约期")),
        clean_text(sections.get("快递方式")),
        clean_text(sections.get("激活方式")),
        clean_text(sections.get("充值链接")),
        clean_text(raw.get("isSelectNum")),
        clean_text(raw.get("isPhotos")),
        join_unique(raw.get("keywords") or [], sep=", "),
        sku_options,
        clean_text(raw.get("sales")),
        product.detail.detail_url or clean_text(raw.get("shareUrl")),
        clean_text(raw.get("path")),
        join_unique(notes),
    ]


def write_products_excel(
    products: Iterable[ProductRecord],
    output_path: Path,
    source_url: str,
    shop_name: str = "",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "流量卡产品"
    sheet.append(HEADERS)

    for index, product in enumerate(products, start=1):
        sheet.append(product_to_row(index, product))

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    widths = {
        "A": 8,
        "B": 12,
        "C": 42,
        "D": 10,
        "E": 32,
        "F": 34,
        "G": 16,
        "H": 16,
        "I": 20,
        "J": 16,
        "K": 30,
        "L": 14,
        "M": 14,
        "N": 14,
        "O": 45,
        "P": 32,
        "Q": 60,
        "R": 26,
        "S": 18,
        "T": 18,
        "U": 36,
        "V": 16,
        "W": 16,
        "X": 32,
        "Y": 36,
        "Z": 12,
        "AA": 48,
        "AB": 48,
        "AC": 36,
    }
    for column in range(1, len(HEADERS) + 1):
        letter = get_column_letter(column)
        sheet.column_dimensions[letter].width = widths.get(letter, 18)

    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    meta = workbook.create_sheet("解析信息")
    meta.append(["项目", "值"])
    meta.append(["店铺名称", shop_name])
    meta.append(["来源链接", source_url])
    meta.append(["生成时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    meta.append(["说明", "部分字段来自详情页文本规则提取；无法结构化判断时保留原文，便于人工复核。"])
    meta.column_dimensions["A"].width = 18
    meta.column_dimensions["B"].width = 90
    for row in meta.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for cell in meta[1]:
        cell.fill = header_fill
        cell.font = header_font

    workbook.save(output_path)
    return output_path

