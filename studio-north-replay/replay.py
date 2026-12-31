"""As-of replay of run instructor-batch-2026-11-05-run2.

Observed results: filter the run's saved person-month export (customer_month.csv)
to calendar months <= the as-of month, then re-aggregate with the run's own
SQL view definitions copied verbatim from sql/01_views.sql.

Forecasts: refit the run's model (cohort_lab/model.py, same seed and settings)
on the as-of cohort_age_summary only, then value cohorts with the same loop
fit_and_forecast() uses. Nothing in the run directory is written.

Usage: python replay.py 2025-12-01 [--no-fit]
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
RUN = LAB / "outputs" / "instructor-batch-2026-11-05-run2"
OUT = Path(__file__).resolve().parent / "fits"
sys.path.insert(0, str(LAB))

import duckdb  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from cohort_lab import model as M  # noqa: E402  (sets JAX cpu/x64 env before jax import)

SEED = 20261116  # model_manifest.json settings.seed
STEPS = 3000     # model_manifest.json settings.steps
VIEWS_SQL = (RUN / "sql" / "01_views.sql").read_text()


def _view(name: str) -> str:
    """Return one CREATE VIEW statement from the run's saved SQL, unchanged."""
    m = re.search(rf"CREATE OR REPLACE VIEW {name} AS.*?;\n", VIEWS_SQL, re.S)
    if not m:
        raise KeyError(name)
    return m.group(0)


def asof_tables(asof: str) -> dict[str, pd.DataFrame]:
    """Observed tables as Studio North could have built them at the end of `asof`."""
    t = RUN / "tables"
    c = duckdb.connect()
    c.execute("SET threads=1; SET TimeZone='UTC';")
    # Saved person-month records, filtered by date.
    c.execute(f"""CREATE VIEW customer_month AS SELECT * FROM read_csv('{t/'customer_month.csv'}', header=true)
                  WHERE calendar_month <= DATE '{asof}'""")
    # Saved month-of-acquisition spending (age-0 row of the saved cash table), filtered by date.
    c.execute(f"""CREATE VIEW monthly_spend AS
                  SELECT cohort_month AS calendar_month, acquisition_spend
                  FROM read_csv('{t/'cohort_cash_economics.csv'}', header=true)
                  WHERE age_month = 0 AND cohort_month <= DATE '{asof}'""")
    for name in ["cohort_age_summary", "cohort_totals", "cohort_cash_economics"]:
        c.execute(_view(name))
    out = {n: c.sql(f"SELECT * FROM {n} ORDER BY ALL").df() for n in
           ["cohort_age_summary", "cohort_totals", "cohort_cash_economics"]}
    costs = pd.read_csv(t / "cohort_acquisition_costs.csv", parse_dates=["cohort_month"])
    out["cohort_acquisition_costs"] = costs[costs.cohort_month <= pd.Timestamp(asof)].copy()
    for df in out.values():
        for col in ["cohort_month", "calendar_month"]:
            if col in df:
                df[col] = pd.to_datetime(df[col]).dt.strftime("%Y-%m-%d")
    return out


def _model_frame(cas: pd.DataFrame) -> pd.DataFrame:
    f = cas.copy()
    for col in f.columns:
        if col not in M.KEYS + ["calendar_month"]:
            f[col] = pd.to_numeric(f[col])
    return f


def refit(tables: dict[str, pd.DataFrame]) -> dict:
    """Same steps as model.fit_and_forecast's main fit and valuation loop, on as-of data only."""
    frame = M._validate(_model_frame(tables["cohort_age_summary"]))
    costs = tables["cohort_acquisition_costs"].copy()
    costs["cohort_month"] = costs.cohort_month.astype(str)
    cash = tables["cohort_cash_economics"]
    company_costs = cash[cash.age_month == 0].set_index("cohort_month")
    t0 = time.time()
    try:
        draws, diagnostic = M._posterior(frame, SEED, STEPS)
    except ValueError as exc:  # model's own minimum-history rule
        return {"status": "too_short", "reason": str(exc)}
    gate = {k: diagnostic[k] for k in ["max_r_hat", "min_ess", "divergences",
                                       "n_retention_cells", "n_revenue_cells"]}
    gate["seconds"] = round(time.time() - t0, 1)
    if diagnostic["max_r_hat"] > 1.01 or diagnostic["min_ess"] < 400 or diagnostic["divergences"]:
        return {"status": "diagnostics_failed", "diagnostic": gate,
                "reason": "Report's release gate (R-hat<=1.01, ESS>=400, 0 divergences) not met"}
    cost_map = costs.set_index(M.KEYS)
    H = M.HORIZON
    aggregates, cell_records, curves = {}, [], []
    for key, g in frame.groupby(M.KEYS, sort=True):
        g = g.sort_values("age_month")
        n0 = int(g.n_acquired.iloc[0])
        observed_len = min(len(g), H)
        retained = np.zeros((M.DRAWS, H)); revenue = retained.copy(); contribution = retained.copy()
        retained[:, :observed_len] = g.n_retained.to_numpy()[:observed_len]
        revenue[:, :observed_len] = g.net_revenue.to_numpy()[:observed_len]
        contribution[:, :observed_len] = g.contribution.to_numpy()[:observed_len]
        observed = np.arange(H) < observed_len
        if observed_len < H:
            fn, fg = M._future(draws, g.iloc[-1], list(range(observed_len, H)), float(g.n_retained.iloc[-1]))
            net_ratio, contrib_ratio = M._economic_ratios(frame, g.iloc[-1], list(range(observed_len, H)))
            retained[:, observed_len:] = fn
            revenue[:, observed_len:] = fg * net_ratio
            contribution[:, observed_len:] = fg * contrib_ratio
        cost = cost_map.loc[key] if key in cost_map.index else None
        supported = cost is not None and pd.notna(cost.cac)
        spend = float(cost.acquisition_spend) if cost is not None and pd.notna(cost.acquisition_spend) else 0.
        rec = M._valuation_record(key, n0, spend, observed_len, contribution, observed, supported)
        rec.update(channel=key[1], primary_need=key[2]); cell_records.append(rec)
        if key[0] not in aggregates:
            aggregates[key[0]] = {"n": 0, "spend": 0., "retained": np.zeros_like(retained),
                                  "contribution": np.zeros_like(contribution), "observed_months": observed_len}
        a = aggregates[key[0]]; a["n"] += n0; a["spend"] += spend
        a["retained"] += retained; a["contribution"] += contribution
    cohort_records = []
    for cohort, a in sorted(aggregates.items()):
        a["spend"] = float(company_costs.loc[cohort, "acquisition_spend"])
        if int(company_costs.loc[cohort, "n_acquired"]) != a["n"]:
            raise ValueError("Whole-cohort acquisition denominator differs")
        obs = np.arange(H) < a["observed_months"]
        cohort_records.append(M._valuation_record((cohort,), a["n"], a["spend"], a["observed_months"], a["contribution"], obs))
        cumul = np.cumsum(a["contribution"].mean(axis=0)) - a["spend"]
        for age in range(H):
            curves.append({"cohort_month": cohort, "age_month": age, "observed": bool(obs[age]),
                           "retained_share_mean": float(a["retained"][:, age].mean()) / a["n"],
                           "cumulative_after_acquisition_per_customer": float(cumul[age] / a["n"])})
    clean = lambda rows: json.loads(pd.DataFrame(rows).to_json(orient="records"))
    return {"status": "fitted", "diagnostic": gate, "cohort_valuation": clean(cohort_records),
            "segment_valuation": clean(cell_records), "forecast_curve": clean(curves)}


def main(asof: str, fit: bool = True) -> None:
    tables = asof_tables(asof)
    result = {"asof": asof, "observed": {
        "cohort_totals": json.loads(tables["cohort_totals"].to_json(orient="records")),
        "cohort_cash_economics": json.loads(tables["cohort_cash_economics"].to_json(orient="records")),
        "cohort_age_summary": json.loads(tables["cohort_age_summary"][
            ["cohort_month", "age_month", "channel", "primary_need", "n_acquired", "n_retained", "contribution"]
        ].to_json(orient="records"))}}
    if fit:
        result["model"] = refit(tables)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{asof[:7]}.json").write_text(json.dumps(result, allow_nan=True))
    print(asof, result.get("model", {}).get("status"), result.get("model", {}).get("diagnostic"))


if __name__ == "__main__":
    main(sys.argv[1], fit="--no-fit" not in sys.argv)
