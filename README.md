# CDS Hazard-Rate Curve Bootstrapper & Pricing Engine (`cds-hazard-curve-bootstrapper`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** credit derivatives desk engine bootstrapping piecewise-constant **hazard rates ($\lambda_i$)** and risk-neutral **survival curves ($S(t)$)** from market CDS par spreads (`1Y`–`10Y`), computing **Protection Leg PV, Premium Leg RPV01, Upfront MTM, and CS01**.  
> 零依赖纯 Python 信用违约互换（CDS）定价与违约强度曲线引导引擎：从市场平价利差反推分段常值违约强度 $\lambda_i$ 与生存概率曲线 $S(t)$，精确计算保护腿现值、风险年金 RPV01、盯市价值与 CS01。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/cds-hazard-curve-bootstrapper.git
cd cds-hazard-curve-bootstrapper
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m cds_bootstrap --report docs/sample_cds_report.html
open docs/sample_cds_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
