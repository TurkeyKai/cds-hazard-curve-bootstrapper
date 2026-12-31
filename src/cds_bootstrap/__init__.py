"""Credit Default Swap (CDS) Hazard-Rate Curve Bootstrapper & Pricing Engine."""

from .engine import (
    CDSQuote,
    CDSValuation,
    HazardCurve,
    bootstrap_hazard_curve,
    demo_cds_quotes,
    price_cds,
)
from .lm_studio import CDSDeskMemo, generate_cds_desk_memo
from .report import generate_html_report

__all__ = [
    "CDSQuote",
    "HazardCurve",
    "CDSValuation",
    "bootstrap_hazard_curve",
    "price_cds",
    "demo_cds_quotes",
    "CDSDeskMemo",
    "generate_cds_desk_memo",
    "generate_html_report",
]
