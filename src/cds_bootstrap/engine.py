"""Zero-dependency CDS Piecewise-Constant Hazard Curve Bootstrapper, RPV01 & CS01."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass(frozen=True)
class CDSQuote:
    maturity: float  # years
    par_spread_bps: float  # running spread in basis points


@dataclass(frozen=True)
class HazardCurve:
    maturities: List[float]
    hazard_rates: List[float]
    recovery_rate: float
    risk_free_rate: float

    def survival_prob(self, t: float) -> float:
        if t <= 0.0:
            return 1.0
        integral = 0.0
        prev_t = 0.0
        for m, lam in zip(self.maturities, self.hazard_rates):
            if t <= m:
                integral += lam * (t - prev_t)
                return math.exp(-integral)
            integral += lam * (m - prev_t)
            prev_t = m
        # Flat hazard extrapolation beyond last pillar
        integral += self.hazard_rates[-1] * (t - prev_t)
        return math.exp(-integral)


@dataclass(frozen=True)
class CDSValuation:
    maturity: float
    coupon_bps: float
    par_spread_bps: float
    rpv01: float
    protection_leg_pv: float
    premium_leg_pv: float
    mtm_buyer_per_1m: float
    cs01_per_1m: float


def _legs_for_curve(curve: HazardCurve, maturity: float, payments_per_year: int = 4) -> Tuple[float, float]:
    """Compute Protection Leg PV (per $1 notional) and Risky PV01 (per 1.00 spread) on quarterly grid."""
    dt = 1.0 / payments_per_year
    n_steps = max(1, int(round(maturity * payments_per_year)))
    lgd = 1.0 - curve.recovery_rate
    prot_pv = 0.0
    rpv01 = 0.0
    for k in range(1, n_steps + 1):
        t_prev = (k - 1) * dt
        t_curr = k * dt
        t_mid = 0.5 * (t_prev + t_curr)
        df_curr = math.exp(-curve.risk_free_rate * t_curr)
        df_mid = math.exp(-curve.risk_free_rate * t_mid)
        s_prev = curve.survival_prob(t_prev)
        s_curr = curve.survival_prob(t_curr)
        # Protection leg + accrual-on-default (half-period approximation)
        d_prob = max(0.0, s_prev - s_curr)
        prot_pv += lgd * df_mid * d_prob
        rpv01 += dt * df_curr * s_curr + 0.5 * dt * df_mid * d_prob
    return prot_pv, rpv01


def bootstrap_hazard_curve(
    quotes: Sequence[CDSQuote],
    recovery_rate: float = 0.40,
    risk_free_rate: float = 0.04,
) -> HazardCurve:
    """Bootstrap piecewise-constant hazard rates matching every market CDS par spread via bisection."""
    if not quotes:
        raise ValueError("quotes must be non-empty")
    if not (0.0 <= recovery_rate < 1.0):
        raise ValueError("recovery_rate must be in [0, 1)")

    ordered = sorted(quotes, key=lambda q: q.maturity)
    mats: List[float] = []
    hazards: List[float] = []

    for q in ordered:
        if q.maturity <= 0.0 or q.par_spread_bps <= 0.0:
            raise ValueError("CDS maturity and par spread must be positive")
        target_s = q.par_spread_bps / 10000.0
        mats.append(q.maturity)
        hazards.append(target_s / (1.0 - recovery_rate))

        def _err(lam: float) -> float:
            hazards[-1] = lam
            c = HazardCurve(mats[:], hazards[:], recovery_rate, risk_free_rate)
            prot, rpv01 = _legs_for_curve(c, q.maturity)
            return prot - target_s * rpv01

        lo, hi = 1e-6, 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _err(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        hazards[-1] = 0.5 * (lo + hi)

    return HazardCurve(maturities=mats, hazard_rates=hazards, recovery_rate=recovery_rate, risk_free_rate=risk_free_rate)


def price_cds(
    curve: HazardCurve,
    maturity: float,
    coupon_bps: float = 100.0,
    notional: float = 1_000_000.0,
) -> CDSValuation:
    """Price a running-coupon CDS (Buyer of Protection) with MTM and CS01 per $1M notional."""
    prot, rpv01 = _legs_for_curve(curve, maturity)
    par_bps = (prot / max(rpv01, 1e-12)) * 10000.0
    prem = (coupon_bps / 10000.0) * rpv01
    mtm = (prot - prem) * notional
    # CS01: PV change for +1 bp parallel shift in par spread ~ RPV01 * 1e-4 * notional
    cs01 = rpv01 * 1e-4 * notional
    return CDSValuation(
        maturity=maturity,
        coupon_bps=coupon_bps,
        par_spread_bps=par_bps,
        rpv01=rpv01,
        protection_leg_pv=prot * notional,
        premium_leg_pv=prem * notional,
        mtm_buyer_per_1m=mtm,
        cs01_per_1m=cs01,
    )


def demo_cds_quotes() -> List[CDSQuote]:
    return [
        CDSQuote(1.0, 65.0),
        CDSQuote(3.0, 95.0),
        CDSQuote(5.0, 125.0),
        CDSQuote(7.0, 145.0),
        CDSQuote(10.0, 165.0),
    ]
