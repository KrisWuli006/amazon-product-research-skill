# amazon-market-insights

亚马逊选品与竞品洞察技能：按 ASIN、品类或产品关键词分析竞品 Listing、搜索词与评论痛点，给出带数据来源的选品判断。只做商品图片时使用 commerce-visual-studio。

## 安装

把本目录复制到宿主的技能目录（例如 `~/.codex/skills/amazon-market-insights`）并在项目索引中登记。目录自带 SKILL.md、references/ 与 scripts/，无需安装服务或联网。

## 五条研究主线

| 任务 | 流程 | 参考文档 |
| --- | --- | --- |
| 单品拆解 | amazon-analyse | references/amazon-analyse.md |
| 品类筛选 | category-selection | references/category-selection.md |
| 搜索词 | keyword-research | references/keyword-research.md |
| 评论分析 | review-analysis | references/review-analysis.md |
| 产品机会 | product-research | references/product-research.md |

读取对应流程（示例）：

```sh
python3 scripts/insights.py --route review-analysis
```

## 离线工具

```sh
python3 scripts/insights.py references/example.json
```

输入字段：`site`、`period`、`source`、`currency`（三位币种代码）、`products`（`asin`/`brand`/`sales`，可带行级 `currency` 与 `period`）、`reviews`（`id`/`topics`）、`verified_facts`（仅填写已核实的自有商品属性）。示例为虚构数据。

- `sample_cr3_pct`：样本内前三品牌销售额份额；缺品牌、缺销售额或总额为零时为 `null`。品牌去空白后忽略大小写聚合，不合并别名；同额按品牌名排序；Decimal `ROUND_HALF_UP` 到两位小数。跨品牌比较须同币种、同周期，行级显式冲突会报错。
- `missing_sales_or_brand`：对象数组，逐项列出 `asin` 与 `missing` 字段。
- `topic_counts`：按计数降序、同数按名称排序；同一评论同一主题只计一次；同一评论标签冲突报错。
- `warnings`：`verified_facts` 与评论主题重叠的条目，须独立核实。
- `handoff`：`verified_facts` 与 `research_hypotheses`。交给 commerce-visual-studio 时只把 `verified_facts` 传入画面；竞品痛点仅作构图假设。

## 测试

```sh
python3 -B test_insights.py
```

## 许可

MIT，见 LICENSE。上游来源与固定版本见 [SOURCES.md](SOURCES.md) 与 references/sources.md。
