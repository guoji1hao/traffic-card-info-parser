from traffic_card_parser.extractors import (
    extract_attribution,
    extract_discount_period,
    extract_payment_date,
    extract_shipping_limit,
    extract_total_traffic,
    parse_detail_html,
)


def test_parse_detail_sections() -> None:
    html = """
    <div class="m">
      <div class="m-1">产品套餐：29元185G+100分钟</div>
      <div class="m-2"><p>原套餐39元/月</p></div>
      <div class="m-3"><h1><span>优惠详情</span></h1><div class="m-3-cen"><p>次月起48个月优惠。</p></div></div>
      <div class="m-4"><h1><span>办卡年龄</span></h1><div class="m-3-d">18-30周岁</div></div>
    </div>
    """
    sections, product_package, base_package = parse_detail_html(html)
    assert product_package == "29元185G+100分钟"
    assert "原套餐39元/月" in base_package
    assert sections["优惠详情"] == "次月起48个月优惠。"
    assert sections["办卡年龄"] == "18-30周岁"


def test_extract_shipping_and_attribution() -> None:
    raw = {
        "name": "广东联通专属卡【9元150G+100分钟】",
        "words": "下单无需三照,仅发广东",
        "keywords": ["下单无需三照", "仅发广东"],
    }
    assert extract_shipping_limit(raw, {}) == "仅发广东"
    assert extract_attribution(raw, {}) == "广东"


def test_extract_discount_and_payment() -> None:
    raw = {
        "name": "广东联通专属卡【9元150G+100分钟】",
        "taocan": "9元150G+100分钟",
        "words": "",
    }
    sections = {
        "优惠详情": "激活首月按天计费。次月起48个月内每月优惠10元，2-4个月9元，5-48个月29元。",
        "合约期": "12个月",
        "充值链接": "必须一次性充值100才可以参加活动",
    }
    discount = extract_discount_period(raw, sections)
    assert "48个月" in discount
    assert "合约期：12个月" in discount
    payment = extract_payment_date(sections)
    assert "首月" in payment
    assert "充值100" in payment


def test_extract_total_traffic() -> None:
    raw = {"tyLiuliang": "155", "dxLiuliang": "30", "taocan": "29元185G"}
    assert extract_total_traffic(raw) == "185G（通用155G + 定向30G）"
