"""Build two portable SVG charts and a Markdown report from a local sample."""
import argparse
import json
from collections import Counter
from decimal import Decimal
from html import escape
from pathlib import Path

from scripts.insights import summarize, is_blank, sales_amount
import re


def label(x, y, value, size=25, color="#162342", weight=500, end=False):
    anchor = "end" if end else "start"
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def rect(x, y, w, h, color, r=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def chart(title, subtitle, values, note, accent, unit):
    height = 230 + 66 * max(1, len(values))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img">',
             f'<title>{escape(title)}</title>', rect(0, 0, 1200, height, "#F3F6FF", 30),
             '<g font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif">',
             label(54, 68, title, 38, weight=700), label(54, 114, subtitle, 24, "#52617B")]
    peak = max((n for _, n in values), default=0)
    for i, (name, amount) in enumerate(values):
        y = 152 + i * 66
        parts.extend([label(54, y+27, re.sub(r'[\x00-\x1f\ud800-\udfff\ufffe\uffff]', ' ', name[:15]) + ("…" if len(name) > 15 else ""), 23),
                      rect(450, y, 485, 33, "#DFE6F5"),
                      rect(450, y, int(485 * amount / peak) if peak else 0, 33, accent),
                      label(1144, y+27, f"{amount:,} {unit}", 24, weight=700, end=True)])
    if not values:
        parts.append(label(54, 179, "暂无有效数据"))
    parts.extend([label(54, height-37, note, 22, "#52617B"), "</g></svg>"])
    return "\n".join(parts) + "\n"


def plain(value):
    # Keep user fields on one line and prevent Markdown links or HTML.
    text = re.sub(r'[\x00-\x1f\x7f\ud800-\udfff\ufffe\uffff]', ' ', value)
    return re.sub(r'([^\w\s])', lambda m: f'&#{ord(m[0])};', text)


def build(data):
    result = summarize(data)
    brands = Counter()
    for row in data.get("products", []):
        if not is_blank(row.get("brand")) and not is_blank(row.get("sales")):
            brands[row["brand"].strip().casefold()] += sales_amount(row["sales"], row["asin"])
    ranked = sorted(brands.items(), key=lambda x: (-x[1], x[0]))
    topics = list(result["topic_counts"].items())
    cr3 = result["sample_cr3_pct"]
    share = "不可计算" if cr3 is None else f"{cr3:.2f}%"
    n = result["unique_reviews"]
    context = " · ".join(plain(result[key]) for key in ("site", "period", "source"))
    summary = f'样本 {result["sample_size"]} 个商品 · 前三品牌份额 {share}'
    note = "缺失销售额或品牌，图中只列已知值。" if result["missing_sales_or_brand"] else "仅代表所选样本，不外推至整个市场。"
    if len(ranked) > 8:
        note += " 图示前八名，完整排名见明细。"
    sales = chart("品牌销售额", summary, ranked[:8], note, "#415AE8", result["currency"] or "")
    reviews = chart("评论主题", f"去重后 {n} 条评论 · 按主题计数（最多八项）", topics[:8],
                    "同一评论可涉及多个主题，主题计数之和可能超过评论总数。", "#138477", "条")
    report = ["# 选品报告", "", context, "", summary, "", "![品牌销售额](sales.svg)", "",
              "## 品牌明细", "", f"| 品牌 | 销售额（{result['currency'] or '未提供'}） |", "| --- | ---: |"]
    report.extend(f"| {plain(k)} | {v:,} |" for k,v in ranked)
    report += ["", note, "", "## 评论明细", "", "![评论主题](reviews.svg)", "",
               "| 主题 | 评论数 | 占去重评论比例 |", "| --- | ---: | ---: |"]
    report.extend(f"| {plain(k)} | {v} | {v/n:.1%} |" for k,v in topics)
    report += ["", "## 待核对", ""]
    report.extend(f"- {r['asin']} 缺少 {', '.join(r['missing'])}" for r in result["missing_sales_or_brand"])
    report.extend("- " + plain(w) for w in result["warnings"])
    report.extend(["- 补充样本覆盖率、实际成本与历史数据后，再判断是否值得进入。", ""])
    return {"sales.svg": sales, "reviews.svg": reviews, "report.md": "\n".join(report),
            "summary.json": json.dumps(result, ensure_ascii=False, indent=2) + "\n"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sample", type=Path)
    cli.add_argument("directory", type=Path, help="新建输出目录，避免覆盖旧报告")
    args = cli.parse_args()
    try:
        data = json.loads(args.sample.read_text("utf-8"), parse_float=Decimal)
        files = build(data)
        args.directory.mkdir()
        for name, content in files.items():
            (args.directory / name).write_text(content, encoding="utf-8")
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError, OSError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
