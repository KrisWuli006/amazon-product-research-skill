# amazon-market-insights · 亚马逊选品与竞品洞察

维护者：[kris](https://github.com/KrisWuli006) · [技能说明](SKILL.md) · [上游与改动](SOURCES.md) · [配套技能：商品视觉设计](https://github.com/KrisWuli006/commerce-visual-studio)

**从 ASIN、品类或搜索词出发，核对竞品页面和评论，给出有证据的选品判断。**

**先跑一个例子：** [查看输入](references/example.json) · [查看脚本](scripts/insights.py) · [运行测试](#测试)。在仓库根目录运行，离线可用，无需 API Key。

[![License](https://img.shields.io/github/license/KrisWuli006/amazon-market-insights?logo=github)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](scripts/insights.py)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-4359E6)](SKILL.md)

![样本品牌销售额与评论去重结果](preview.png)

## 四个品牌，前三名占多少？

样本中四个品牌的销售额分别为 40、30、20、10 美元。前三名共 90 美元，占样本的 **90%**。同一条评论重复出现，最终只计 **1 条**。

```sh
python3 scripts/insights.py references/example.json
```

<details>
<summary><strong>展开查看样例输出</strong></summary>

```json
{
  "sample_cr3_pct": 90.0,
  "unique_reviews": 1,
  "topic_counts": {
    "难清洗": 1
  },
  "handoff": {
    "verified_facts": [
      "杯盖可拆卸"
    ],
    "research_hypotheses": [
      "难清洗"
    ]
  }
}
```

</details>

这里算的是样本份额，不是整个品类的市场份额。缺少品牌或销售额时，脚本返回 `null`，不补猜测值。

## 两个技能怎么配合

把自有商品已核实的属性交给视觉技能。竞品的「难清洗」只是一条研究线索，不是自家杯子的卖点。 [查看商品视觉设计](https://github.com/KrisWuli006/commerce-visual-studio)

## 安装

把本目录复制到宿主的技能目录（例如 `~/.codex/skills/amazon-market-insights`）并在项目索引中登记。目录自带 SKILL.md、references/ 与 scripts/，无需安装服务或联网。

## 五条研究主线

| 任务 | 流程 | 操作清单 |
| --- | --- | --- |
| 单品拆解 | amazon-analyse | [查看清单](references/amazon-analyse.md) |
| 品类筛选 | category-selection | [查看清单](references/category-selection.md) |
| 搜索词 | keyword-research | [查看清单](references/keyword-research.md) |
| 评论分析 | review-analysis | [查看清单](references/review-analysis.md) |
| 产品机会 | product-research | [查看清单](references/product-research.md) |

例如，先看评论分析的检查清单：

```sh
python3 scripts/insights.py --route review-analysis
```

## 输入和输出

输入字段：`site`、`period`、`source`、`currency`（三位币种代码）、`products`（`asin`/`brand`/`sales`，可带行级 `currency` 与 `period`）、`reviews`（`id`/`topics`）、`verified_facts`（仅填写已核实的自有商品属性）。示例为虚构数据。

- `sample_cr3_pct`：样本内前三品牌销售额份额；缺品牌、缺销售额或总额为零时为 `null`。品牌去空白后忽略大小写聚合，不合并别名；同额按品牌名排序；Decimal `ROUND_HALF_UP` 到两位小数。跨品牌比较须同币种、同周期，行级显式冲突会报错。
- `missing_sales_or_brand`：对象数组，逐项列出 `asin` 与 `missing` 字段。
- `topic_counts`：按计数降序、同数按名称排序；同一评论同一主题只计一次；同一评论标签冲突报错。
- `warnings`：`verified_facts` 与评论主题重叠的条目，须独立核实。
- `handoff`：`verified_facts` 与 `research_hypotheses`。交给视觉技能时只把 `verified_facts` 传入画面；竞品痛点仅作构图假设。

## 测试

```sh
python3 -B test_insights.py
```

## 许可

本项目采用 [MIT License](LICENSE)。参考 [liangdabiao/amazon-sorftime-research-MCP-skill](https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill) 的工作流，具体版本与实现差异见 [SOURCES.md](SOURCES.md)。
