from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from .client import TrafficCardClient, redbook_from_html, shop_name_from_html
from .excel import write_products_excel


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="解析号卡店铺流量卡信息并导出 Excel")
    parser.add_argument("--url", help="店铺链接，例如 https://haokawx.lot-ml.com/ProductEn/Index/xxxx")
    parser.add_argument("--output", help="输出 Excel 文件路径，默认写入 output 目录")
    parser.add_argument("--limit", type=int, default=0, help="仅解析前 N 个商品，调试用")
    parser.add_argument("--skip-detail", action="store_true", help="只解析列表接口，不抓取详情页")
    parser.add_argument("--workers", type=int, default=6, help="详情页并发数，默认 6")
    return parser


def prompt_url() -> str:
    print("请输入要解析的店铺链接，然后回车。")
    print("示例：https://haokawx.lot-ml.com/ProductEn/Index/6193264caacec90b")
    return input("链接：").strip()


def default_output_path(shop_id: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if getattr(sys, "frozen", False):
        desktop = Path.home() / "Desktop"
        base_dir = desktop if desktop.exists() else Path.home()
        return base_dir / "TrafficCardExports" / f"traffic_cards_{shop_id}_{stamp}.xlsx"
    return Path("output") / f"traffic_cards_{shop_id}_{stamp}.xlsx"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    url = (args.url or "").strip() or prompt_url()
    try:
        client = TrafficCardClient(url)
        print("正在读取店铺首页...")
        html = client.fetch_shop_page()
        shop_name = shop_name_from_html(html)
        redbook = redbook_from_html(html)

        print(f"正在读取商品列表：店铺ID {client.shop_id}")
        products = client.fetch_products(redbook=redbook)
        if args.limit and args.limit > 0:
            products = products[: args.limit]
        print(f"列表商品数：{len(products)}")

        if not args.skip_detail:
            print(f"正在解析详情页，并发数：{args.workers}")
            products = client.enrich_details(products, workers=args.workers)
        else:
            print("已按参数跳过详情页解析。")

        output_path = Path(args.output) if args.output else default_output_path(client.shop_id)
        output_path = write_products_excel(products, output_path, source_url=url, shop_name=shop_name)
        print(f"解析完成：{len(products)} 条")
        print(f"Excel 已生成：{output_path.resolve()}")
        return 0
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except Exception as exc:  # noqa: BLE001 - CLI should show a clear terminal error.
        print(f"解析失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
