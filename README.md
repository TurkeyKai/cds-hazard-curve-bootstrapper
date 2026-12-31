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
PYTHONPATH=src python3 -m cds_bootstrap --lm-studio --report docs/sample_cds_report.html
open docs/sample_cds_report.html
```

---

## Step-by-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Bootstrap Piecewise-Constant Hazard Rates (`bootstrap_hazard_curve`) (自举分段常值违约强度 $\lambda_i$)**  
   Sequentially solve each maturity pillar (`1Y`–`10Y`) via bisection so the Protection Leg PV equals the Premium Leg PV for every quoted market CDS par spread.
2. **Step 2 — Check the Credit Triangle Intuition (理解信用三角近似)**  
   For a flat spread $s$ and recovery rate $R$, hazard rate $\lambda \approx s / (1 - R)$ and survival probability decays as $S(t) = e^{-\int_0^t \lambda(u)\,du}$.
3. **Step 3 — Value Running-Coupon MTM & CS01 (`price_cds`) (计算标准票息盯市价值与 CS01)**  
   Standard North American IG CDS trade at a fixed 100 bps coupon; when par spread exceeds 100 bps, the protection buyer pays an upfront MTM fee.
4. **Step 4 — Local LM Studio Credit & JTD Brief (`--lm-studio`) (本地 LM Studio 信用衍生品与违约跳变简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for a concise CS01 & Jump-to-Default desk brief, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
