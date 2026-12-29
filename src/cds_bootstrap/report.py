"""Warm editorial HTML + SVG report for CDS Hazard-Rate Curve Bootstrapper."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import CDSValuation, HazardCurve


def _survival_svg(curve: HazardCurve) -> str:
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 56, 24, 24, 40
    max_t = max(curve.maturities)
    pts = []
    for step in range(41):
        t = max_t * (step / 40.0)
        s = curve.survival_prob(t)
        x = pad_l + (t / max_t) * (w - pad_l - pad_r)
        y = pad_t + (1.0 - s) * (h - pad_t - pad_b)
        pts.append(f"{x:.1f},{y:.1f}")
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="#c2410c" stroke-width="2.8"/>'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Implied Risk-Neutral Survival Probability S(t) (0 to {max_t:.0f}Y)</text>'
        f'</svg>'
    )


def generate_html_report(curve: HazardCurve, val5y: CDSValuation, output_path: Optional[Path] = None) -> str:
    rows = "".join(
        f"<tr><td><strong>{m:.0f}Y</strong></td><td>{lam * 100:.3f}%</td><td>{curve.survival_prob(m) * 100:.2f}%</td><td>{(1.0 - curve.survival_prob(m)) * 100:.2f}%</td></tr>"
        for m, lam in zip(curve.maturities, curve.hazard_rates)
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>CDS Hazard Curve &amp; Pricing Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>CDS Hazard-Rate Curve &amp; Credit Derivatives Report</h1>
<div class="kpis">
  <div class="kpi"><div class="lbl">5Y Par Spread</div><div class="val">{val5y.par_spread_bps:.1f} bps</div></div>
  <div class="kpi"><div class="lbl">5Y RPV01</div><div class="val">{val5y.rpv01:.3f}</div></div>
  <div class="kpi"><div class="lbl">5Y MTM (100bp Cpn)</div><div class="val">${val5y.mtm_buyer_per_1m:,.0f}</div></div>
  <div class="kpi"><div class="lbl">CS01 ($1M Notional)</div><div class="val">${val5y.cs01_per_1m:,.0f}</div></div>
</div>
<h2>Bootstrapped Survival Curve S(t)</h2>
{_survival_svg(curve)}
<h2>Piecewise-Constant Hazard Pillars</h2>
<table><thead><tr><th>Tenor</th><th>Forward Hazard &lambda;</th><th>Survival S(T)</th><th>Cumulative PD</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
