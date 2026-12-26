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

**从你手里的资料开始。** 只有一个商品页就做单品拆解。有一组同周期销售数据就看品类。拿到词表或评论，分别研究搜索意图和使用问题。准备打样时，再把需求和成本放在一起算。

| 你想回答的问题 | 需要准备 | 操作清单 |
| --- | --- | --- |
| [这款杯子有哪些承诺能核实？](#单品拆解) | ASIN、变体、页面快照 | [amazon-analyse](references/amazon-analyse.md) |
| [这个品类的销售集中在哪些品牌？](#品类筛选) | 取样规则、品牌、销售额、周期、币种 | [category-selection](references/category-selection.md) |
| [买家用什么词找这款杯子？](#搜索词研究) | 原始词表、来源、商品属性 | [keyword-research](references/keyword-research.md) |
| [买家提到的清洗问题出在哪里？](#评论分析) | 评论 ID、正文、星级、变体 | [review-analysis](references/review-analysis.md) |
| [是否值得打样？](#产品机会) | 需求证据、报价、预算、最低利润要求 | [product-research](references/product-research.md) |

以下五个例子沿用同一款随行杯。四张图来自[配套视觉项目](https://github.com/KrisWuli006/commerce-visual-studio)，品类对比图为本页新增。均为 AI 案例，点击可放大。销售额和评论计数来自[虚构样本](cup-sample.json)，搜索词、文案与成本另作演示。每条命令在仓库根目录运行，`--route` 打开核对清单，分析示例展示如何填写结论。

### 单品拆解

| 商品外观 | 检查一条承诺 |
| :---: | :--- |
| <a href="listing.png"><img src="listing.png" width="220" alt="奶白色直筒杯与浅木纹盖圈"></a> | **输入**　记录站点、采集日期、ASIN 和颜色规格。保存标题、主图、五点描述和详情页，确认评论对应同一变体。<br><br>**操作**　逐条对照文案与图片。把能看见的结构、需要规格表确认的材料和需要实测的性能分别登记。<br><br>**示例结果**　假设标题写「木质杯盖」。图中只能看到木纹，材质待核实。若页面写「杯盖可拆卸」，补一张杯盖与杯身分开的照片，并用实物确认拆装方式。 |

```sh
python3 scripts/insights.py --route amazon-analyse
```

### 品类筛选

| 三款随行杯 | 先确定哪些商品可比 |
| :---: | :--- |
| <a href="category.png"><img src="category.png" width="220" alt="三种不同造型的随行杯"></a> | **输入**　限定美国站、同一月份、美元销售额。图中三款杯子可按用途初筛，再核对容量和价格带。记录纳入条件，排除替换杯盖等配件。<br><br>**操作**　按品牌汇总各个商品的销售额，确认每个 ASIN 只出现一次。计算前三品牌总额占样本总额的比例。<br><br>**示例结果**　12 个商品归入 9 个品牌，前三名占 80%。缺少上期数据和成本，先补历史销量及报价。删去任一销售额后，脚本会列出缺失项，份额返回 `null`。 |

```sh
python3 scripts/insights.py --route category-selection
python3 report.py cup-sample.json category-report
```

### 搜索词研究

| 办公场景 | 从原词判断买家意图 |
| :---: | :--- |
| <a href="keywords.png"><img src="keywords.png" width="220" alt="书桌旁的随行杯"></a> | **输入**　保存原词、站点、时间和来源。把自然搜索与广告词分开，保留会改变含义的规格词。<br><br>**操作**　统一大小写与多余空格，按用途、属性和意图标注。逐词核对商品资料。<br><br>**示例结果**　`travel mug` 是品类词，`travel mug for office` 可用于办公场景。`leakproof travel mug` 涉及防漏性能，缺测试结果时暂不采用。没有搜索量和转化数据时只按相关性排序。 |

```sh
python3 scripts/insights.py --route keyword-research
```

### 评论分析

| 开盖动作 | 从标签回查原文 |
| :---: | :--- |
| <a href="reviews.png"><img src="reviews.png" width="220" alt="手指旋开杯盖，露出杯口"></a> | **输入**　按变体记录评论 ID、正文和星级。样例只含 ID 和预设标签，适合复算计数。<br><br>**操作**　重复 ID 只算一次，同一条评论可有多个主题。遇到标签冲突时回查原文。<br><br>**示例结果**　22 条记录去重后剩 20 条，8 条提到难清洗，占 40%。样例缺原文，具体部位未知。拿到实物后分别记录清洗杯口、螺纹和杯盖所需的时间，核对是否有残留。 |

```sh
python3 scripts/insights.py --route review-analysis
python3 scripts/insights.py cup-sample.json
```

### 产品机会

| 外出场景 | 给打样设一个停止条件 |
| :---: | :--- |
| <a href="opportunity.png"><img src="opportunity.png" width="220" alt="帆布包旁的随行杯"></a> | **输入**　收集目标用户的使用场景、同类产品的解决办法、供应商报价和预算。<br><br>**操作**　假设每件实收 25 美元，货品、运费、平台、广告和预期退货成本合计 19 美元。每件剩 6 美元，固定投入 600 美元时需售出 100 件才能保本。成本升至 21 美元时需售出 150 件。<br><br>**示例决策**　先做小样，验证拆盖后是否更省清洗时间。请 10 人分别清洗旧款和新款，记录耗时与残留。若少于 8 人用新款清洗更快，或新款残留增加，暂停扩量。通过后再核对订单量能否覆盖固定投入。 |

```sh
python3 scripts/insights.py --route product-research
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
