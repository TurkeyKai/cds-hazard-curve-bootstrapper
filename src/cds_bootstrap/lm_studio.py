"""Zero-dependency local LM Studio Credit Derivatives CDS Curve & JTD Desk Brief."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import CDSValuation, HazardCurve


@dataclass(frozen=True)
class CDSDeskMemo:
    """Structured Credit Derivatives CDS Desk memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(curve: HazardCurve, val: CDSValuation) -> str:
    s5 = curve.survival_prob(val.maturity)
    cum_pd = (1.0 - s5) * 100.0
    slope = "UPWARD-SLOPING (Normal IG Curve)" if curve.hazard_rates[-1] >= curve.hazard_rates[0] else "INVERTED (Near-Term Distress Signal)"
    jtd_1m = (1.0 - curve.recovery_rate) * 1_000_000.0 - val.mtm_buyer_per_1m
    return (
        f"Credit Derivatives CDS Desk Brief (Deterministic Offline Fallback) — {slope}\n"
        f"- Bootstrapped Hazard Curve (R={curve.recovery_rate:.0%}): 1Y Hazard={curve.hazard_rates[0]*100:.2f}%, "
        f"{val.maturity:.0f}Y Implied Cumulative PD={cum_pd:.2f}% (Survival={s5*100:.2f}%).\n"
        f"- {val.maturity:.0f}Y CDS Valuation (100bp Standard Coupon, $1M Buyer): Par={val.par_spread_bps:.1f} bps, "
        f"RPV01={val.rpv01:.4f}, Upfront MTM=${val.mtm_buyer_per_1m:+,.0f}, CS01=${val.cs01_per_1m:,.0f}/bp.\n"
        f"- Jump-to-Default (JTD): Instantaneous default windfall to protection buyer ≈ ${jtd_1m:,.0f} per $1M notional.\n"
        f"- Hedging Note: Hedge parallel spread risk via CDX IG index using CS01 ratio and monitor recovery-rate sensitivity."
    )


def generate_cds_desk_memo(
    curve: HazardCurve,
    val: CDSValuation,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> CDSDeskMemo:
    """Query local LM Studio OpenAI-compatible API for a CDS credit desk brief."""
    url = base_url.rstrip("/") + "/chat/completions"
    cum_pd = (1.0 - curve.survival_prob(val.maturity)) * 100.0
    prompt = (
        "You are a Credit Derivatives CDS Desk Quant. Write a concise 4-bullet curve, CS01 & JTD memo:\n"
        f"Maturity={val.maturity:.0f}Y, Recovery={curve.recovery_rate:.0%}, ParSpread={val.par_spread_bps:.1f} bps\n"
        f"Coupon={val.coupon_bps:.0f} bps, RPV01={val.rpv01:.4f}, MTM=${val.mtm_buyer_per_1m:+,.0f}, CS01=${val.cs01_per_1m:,.0f}, CumPD={cum_pd:.2f}%"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior Credit Derivatives & Single-Name CDS Quant."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return CDSDeskMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return CDSDeskMemo(source="offline_fallback", model="deterministic-credit-desk", memo=_offline_fallback(curve, val))
