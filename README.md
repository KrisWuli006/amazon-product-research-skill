# amazon-market-insights · 亚马逊选品与竞品洞察

维护者：[kris](https://github.com/KrisWuli006) · [技能说明](SKILL.md) · [上游与改动](SOURCES.md) · [配套技能：商品视觉设计](https://github.com/KrisWuli006/commerce-visual-studio)

**从 ASIN、品类或搜索词出发，核对竞品页面和评论，给出有证据的选品判断。**

**先跑一个例子：** [查看输入](references/example.json) · [查看脚本](scripts/insights.py) · [运行测试](#测试)。在仓库根目录运行，离线可用，无需 API Key。

[![License](https://img.shields.io/github/license/KrisWuli006/amazon-market-insights?logo=github)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](scripts/insights.py)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-4359E6)](SKILL.md)

## 选品案例 · 一只随行杯的竞品分析

> **样本前三品牌占 90%**。同一条评论出现两次，去重后只算一条。以下使用[虚构样本](references/example.json)，不代表真实市场份额。

### 01 · 四个品牌，前三名占多少？

| 品牌 | 销售额（USD） | 样本占比 | 销售额对比 |
| :--- | ---: | ---: | :--- |
| A | 40 | 40% | ████████ |
| B | 30 | 30% | ██████ |
| C | 20 | 20% | ████ |
| D | 10 | 10% | ██ |
| **前三名合计** | **90** | **90%** | A + B + C |

每个 █ 代表 5 美元。样本总额 100 美元。**这组数据能说明样本集中，不能单独证明品类值得进入。** 下一步要核对样本覆盖率和实际成本。

### 02 · 两条记录，为什么只算一条？

| 原始记录 | 评论 ID | 标签 | 计入次数 |
| :--- | :--- | :--- | ---: |
| 第 1 条 | `r1` | 难清洗、难清洗 | 1 |
| 第 2 条 | `r1` | 难清洗 | 0 |

重复标签和重复评论都不增加计数。这里的「难清洗」只是一条待验证线索，不是退货率。

### 03 · 缺一项数据，还能算吗？

| 输入 | 前三品牌份额 | 处理结果 |
| :--- | ---: | :--- |
| 四个品牌数据完整 | 90% | 计算样本份额 |
| 删除品牌 A 的销售额 | `null` | 标出缺失的 ASIN 和 `sales` 字段，不猜数值 |

[查看原版图表](preview.png) · [查看分析脚本](scripts/insights.py)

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

## 两个技能怎么配合

把「难清洗」留在研究记录中。确认自家杯盖确实可拆卸后，才把「杯盖可拆卸」交给视觉技能，安排开盖特写和分离展示。 [查看随行杯六张案例图](https://github.com/KrisWuli006/commerce-visual-studio)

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
