# amazon-market-insights · 亚马逊选品与竞品洞察

维护者：[kris](https://github.com/KrisWuli006) · [技能说明](SKILL.md) · [上游与改动](SOURCES.md) · [配套技能：商品视觉设计](https://github.com/KrisWuli006/commerce-visual-studio)

**从 ASIN、品类或搜索词出发，核对竞品页面和评论，给出有证据的选品判断。**

**先跑一个例子：** [查看输入](cup-sample.json) · [查看报告](report.md) · [运行测试](#测试)。在仓库根目录运行，离线可用，无需 API Key。

[![License](https://img.shields.io/github/license/KrisWuli006/amazon-market-insights?logo=github)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](scripts/insights.py)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-4359E6)](SKILL.md)

## 随行杯选品 · 从 12 个商品到一张详情图

**美国站虚构样本** · 9 个品牌 · 22 条评论记录 · 统一周期与币种 USD。

[原始样本](cup-sample.json) · [完整报告](report.md) · [计算结果](summary.json) · [报告脚本](report.py)

### 竞争有多集中？

![样本品牌销售额，前三名分别为 8000、5000、3000 美元](sales.svg)

| 品牌 | 样本销售额（USD） | 占比 |
| --- | ---: | ---: |
| A | 8,000 | 40% |
| B | 5,000 | 25% |
| C | 3,000 | 15% |
| 其余六个品牌 | 4,000 | 20% |

品牌 A 的两款商品分别贡献 5,400 和 2,600 美元。按品牌汇总后，前三名合计 16,000 美元，占样本总额 20,000 美元的 **80%**。图中展示前八名，完整报告列出全部九个。要判断是否进入这个品类，还需核对样本覆盖率、历史趋势和实际成本。

### 哪个问题值得先验证？

![评论主题，难清洗 8 条，杯盖难拧 5 条，杯身太宽 4 条，携带不便 3 条，颜色偏差 2 条](reviews.svg)

| 主题 | 去重评论数 | 占 20 条评论的比例 |
| --- | ---: | ---: |
| 难清洗 | 8 | 40% |
| 杯盖难拧 | 5 | 25% |
| 杯身太宽 | 4 | 20% |
| 携带不便 | 3 | 15% |
| 颜色偏差 | 2 | 10% |

`r01` 和 `r02` 各重复一次。去重后保留 20 条，包含 12 条无标签评论。每条评论可以有多个主题，所以各行比例相加超过 100%。样例使用预先标注的主题。实际调研时，先查原文，区分杯口、螺纹和密封圈的清洁问题。

### 离线复算

```sh
python3 report.py cup-sample.json my-report
python3 -B test_report.py
```

新目录 `my-report/` 包含两张 SVG、Markdown 报告和 JSON 摘要。目录已存在时拒绝覆盖。换成自己的数据时，复制样本并填写来源、周期、币种与商品。删掉一个销售额再运行，报告会列出缺失项并停止计算前三名份额。混用币种或重复 ASIN 会报错。

<details>
<summary>四品牌小样本与去重示例</summary>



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

</details>

## 两个技能怎么配合

把「难清洗」留在研究记录中。确认自家杯盖确实可拆卸后，才把「杯盖可拆卸」交给视觉技能，安排开盖特写和分离展示。 [查看随行杯九张案例图](https://github.com/KrisWuli006/commerce-visual-studio)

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
python3 -B test_report.py
```

## 许可

本项目采用 [MIT License](LICENSE)。参考 [liangdabiao/amazon-sorftime-research-MCP-skill](https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill) 的工作流，具体版本与实现差异见 [SOURCES.md](SOURCES.md)。
