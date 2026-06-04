---
name: traffic-card-shop-parser
description: Maintain or extend this project's lot-ml/haokawx traffic-card shop parser. Use when changing the local parser, Excel export, Windows/macOS launchers, or extraction rules for ProductEn/Index and h5orderEn pages in this repository.
---

# Traffic Card Shop Parser

## Workflow

1. Treat `https://.../ProductEn/Index/{shop_id}` as the shop entry. The page shell loads products through `/js/productEn.js`, which posts to `/ProductEn/Index2/{shop_id}`.
2. Fetch the list with form fields `title`, `PriceTime`, `LiuLiang`, `Tonghua`, `Province`, `City`, and `redbook`. Use `全部`/default UI labels when doing an all-shop export.
3. Enrich each item through `shareUrl` (`/h5orderEn/index?pudID=...&userid=...`). Detail text lives in the hidden detail tab: `.m-3` and `.m-4` blocks, keyed by `h1 span`.
4. Keep structured fields traceable. Prefer list API fields for product name, ISP, price, traffic, call minutes, age, image, sales, and link. Use detail sections for shipping limits, discount terms, contract, activation, recharge, and remarks.
5. Always pass all cell text through `clean_text`; live pages can contain XML-illegal control characters that break XLSX writing.

## Validation

Run:

```bash
.venv/Scripts/python.exe -m pytest
.venv/Scripts/python.exe -m traffic_card_parser.cli --url "https://haokawx.lot-ml.com/ProductEn/Index/6193264caacec90b" --limit 3 --output output/sample_3.xlsx
```

For release checks, run a full export and read the workbook back with `openpyxl` to confirm row count, sheet names, and zero detail errors.

## Project Conventions

- Keep final workbooks under `output/`; do not commit generated files.
- Keep `run_windows.bat` and `run_mac.command` self-bootstrapping via `.venv` and `requirements.txt`.
- Add narrowly scoped tests for extraction-rule changes before running network-heavy checks.
