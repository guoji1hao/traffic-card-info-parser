from __future__ import annotations

import re
from html import unescape
from typing import Iterable

from bs4 import BeautifulSoup


PROVINCES_AND_MUNICIPALITIES = [
    "北京",
    "天津",
    "河北",
    "山西",
    "内蒙古",
    "辽宁",
    "吉林",
    "黑龙江",
    "上海",
    "江苏",
    "浙江",
    "安徽",
    "福建",
    "江西",
    "山东",
    "河南",
    "湖北",
    "湖南",
    "广东",
    "广西",
    "海南",
    "重庆",
    "四川",
    "贵州",
    "云南",
    "西藏",
    "陕西",
    "甘肃",
    "青海",
    "宁夏",
    "新疆",
]

MAJOR_CITY_HINTS = [
    "广州",
    "深圳",
    "东莞",
    "佛山",
    "珠海",
    "湛江",
    "上海",
    "北京",
    "天津",
    "重庆",
    "杭州",
    "宁波",
    "温州",
    "南京",
    "苏州",
    "无锡",
    "成都",
    "武汉",
    "长沙",
    "西安",
    "郑州",
    "济南",
    "青岛",
    "沈阳",
    "大连",
    "哈尔滨",
    "长春",
    "南昌",
    "福州",
    "厦门",
    "南宁",
    "昆明",
    "贵阳",
    "拉萨",
    "兰州",
    "西宁",
    "银川",
    "乌鲁木齐",
]

AREA_HINTS = PROVINCES_AND_MUNICIPALITIES + MAJOR_CITY_HINTS


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = unescape(str(value))
    text = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", text)
    text = re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()
    return text


def join_unique(parts: Iterable[object], sep: str = "；") -> str:
    seen: set[str] = set()
    output: list[str] = []
    for part in parts:
        text = clean_text(part)
        if not text or text in seen:
            continue
        seen.add(text)
        output.append(text)
    return sep.join(output)


def parse_detail_html(html: str) -> tuple[dict[str, str], str, str]:
    soup = BeautifulSoup(html, "html.parser")
    sections: dict[str, str] = {}

    product_package = ""
    package_node = soup.select_one(".m .m-1")
    if package_node:
        product_package = clean_text(package_node.get_text(" ", strip=True))
        product_package = re.sub(r"^产品套餐[:：]\s*", "", product_package)

    base_package = ""
    base_node = soup.select_one(".m .m-2")
    if base_node:
        base_package = clean_text(base_node.get_text(" ", strip=True))

    for box in soup.select(".m-3, .m-4"):
        heading = box.select_one("h1 span")
        if not heading:
            continue
        title = clean_text(heading.get_text(" ", strip=True))
        body = box.select_one(".m-3-cen, .m-3-d, .m-3-c")
        if not title or not body:
            continue
        text = clean_text(body.get_text(" ", strip=True))
        if text:
            sections[title] = text
    return sections, product_package, base_package


def extract_relevant_sentences(
    text: str,
    keywords: Iterable[str],
    limit: int = 3,
    max_length: int = 180,
) -> str:
    text = clean_text(text)
    if not text:
        return ""
    pieces = re.split(r"(?<=[。；;!?！？])|\n|(?<=\))\s*", text)
    selected: list[str] = []
    for piece in pieces:
        piece = clean_text(piece)
        if not piece:
            continue
        if any(keyword in piece for keyword in keywords):
            if len(piece) > max_length:
                piece = piece[: max_length - 1] + "..."
            selected.append(piece)
        if len(selected) >= limit:
            break
    if not selected and any(keyword in text for keyword in keywords):
        selected.append(text[:max_length])
    return join_unique(selected)


def extract_shipping_limit(raw: dict, sections: dict[str, str]) -> str:
    section_texts = []
    for key, value in sections.items():
        if any(flag in key for flag in ("发货", "收货", "配送", "禁发", "办理区域", "区域限制")):
            section_texts.append(f"{key}：{value}")

    keyword_texts: list[str] = []
    def looks_like_shipping_limit(part: str) -> bool:
        return any(flag in part for flag in ("仅发", "限发", "仅限", "全国发货", "禁区", "禁发", "配送", "上门", "三照发"))

    for item in raw.get("keywords") or []:
        if looks_like_shipping_limit(str(item)):
            keyword_texts.append(item)
    words = raw.get("words", "")
    if words:
        for part in re.split(r"[,，、;；]", str(words)):
            if looks_like_shipping_limit(part):
                keyword_texts.append(part)

    if section_texts:
        existing = " ".join(section_texts)
        keyword_texts = [item for item in keyword_texts if clean_text(item) not in existing]
    return join_unique(section_texts + keyword_texts) or clean_text(words)


def extract_attribution(raw: dict, sections: dict[str, str]) -> str:
    for key, value in sections.items():
        if "归属" in key:
            return clean_text(value)

    name = clean_text(raw.get("name"))
    title_matches = [hint for hint in AREA_HINTS if hint in name]
    if title_matches:
        return join_unique(title_matches)

    words = clean_text(raw.get("words"))
    matches = [hint for hint in AREA_HINTS if hint in words]
    return join_unique(matches)


def extract_discount_period(raw: dict, sections: dict[str, str]) -> str:
    snippets: list[str] = []
    short_text = join_unique([raw.get("name"), raw.get("taocan"), raw.get("words")], sep=" ")
    patterns = [
        r"\d+\s*[-~至]\s*\d+\s*个?月",
        r"\d+\s*个月",
        r"\d+\s*年",
        r"[一二两三四五六七八九十]+年",
        r"半年",
        r"一年",
        r"二年",
        r"两年",
        r"长期(?:有效|套餐)?",
        r"到期可续",
    ]
    for pattern in patterns:
        for match in re.findall(pattern, short_text):
            snippets.append(match)

    summary = extract_relevant_sentences(
        sections.get("优惠详情", ""),
        keywords=("综上", "优惠后", "优惠", "有效期", "到期", "长期", "首月", "次月", "个月", "年"),
        limit=2,
        max_length=160,
    )
    if summary:
        snippets.append(summary)
    if sections.get("合约期"):
        snippets.append(f"合约期：{sections['合约期']}")
    return join_unique(snippets)


def extract_payment_date(sections: dict[str, str]) -> str:
    text = join_unique(
        [
            sections.get("优惠详情"),
            sections.get("充值链接"),
            sections.get("产品说明"),
            sections.get("注意事项"),
        ],
        sep=" ",
    )
    return extract_relevant_sentences(
        text,
        keywords=("缴费", "扣费", "月租", "充值", "首充", "首月", "次月", "月底", "月初", "按天"),
        limit=4,
        max_length=170,
    )


def extract_total_traffic(raw: dict) -> str:
    ty = clean_text(raw.get("tyLiuliang"))
    dx = clean_text(raw.get("dxLiuliang"))
    pieces = []
    total = 0.0
    for value, label in ((ty, "通用"), (dx, "定向")):
        if value:
            try:
                numeric = float(value)
            except ValueError:
                numeric = 0
            if numeric:
                total += numeric
                pieces.append(f"{label}{value}G")
    if total and pieces:
        total_text = str(int(total)) if total.is_integer() else str(total)
        return f"{total_text}G（{' + '.join(pieces)}）"
    return clean_text(raw.get("taocan"))


def money_with_unit(value: object, unit: object = "") -> str:
    value_text = clean_text(value)
    if not value_text:
        return ""
    unit_text = clean_text(unit)
    if unit_text:
        return f"{value_text}元/{unit_text}"
    return f"{value_text}元"
