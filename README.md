# Amazon Product Research Skill · 亚马逊选品与竞品分析

维护者：[kris](https://github.com/KrisWuli006) · [技能说明](SKILL.md) · [配套技能：电商主图与详情页](https://github.com/KrisWuli006/ecommerce-product-image-skill)

**决定一款商品值不值得做。** 给 Codex 一组 ASIN、同周期销售额或带标签的评论，核对竞品 Listing、搜索关键词和买家反馈。用本地脚本计算品牌集中度与评论提及率，生成选品报告。

Amazon product research for sellers: competitor listings, keyword research, review analysis and offline market reports.

**先跑一个例子：** [查看输入](cup-sample.json) · [查看报告](report.md) · [运行测试](#测试)。在仓库根目录运行，离线可用，无需 API Key。

[![License](https://img.shields.io/github/license/KrisWuli006/amazon-product-research-skill?logo=github)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](scripts/insights.py)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-4359E6)](SKILL.md)

## 五条研究主线

**一款随行杯，值不值得为清洗体验改模？** 先做拆洗对照测试，暂缓改模。20 条评论中有 8 条提到难清洗，但没有评论原文能说明问题出在哪个部位。

[单品拆解](#单品拆解) · [品类筛选](#品类筛选) · [搜索词研究](#搜索词研究) · [评论分析](#评论分析) · [产品机会](#产品机会) · [离线复算](#离线复算)

> 美国站虚构案例。品牌和评论数据可用[样本](cup-sample.json)复算。商品图为 AI 示意图，搜索词、成本和试验门槛为演示假设。

### 单品拆解

![商品页核对：样本只确认杯盖可拆卸，木纹不证明杯盖是实木](guide-listing.jpg)

**商品标题可以写什么？** 在[样本](cup-sample.json)的 `verified_facts` 里，只有「杯盖可拆卸」。标题可写「可拆盖随行杯」。要写「实木杯盖」，先向供应商索取这个型号的材质表。

拿到商品页后，先锁定站点、ASIN、颜色和容量，再逐条核对标题、五点描述与实物，避免把另一款的参数写进来。[单品核对清单](references/amazon-analyse.md)

### 品类筛选

![样本销售额 2 万美元，A、B、C 品牌分别占 40%、25%、15%，其他六家共占 20%](guide-mix.jpg)

**按商品排，还是按品牌排？** 12 个商品里，销售额最高的三款分别是 A 的 5,400 美元、B 的 4,100 美元和 A 的 2,600 美元。直接相加只得到 **60.5%**，而且 A 出现了两次。

先合并同品牌的商品，A、B、C 分别为 8,000、5,000、3,000 美元。前三品牌占样本销售额 **80%**。缺少全类目覆盖率和历史数据，暂时不能判断市场规模或增速。[查看九个品牌明细](report.md#品牌明细) · [品类筛选清单](references/category-selection.md)

### 搜索词研究

![travel mug 可作标题候选，for office 指办公场景，leakproof 需要防漏测试](guide-kw.jpg)

**搜索词能用来选镜头，也可能包含产品承诺。** 例如，看到 `travel mug for office`，可以安排一张办公桌使用图。看到 `leakproof travel mug`，先找防漏测试结果，不能仅凭杯盖能拧紧就写「防漏」。

换成自己的词表时，保留原词、来源和周期，分别记录自然搜索与广告表现。没有点击和订单数据时，只判断相关性，不推测转化率。[搜索词清单](references/keyword-research.md)

### 评论分析

![22 条记录去重后有 20 条评论。难清洗 8 条，杯盖难拧 5 条，杯身太宽 4 条，携带不便 3 条，颜色偏差 2 条](guide-voice.jpg)

**「难清洗」8 条，加上「杯盖难拧」5 条，是 13 条投诉吗？** 这两个标签只涉及 **8 条不同评论**。在[原始记录](cup-sample.json)中，`r01` 至 `r05` 同时带有两个标签，`r06` 至 `r08` 只提到难清洗。

去掉重复的 `r01` 和 `r02`，保留 12 条无标签评论，分母是 20。**8 ÷ 20 = 40%**，这是样本提及率。要判断是不是螺纹藏污，还得回查原文，分别检查杯口、螺纹和杯盖。[评论分析清单](references/review-analysis.md)

### 产品机会

![单件实收 25 美元、固定投入 600 美元。成本从 19 美元升至 21 美元时，保本量从 100 件升到 150 件](guide-cost.jpg)

**如果只能卖出 120 件，值得改模吗？** 假设改模固定投入 600 美元，每件实收 25 美元。把货品、运输、平台、广告和预期退货成本都计入单件变动成本：

| 单件变动成本 | 每件可用于回本 | 保本销量 | 售出 120 件后，扣除固定投入 |
| ---: | ---: | ---: | ---: |
| $19 | $6 | 100 件 | **+$120** |
| $20 | $5 | 120 件 | **$0** |
| $21 | $4 | 150 件 | **−$120** |

这组假设下，**每件 20 美元是保本成本上限**。先用样品做验证：让 10 人交替试洗新旧款，记录耗时和残留。至少 8 人洗得更快且残留不增加，再核对供应商报价与可售数量。若报价核算后每件成本为 21 美元，120 件订单仍不足以回本。[产品机会清单](references/product-research.md)

<details>
<summary>展开计算方法与五条研究命令</summary>

保本量 = 固定投入 ÷（单件实收 − 单件变动成本），结果向上取整。若单件实收不高于变动成本，增加销量也无法收回这笔固定投入。成本表是本文的手算示例。

以下命令分别显示核对清单，不会抓取亚马逊数据：

```sh
python3 scripts/insights.py --route amazon-analyse
python3 scripts/insights.py --route category-selection
python3 scripts/insights.py --route keyword-research
python3 scripts/insights.py --route review-analysis
python3 scripts/insights.py --route product-research
```

</details>

## 离线复算

[样本 JSON](cup-sample.json) · [完整报告](report.md) · [计算结果](summary.json) · [报告脚本](report.py)

在仓库根目录运行。第一条命令打印摘要，第二条生成品牌销售额图、评论主题图、Markdown 报告和 JSON 摘要。

```sh
python3 scripts/insights.py cup-sample.json
python3 report.py cup-sample.json my-report
```

输出目录 `my-report/` 已存在时脚本拒绝覆盖。换用自己的数据时，填写来源、周期、币种与商品。缺少品牌或销售额时，报告会列出缺失项，前三品牌份额返回 `null`；混用币种或重复 ASIN 会报错。

<details>
<summary>查看 9 个品牌的汇总与 5 个评论主题的分母</summary>

| 品牌 | 样本销售额（USD） | 占比 |
| --- | ---: | ---: |
| A | 8,000 | 40% |
| B | 5,000 | 25% |
| C | 3,000 | 15% |
| 其余六个品牌 | 4,000 | 20% |

| 主题 | 去重评论数 | 占 20 条评论的比例 |
| --- | ---: | ---: |
| 难清洗 | 8 | 40% |
| 杯盖难拧 | 5 | 25% |
| 杯身太宽 | 4 | 20% |
| 携带不便 | 3 | 15% |
| 颜色偏差 | 2 | 10% |

同一条评论可以涉及多个主题，因此各项占比相加可能超过 100%。[品牌图表](sales.svg) · [评论图表](reviews.svg)

</details>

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

把「难清洗」留在研究记录中。确认自家杯盖确实可拆卸后，才把「杯盖可拆卸」交给视觉技能，安排开盖特写和分离展示。 [查看随行杯九张案例图](https://github.com/KrisWuli006/ecommerce-product-image-skill)

## 安装

在 Codex 中使用，可将整个仓库克隆到同名技能目录。已安装旧版的用户请先备份旧目录，并将项目中固定的技能名更新为 `amazon-product-research-skill`，避免同时启用两个版本。

```sh
git clone https://github.com/KrisWuli006/amazon-product-research-skill.git "$HOME/.codex/skills/amazon-product-research-skill"
```

离线示例使用 Python 3.9+，无需 API Key。保持 `SKILL.md`、`references/` 与 `scripts/` 的相对位置不变。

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

本项目采用 [MIT License](LICENSE)。
