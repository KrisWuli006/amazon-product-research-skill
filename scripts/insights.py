"""Offline evidence summary and five-route reference selector."""
import json
import re
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ROUTES = ("amazon-analyse", "category-selection", "keyword-research",
          "review-analysis", "product-research")


def required(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("缺少非空文本")
    return value.strip()


def is_blank(value):
    return value is None or isinstance(value, str) and not value.strip()


def select_route(route):
    if route not in ROUTES:
        raise ValueError("未知研究流程，可选：" + "/".join(ROUTES))
    return Path(__file__).resolve().parents[1] / "references" / (route + ".md")


def sales_amount(value, asin):
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f"{asin} 的 sales 不是有效数字") from None
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{asin} 的 sales 须为非负有限数")
    return amount


def summarize(data):
    site = required(data["site"]).upper()
    period = required(data["period"])
    source = required(data["source"])
    rows = data.get("products", [])
    reviews = data.get("reviews", [])
    facts = data.get("verified_facts", [])
    if not all(isinstance(x, list) for x in (rows, reviews, facts)):
        raise ValueError("商品、评论、已核实属性必须是数组")
    currency = required(data.get("currency")).upper() if rows or "currency" in data else None
    if currency and not re.fullmatch("[A-Z]{3}", currency):
        raise ValueError("currency 须为三位币种代码")
    brands = Counter()
    seen = set()
    missing = []
    for row in rows:
        asin = required(row["asin"]).upper()
        if not re.fullmatch("[A-Z0-9]{10}", asin) or asin in seen:
            raise ValueError(f"ASIN 无效或重复：{asin}")
        seen.add(asin)
        if required(row.get("currency", currency)).upper() != currency:
            raise ValueError(f"{asin} 币种与样本不一致")
        if required(row.get("period", period)) != period:
            raise ValueError(f"{asin} 周期与样本不一致")
        absent = [k for k in ("brand", "sales") if is_blank(row.get(k))]
        amount = None if "sales" in absent else sales_amount(row["sales"], asin)
        brand = None if "brand" in absent else required(row["brand"]).casefold()
        if absent:
            missing.append({"asin": asin, "missing": absent})
            continue
        brands[brand] += amount
    total = sum(brands.values())
    cr3 = None
    if rows and not missing and total:
        ranked = sorted(brands.items(), key=lambda pair: (-pair[1], pair[0]))
        share = sum(v for _, v in ranked[:3]) * 100 / total
        cr3 = float(share.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    ids = {}
    topics = Counter()
    for row in reviews:
        key = required(row["id"])
        tags = row["topics"]
        if not isinstance(tags, list):
            raise ValueError("topics 必须是数组")
        labels = {required(t) for t in tags}
        if key in ids:
            if ids[key] != labels:
                raise ValueError(f"同一评论的标签冲突：{key}")
            continue
        ids[key] = labels
        topics.update(sorted(labels))
    counts = dict(sorted(topics.items(), key=lambda pair: (-pair[1], pair[0])))
    verified = list(dict.fromkeys(required(f) for f in facts))
    overlap = [f for f in verified if f in counts]
    result = {"site": site, "period": period, "source": source, "currency": currency,
              "sample_size": len(rows), "missing_sales_or_brand": missing,
              "sample_cr3_pct": cr3, "unique_reviews": len(ids), "topic_counts": counts,
              "warnings": ["属性与评论主题重叠，须独立核实：" + f for f in overlap],
              "handoff": {"verified_facts": verified, "research_hypotheses": list(counts)}}
    if "route" in data:
        reference = select_route(data["route"])
        result["workflow"] = "references/" + reference.name
    return result


if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "--route":
            print(select_route(sys.argv[2]).read_text("utf-8"))
        elif len(sys.argv) == 2:
            data = json.loads(Path(sys.argv[1]).read_text("utf-8"), parse_float=Decimal)
            print(json.dumps(summarize(data), ensure_ascii=False, indent=2))
        else:
            raise ValueError("用法：insights.py 输入.json 或 insights.py --route 流程名")
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, ArithmeticError, OSError) as error:
        sys.exit(f"输入错误: {error}")
