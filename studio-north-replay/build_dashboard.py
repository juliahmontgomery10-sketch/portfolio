"""Assemble fits/*.json into one self-contained HTML dashboard + evidence summary.

Reads only: this folder's fits/, the run's saved tables (channel_cac.csv,
cohort_valuation*.csv, channel_value_decision.csv) for the holdout inputs and
the reproduction check. Writes studio-north-replay.html and evidence.json here.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RUN = HERE.parents[0] / "instructor-batch-2026-11-05-run2"
T = RUN / "tables"
MONTHS = [str(p)[:10] for p in pd.date_range("2024-01-01", "2025-12-01", freq="MS")]
SEGS = [("search", "save_time"), ("search", "build_skill"), ("partner", "save_time"), ("partner", "build_skill")]
HOLDOUT_KNOWN = "2025-07-01"  # follow-up window ends 2025-08-01 (exclusive) = end of July 2025


def nz(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else x


def window_metrics(cash: pd.DataFrame, totals: pd.DataFrame, cohorts: list[str]) -> dict:
    """Report's executive comparison: age 5, acquired-customer weights (cohort_cash_economics)."""
    c = cash[(cash.age_month == 5) & cash.cohort_month.isin(cohorts)]
    t = totals[(totals.age_month == 5) & totals.cohort_month.isin(cohorts)]
    n = c.n_acquired.sum()
    return {"cohorts": [cohorts[0][:7], cohorts[-1][:7]], "n_acquired": int(n),
            "blended_cac": float(c.acquisition_spend.sum() / n),
            "retained_share": float(t.n_retained.sum() / n),
            "contribution_6m": float(c.cumulative_contribution.sum() / n),
            "cash_after_cac_6m": float(c.balance_after_acquisition.sum() / n)}


def main() -> None:
    cac = pd.read_csv(T / "channel_cac.csv")
    months, evidence = [], []
    for m in MONTHS:
        f = HERE / "fits" / f"{m[:7]}.json"
        d = json.loads(f.read_text())
        obs = d["observed"]
        totals = pd.DataFrame(obs["cohort_totals"]); cash = pd.DataFrame(obs["cohort_cash_economics"])
        cas = pd.DataFrame(obs["cohort_age_summary"])
        model = d.get("model", {"status": "not_run"})
        cohorts = sorted(totals.cohort_month.unique())
        # Observed cohort rows.
        rows = []
        val = {r["cohort_month"]: r for r in model.get("cohort_valuation", [])}
        curve = pd.DataFrame(model.get("forecast_curve", []))
        for co in cohorts:
            ct = totals[totals.cohort_month == co].sort_values("age_month")
            cc = cash[cash.cohort_month == co].sort_values("age_month")
            mix = cas[(cas.cohort_month == co) & (cas.age_month == 0)].set_index(["channel", "primary_need"]).n_acquired
            fc = []
            if len(curve):
                fc = [round(x, 6) for x in curve[(curve.cohort_month == co) & (~curve.observed)].sort_values("age_month").retained_share_mean]
            v = val.get(co)
            rows.append({
                "cohort": co[:7], "n": int(ct.n_acquired.iloc[0]),
                "ret": [round(x, 6) for x in ct.retained_share], "ret_n": [int(x) for x in ct.n_retained],
                "ret_fc": fc,
                "mix": [int(mix.get(s, 0)) for s in SEGS],
                "cac": float(cc.cac.iloc[0]), "spend": float(cc.acquisition_spend.iloc[0]),
                "cash_pc": [round(x, 4) for x in cc.balance_per_customer],
                "obs_payback": nz(None if pd.isna(cc.first_observed_payback_age.iloc[0]) else int(cc.first_observed_payback_age.iloc[0]) + 1),
                "ltv": None if not v else {k: nz(v[k]) for k in ["ltv_before_cac_mean", "ltv_before_cac_p05", "ltv_before_cac_p95",
                       "net_ltv_mean", "ltv_to_cac_mean", "payback_month", "payback_status", "forecast_share",
                       "observed_discounted_contribution_per_customer", "observed_months"]},
            })
        # Channel decision once the holdout window has closed and a model exists.
        decision = None
        if m >= HOLDOUT_KNOWN:
            seg = {(r["channel"], r["primary_need"]): r for r in model.get("segment_valuation", []) if r["cohort_month"] == "2025-07-01"}
            decision = []
            for _, h in cac.iterrows():
                s = seg.get((h.channel, h.primary_need))
                decision.append({"channel": h.channel, "need": h.primary_need, "icac": float(h.icac),
                                 "incremental_buyers": float(h.incremental_buyers),
                                 "ltv": None if not s else s["ltv_before_cac_mean"],
                                 "ltv_p05": None if not s else s["ltv_before_cac_p05"],
                                 "ltv_p95": None if not s else s["ltv_before_cac_p95"],
                                 "forecast_share": None if not s else s["forecast_share"]})
        # Direction evidence (report: Jan-Jun 2024 vs Jan-Jun 2025, age 5).
        mature = sorted(cash[cash.age_month == 5].cohort_month.unique())
        early = [c for c in mature if c < "2024-07-01"]
        direction = None
        if len(early) == 6:
            report_later = [f"2025-0{i}-01" for i in range(1, 7)]
            later = report_later if set(report_later) <= set(mature) else [c for c in mature if c >= "2024-07-01"][-6:]
            direction = {"early": window_metrics(cash, totals, early),
                         "later": window_metrics(cash, totals, later) if len(later) == 6 else None,
                         "report_window": later == report_later}
        months.append({"asof": m[:7], "model": {k: model.get(k) for k in ["status", "reason", "diagnostic"]},
                       "cohorts": rows, "decision": decision, "direction": direction})
        # Evidence row for the written answer.
        e = {"asof": m[:7], "model": model["status"]}
        if direction and direction["later"]:
            e.update(later_window=direction["later"]["cohorts"],
                     cash_gain=direction["later"]["cash_after_cac_6m"] - direction["early"]["cash_after_cac_6m"],
                     cac_drop=direction["early"]["blended_cac"] - direction["later"]["blended_cac"],
                     contrib_gain=direction["later"]["contribution_6m"] - direction["early"]["contribution_6m"],
                     ret_gain=direction["later"]["retained_share"] - direction["early"]["retained_share"])
        if decision and all(r["ltv"] is not None for r in decision):
            ranked = sorted(decision, key=lambda r: r["ltv"] - r["icac"], reverse=True)
            pb = next(r for r in decision if r["channel"] == "partner" and r["need"] == "build_skill")
            e.update(top=f'{ranked[0]["channel"]}/{ranked[0]["need"]}', pb_value_less_icac=pb["ltv"] - pb["icac"],
                     pb_p05_less_icac=pb["ltv_p05"] - pb["icac"],
                     margin_over_next=(ranked[0]["ltv"] - ranked[0]["icac"]) - (ranked[1]["ltv"] - ranked[1]["icac"]),
                     values={f'{r["channel"]}/{r["need"]}': round(r["ltv"] - r["icac"], 2) for r in decision})
        evidence.append(e)
    # Reproduction check against the run's saved outputs at the latest month.
    last = json.loads((HERE / "fits" / "2025-12.json").read_text())["model"]
    repro = {"diagnostic": last.get("diagnostic")}
    if last["status"] == "fitted":
        saved = pd.read_csv(T / "cohort_valuation.csv")
        mine = pd.DataFrame(last["cohort_valuation"])
        cols = ["ltv_before_cac_mean", "ltv_before_cac_p05", "ltv_before_cac_p95", "cac", "net_ltv_mean", "forecast_share"]
        diff = (saved[cols].reset_index(drop=True) - mine[cols].reset_index(drop=True)).abs()
        repro["cohort_valuation_max_abs_diff"] = {c: float(diff[c].max()) for c in cols}
        repro["payback_month_equal"] = bool((saved.payback_month.fillna(-1).astype(int).values == mine.payback_month.fillna(-1).astype(int).values).all())
        repro["payback_status_equal"] = bool((saved.payback_status.values == mine.payback_status.values).all())
        sseg = pd.read_csv(T / "cohort_valuation_by_segment.csv")
        mseg = pd.DataFrame(last["segment_valuation"])
        repro["segment_ltv_max_abs_diff"] = float((sseg.ltv_before_cac_mean.values - mseg.ltv_before_cac_mean.values).__abs__().max())
        cvd = pd.read_csv(T / "channel_value_decision.csv")
        d12 = months[-1]["decision"]
        repro["channel_value_less_icac"] = [{"cell": f'{r.channel}/{r.primary_need}', "pdf": round(float(r.value_less_icac) if "value_less_icac" in cvd else float("nan"), 2),
                                             "replay": round(next(x["ltv"] - x["icac"] for x in d12 if x["channel"] == r.channel and x["need"] == r.primary_need), 2)}
                                            for r in cvd.itertuples()]
    out = {"months": months, "segments": [f"{c}/{n}" for c, n in SEGS], "repro": repro,
           "exec_pdf": pd.read_csv(RUN / "report" / "executive_metrics.csv").to_dict(orient="records")}
    (HERE / "evidence.json").write_text(json.dumps({"evidence": evidence, "repro": repro}, indent=1, default=str))
    tpl = (HERE / "dashboard_template.html").read_text()
    html = tpl.replace("/*__DATA__*/null", json.dumps(out, separators=(",", ":"), default=str))
    (HERE / "studio-north-replay.html").write_text(html)
    print("wrote", HERE / "studio-north-replay.html", round(len(html) / 1024), "KB")


if __name__ == "__main__":
    main()
