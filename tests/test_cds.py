"""Unit tests for cds_bootstrap."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from cds_bootstrap import (
    CDSQuote,
    bootstrap_hazard_curve,
    demo_cds_quotes,
    generate_cds_desk_memo,
    generate_html_report,
    price_cds,
)
from cds_bootstrap.cli import main as cli_main


class TestCDSBootstrap(unittest.TestCase):
    def test_bootstrapped_curve_reprices_every_par_quote_exactly(self) -> None:
        quotes = demo_cds_quotes()
        curve = bootstrap_hazard_curve(quotes, recovery_rate=0.40, risk_free_rate=0.04)
        for q in quotes:
            val = price_cds(curve, maturity=q.maturity, coupon_bps=q.par_spread_bps)
            self.assertAlmostEqual(val.par_spread_bps, q.par_spread_bps, delta=0.05)
            self.assertAlmostEqual(val.mtm_buyer_per_1m, 0.0, delta=5.0)

    def test_survival_probability_monotone_decreasing(self) -> None:
        curve = bootstrap_hazard_curve(demo_cds_quotes())
        probs = [curve.survival_prob(t) for t in (0.0, 1.0, 3.0, 5.0, 7.0, 10.0)]
        self.assertEqual(probs[0], 1.0)
        self.assertTrue(all(probs[i] > probs[i + 1] > 0.0 for i in range(len(probs) - 1)))

    def test_credit_triangle_approximation_holds_for_flat_curve(self) -> None:
        # Flat 120 bps spread with R=0.40 -> lambda ~ 0.012 / 0.60 = 0.020
        curve = bootstrap_hazard_curve([CDSQuote(1.0, 120.0), CDSQuote(5.0, 120.0)], recovery_rate=0.40)
        self.assertAlmostEqual(curve.hazard_rates[0], 0.020, delta=0.001)

    def test_buyer_mtm_positive_when_par_exceeds_running_coupon(self) -> None:
        curve = bootstrap_hazard_curve(demo_cds_quotes())
        val = price_cds(curve, maturity=5.0, coupon_bps=100.0)  # par is 125 bps > 100 bps
        self.assertGreater(val.mtm_buyer_per_1m, 0.0)
        self.assertGreater(val.cs01_per_1m, 0.0)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            bootstrap_hazard_curve([])
        with self.assertRaises(ValueError):
            bootstrap_hazard_curve(demo_cds_quotes(), recovery_rate=1.0)

    def test_warm_svg_html_report_generation(self) -> None:
        curve = bootstrap_hazard_curve(demo_cds_quotes())
        val5y = price_cds(curve, 5.0, 100.0)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cds.html"
            doc = generate_html_report(curve, val5y, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("CDS Hazard-Rate Curve", doc)

    def test_lm_studio_cds_memo_live_mock(self) -> None:
        curve = bootstrap_hazard_curve(demo_cds_quotes())
        val5y = price_cds(curve, 5.0, 100.0)
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "5Y CDS trades above 100bp coupon with positive upfront."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            memo = generate_cds_desk_memo(curve, val5y)
        self.assertEqual(memo.source, "lm_studio")
        self.assertIn("100bp", memo.memo)

    def test_lm_studio_cds_memo_offline_fallback(self) -> None:
        curve = bootstrap_hazard_curve(demo_cds_quotes())
        val5y = price_cds(curve, 5.0, 100.0)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            memo = generate_cds_desk_memo(curve, val5y, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(memo.source, "offline_fallback")
        self.assertIn("Jump-to-Default", memo.memo)

    def test_cli_with_lm_studio_flag(self) -> None:
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            rc = cli_main(["--recovery", "0.40", "--lm-studio"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
