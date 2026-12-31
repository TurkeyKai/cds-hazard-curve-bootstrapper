"""CLI for CDS Hazard-Rate Curve Bootstrapper."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import bootstrap_hazard_curve, demo_cds_quotes, price_cds
from .lm_studio import generate_cds_desk_memo
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="CDS Hazard-Rate Curve Bootstrapper & RPV01/CS01 Pricer")
    parser.add_argument("--recovery", type=float, default=0.40)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--lm-studio", action="store_true", help="Generate CDS credit desk memo via local LM Studio")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    quotes = demo_cds_quotes()
    curve = bootstrap_hazard_curve(quotes, recovery_rate=args.recovery)
    val5y = price_cds(curve, maturity=5.0, coupon_bps=100.0)
    print(f"=== CDS Hazard-Rate Curve Bootstrapper (Recovery={args.recovery*100:.0f}%) ===")
    for m, lam in zip(curve.maturities, curve.hazard_rates):
        print(f"  {m:4.1f}Y | Hazard={lam*100:6.3f}% | Survival={curve.survival_prob(m)*100:6.2f}% | CumPD={(1-curve.survival_prob(m))*100:5.2f}%")
    print(f"  5Y CDS (100bp cpn, $1M): Par={val5y.par_spread_bps:.2f}bps | RPV01={val5y.rpv01:.4f} | MTM=${val5y.mtm_buyer_per_1m:,.2f} | CS01=${val5y.cs01_per_1m:,.2f}")
    if args.lm_studio:
        memo = generate_cds_desk_memo(curve, val5y, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report is not None:
        generate_html_report(curve, val5y, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
