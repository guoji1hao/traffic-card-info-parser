from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace
from urllib.parse import urljoin, urlparse, parse_qs

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .extractors import clean_text, parse_detail_html
from .models import DetailInfo, ProductRecord


class TrafficCardClient:
    def __init__(self, shop_url: str, timeout: float = 25.0) -> None:
        self.shop_url = shop_url.strip()
        if not self.shop_url:
            raise ValueError("链接不能为空")
        parsed = urlparse(self.shop_url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError("请输入完整链接，例如 https://example.com/ProductEn/Index/xxxx")
        self.base_url = f"{parsed.scheme}://{parsed.netloc}"
        self.shop_id = self._extract_shop_id(self.shop_url)
        self.timeout = timeout
        self.session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            connect=3,
            read=3,
            backoff_factor=0.6,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(["GET", "POST"]),
        )
        adapter = HTTPAdapter(max_retries=retry, pool_connections=20, pool_maxsize=20)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0 Safari/537.36"
                ),
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.6",
            }
        )
        return session

    @staticmethod
    def _extract_shop_id(url: str) -> str:
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        if query.get("userid"):
            return query["userid"][0]
        parts = [part for part in parsed.path.strip("/").split("/") if part]
        if not parts:
            raise ValueError("无法从链接中识别店铺ID")
        return parts[-1]

    def fetch_shop_page(self) -> str:
        response = self.session.get(self.shop_url, timeout=self.timeout)
        response.raise_for_status()
        response.encoding = response.encoding or "utf-8"
        return response.text

    def fetch_products(
        self,
        title: str = "",
        price_time: str = "优惠时间",
        traffic: str = "可用流量",
        call_minutes: str = "通话时长",
        province: str = "全部",
        city: str = "全部",
        redbook: str = "",
    ) -> list[ProductRecord]:
        endpoint = urljoin(self.base_url, f"/ProductEn/Index2/{self.shop_id}")
        response = self.session.post(
            endpoint,
            data={
                "title": title,
                "PriceTime": price_time,
                "LiuLiang": traffic,
                "Tonghua": call_minutes,
                "Province": province,
                "City": city,
                "redbook": redbook,
            },
            headers={
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.shop_url,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(payload.get("message") or "商品列表接口返回异常")
        products = payload.get("data") or []
        return [ProductRecord(raw=item) for item in products]

    def fetch_detail(self, product: ProductRecord) -> ProductRecord:
        raw = product.raw
        detail_url = clean_text(raw.get("shareUrl")) or urljoin(self.base_url, clean_text(raw.get("tuiPath")))
        if not detail_url:
            return replace(product, detail=DetailInfo(fetch_error="缺少详情链接"))
        if detail_url.startswith("/"):
            detail_url = urljoin(self.base_url, detail_url)
        try:
            response = self.session.get(detail_url, timeout=self.timeout)
            response.raise_for_status()
            response.encoding = response.encoding or "utf-8"
            sections, product_package, base_package = parse_detail_html(response.text)
            detail = DetailInfo(
                sections=sections,
                product_package=product_package,
                base_package=base_package,
                detail_url=detail_url,
            )
            sku_options = self.fetch_sku_options(raw) if int(raw.get("isKuanSku") or 0) == 1 else []
            return replace(product, detail=detail, sku_options=sku_options)
        except Exception as exc:  # noqa: BLE001 - keep scraping resilient.
            return replace(product, detail=DetailInfo(detail_url=detail_url, fetch_error=str(exc)))

    def fetch_sku_options(self, raw: dict) -> list[dict]:
        detail_url = clean_text(raw.get("shareUrl"))
        product_hash = ""
        if detail_url:
            product_hash = parse_qs(urlparse(detail_url).query).get("pudID", [""])[0]
        product_id = product_hash or clean_text(raw.get("productID"))
        endpoint = urljoin(self.base_url, "/H5OrderEn/ProBatchList")
        response = self.session.post(
            endpoint,
            data={"ProductID": product_id, "UserID": self.shop_id},
            headers={"X-Requested-With": "XMLHttpRequest", "Referer": detail_url or self.shop_url},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            return []
        return payload.get("data") or []

    def enrich_details(self, products: list[ProductRecord], workers: int = 6) -> list[ProductRecord]:
        if not products:
            return []
        workers = max(1, min(workers, 12))
        enriched: list[ProductRecord | None] = [None] * len(products)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_map = {executor.submit(self.fetch_detail, product): idx for idx, product in enumerate(products)}
            for future in as_completed(future_map):
                idx = future_map[future]
                enriched[idx] = future.result()
        return [item for item in enriched if item is not None]


def shop_name_from_html(html: str) -> str:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", html, flags=re.S | re.I)
    if not match:
        return ""
    text = re.sub(r"<[^>]+>", "", match.group(1))
    return clean_text(text)

def redbook_from_html(html: str) -> str:
    match = re.search(r"var\s+redbook\s*=\s*['\"]([^'\"]*)['\"]", html)
    return match.group(1) if match else ""

