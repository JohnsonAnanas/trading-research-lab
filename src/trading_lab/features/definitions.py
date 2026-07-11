"""Static feature definitions for the future Market Regime Monitor (Step 48).

**Definitions only — nothing is computed here, no real data is touched.** Each
definition states *what* the feature is, *which datasets* feed it, *why* it
matters for regime detection, its point-in-time status and its failure modes.
Sources reference the 46D catalogue ids (``stooq_ohlcv_mvp``, ``cboe_vix_reference``,
``alfred_macro_vintage``, ...). Macro series that get revised require an ALFRED
vintage source (``revision_sensitive=True`` + ``vintage_note``).

The 28 definitions map to the regimes of
``studies/09_master_research_blueprint/market_regime_framework.md``. Families
``positioning`` and ``macro_growth`` are declared in the vocabulary but left
unpopulated in v0 (13F/flows are P4; growth nowcasts need vintage macro) — see
the report's ``not_implemented_yet``.
"""
from __future__ import annotations

from typing import Optional, Tuple

from .contracts import FeatureDefinition, FeatureSetDefinition
from .registry import FeatureRegistry
from .validation import compute_feature_set_hash

_OWNER = "regime_monitor"
_VERSION = "0.1.0"

REGIME_MONITOR_FEATURE_SET_ID = "fs_regime_monitor_v0"
REGIME_MONITOR_FEATURE_SET_NAME = "regime_monitor_v0"


def _def(
    feature_id: str,
    name: str,
    family: str,
    description: str,
    input_datasets: Tuple[str, ...],
    output_type: str,
    frequency: str,
    lookback_days: int,
    formula_description: str,
    failure_modes: Tuple[str, ...],
    *,
    revision_sensitive: bool = False,
    allowed_lag_days: Optional[int] = 1,
    point_in_time_safe: bool = True,
    status: str = "approved",
    metadata: Optional[dict] = None,
) -> FeatureDefinition:
    meta = dict(metadata or {})
    if revision_sensitive and "vintage_note" not in meta:
        meta["vintage_note"] = (
            "Source series is revised; must be sourced from ALFRED vintages "
            "(known_at = release time), never FRED latest, to stay PIT-safe."
        )
    return FeatureDefinition(
        feature_id=feature_id,
        name=name,
        family=family,
        description=description,
        input_datasets=input_datasets,
        output_type=output_type,
        frequency=frequency,
        lookback_days=lookback_days,
        requires_known_at=True,
        point_in_time_safe=point_in_time_safe,
        revision_sensitive=revision_sensitive,
        allowed_lag_days=allowed_lag_days,
        owner=_OWNER,
        version=_VERSION,
        status=status,
        formula_description=formula_description,
        failure_modes=failure_modes,
        metadata=meta,
    )


# --------------------------------------------------------------------------- #
# The 28 definitions
# --------------------------------------------------------------------------- #
_DEFINITIONS: Tuple[FeatureDefinition, ...] = (
    # --- price / trend ---------------------------------------------------- #
    _def(
        "spy_price_above_sma200", "SPY price above 200d SMA", "price_trend",
        "Whether SPY closes above its trailing 200-day simple moving average — "
        "broad-market trend filter.",
        ("stooq_ohlcv_mvp:SPY",), "bool", "daily", 200,
        "close[t] > mean(close[t-200 .. t-1]); current bar excluded from the SMA.",
        ("whipsaw in sideways/choppy regimes", "gaps/holidays mis-counting the window"),
    ),
    _def(
        "qqq_price_above_sma200", "QQQ price above 200d SMA", "price_trend",
        "Whether QQQ closes above its trailing 200-day SMA — tech/growth trend filter.",
        ("stooq_ohlcv_mvp:QQQ",), "bool", "daily", 200,
        "close[t] > mean(close[t-200 .. t-1]); current bar excluded.",
        ("whipsaw in choppy regimes", "QQQ duration risk masks broad-market state"),
    ),
    _def(
        "spy_return_63d", "SPY 63d log return", "price_trend",
        "SPY trailing ~3-month return — medium-term trend/momentum proxy.",
        ("stooq_ohlcv_mvp:SPY",), "float", "daily", 63,
        "ln(close[t] / close[t-63]).",
        ("regime-dependent sign flips", "single-window fragility"),
    ),
    _def(
        "qqq_return_63d", "QQQ 63d log return", "price_trend",
        "QQQ trailing ~3-month return — growth momentum proxy.",
        ("stooq_ohlcv_mvp:QQQ",), "float", "daily", 63,
        "ln(close[t] / close[t-63]).",
        ("growth crowding distorts signal", "single-window fragility"),
    ),
    # --- volatility ------------------------------------------------------- #
    _def(
        "vix_level", "VIX level", "volatility",
        "Spot VIX — implied 30d S&P volatility; core risk/fear gauge.",
        ("cboe_vix_reference:VIX",), "float", "daily", 1,
        "VIX close.",
        ("level alone lags shocks", "calm VIX can precede a jump (complacency)"),
    ),
    _def(
        "vix_change_20d", "VIX 20d change", "volatility",
        "Change in VIX over ~1 month — vol acceleration/deceleration.",
        ("cboe_vix_reference:VIX",), "float", "daily", 20,
        "VIX[t] - VIX[t-20].",
        ("noisy day-to-day", "mean-reversion of vol confounds the change"),
    ),
    _def(
        "vix_term_structure_slope", "VIX term-structure slope", "volatility",
        "Slope of the VIX curve (e.g. VIX3M vs VIX) — backwardation signals stress.",
        ("cboe_vix_reference:VIX", "cboe_vix_reference:VIX3M"), "float", "daily", 1,
        "VIX3M / VIX - 1 (or front/second futures ratio). <0 ~ backwardation.",
        ("term data access varies (manual vs API)", "roll effects in futures proxy"),
        metadata={"data_access_risk": "VIX3M/term data may need manual download"},
    ),
    # --- credit ----------------------------------------------------------- #
    _def(
        "hy_oas_level", "HY OAS level", "credit",
        "ICE BofA US High-Yield option-adjusted spread — leading credit-stress gauge.",
        ("alfred_macro_vintage:BAMLH0A0HYM2",), "float", "daily", 1,
        "HY OAS level (bps).",
        ("credit marks lag in fast stress", "revisions to the index series"),
        revision_sensitive=True, allowed_lag_days=2,
    ),
    _def(
        "hy_oas_change_20d", "HY OAS 20d change", "credit",
        "Change in HY OAS over ~1 month — the key precursor of credit stress.",
        ("alfred_macro_vintage:BAMLH0A0HYM2",), "float", "daily", 20,
        "OAS[t] - OAS[t-20] (bps).",
        ("marking lag understates speed", "revisions"),
        revision_sensitive=True, allowed_lag_days=2,
    ),
    _def(
        "ig_oas_change_20d", "IG OAS 20d change", "credit",
        "Change in ICE BofA US Corporate (IG) OAS over ~1 month — broad credit tone.",
        ("alfred_macro_vintage:BAMLC0A0CM",), "float", "daily", 20,
        "IG OAS[t] - IG OAS[t-20] (bps).",
        ("IG less sensitive than HY", "revisions"),
        revision_sensitive=True, allowed_lag_days=2,
    ),
    # --- rates ------------------------------------------------------------ #
    _def(
        "dgs10_level", "10y Treasury yield", "rates",
        "10-year constant-maturity Treasury yield — discount-rate / duration anchor.",
        ("fred_macro_latest:DGS10",), "float", "daily", 1,
        "DGS10 level (%).",
        ("daily series rarely revised but check", "holiday gaps"),
        allowed_lag_days=1,
    ),
    _def(
        "dgs2_level", "2y Treasury yield", "rates",
        "2-year CMT yield — policy-rate expectations anchor.",
        ("fred_macro_latest:DGS2",), "float", "daily", 1,
        "DGS2 level (%).",
        ("holiday gaps", "policy surprises cause jumps"),
        allowed_lag_days=1,
    ),
    _def(
        "yield_curve_10y_2y", "10y-2y yield curve", "rates",
        "10y minus 2y slope — inversion is a classic recession precursor (long lead).",
        ("fred_macro_latest:DGS10", "fred_macro_latest:DGS2"), "float", "daily", 1,
        "DGS10 - DGS2 (pp). <0 ~ inverted.",
        ("very long & variable recession lead", "un-inversion timing trap"),
        allowed_lag_days=1,
    ),
    _def(
        "dgs10_change_20d", "10y yield 20d change", "rates",
        "Change in the 10y yield over ~1 month — rates-stress / duration pressure.",
        ("fred_macro_latest:DGS10",), "float", "daily", 20,
        "DGS10[t] - DGS10[t-20] (pp).",
        ("noisy", "level vs change confusion"),
        allowed_lag_days=1,
    ),
    # --- liquidity -------------------------------------------------------- #
    _def(
        "net_liquidity_walcl_rrp_tga", "Net liquidity (WALCL-RRP-TGA)", "liquidity",
        "Fed balance sheet net of RRP and the Treasury General Account — broad USD "
        "liquidity proxy that conditions risk appetite.",
        ("alfred_macro_vintage:WALCL", "alfred_macro_vintage:RRPONTSYD",
         "alfred_macro_vintage:WTREGEN"), "float", "weekly", 7,
        "WALCL - RRP - TGA (USD millions); align weekly (WALCL Wed, released Thu).",
        ("component release lags differ", "unit mismatches ($B vs $M)", "revisions"),
        revision_sensitive=True, allowed_lag_days=8,
    ),
    _def(
        "net_liquidity_change_4w", "Net liquidity 4w change", "liquidity",
        "4-week change in net liquidity — liquidity impulse / drain precursor.",
        ("alfred_macro_vintage:WALCL", "alfred_macro_vintage:RRPONTSYD",
         "alfred_macro_vintage:WTREGEN"), "float", "weekly", 28,
        "net_liquidity[t] - net_liquidity[t-4w].",
        ("weekly noise", "component timing misalignment", "revisions"),
        revision_sensitive=True, allowed_lag_days=8,
    ),
    _def(
        "sofr_level", "SOFR level", "liquidity",
        "Secured Overnight Financing Rate — funding-stress thermometer.",
        ("fred_macro_latest:SOFR",), "float", "daily", 1,
        "SOFR level (%).",
        ("month/quarter-end spikes are technical", "minor T+1 revisions"),
        allowed_lag_days=1,
    ),
    _def(
        "financial_conditions_nfci", "NFCI financial conditions", "liquidity",
        "Chicago Fed National Financial Conditions Index — broad conditions; "
        "positive = tighter than average.",
        ("alfred_macro_vintage:NFCI",), "float", "weekly", 7,
        "NFCI level (weekly, released Wed for prior week).",
        ("weekly cadence lags fast moves", "index revisions"),
        revision_sensitive=True, allowed_lag_days=7,
    ),
    # --- inflation -------------------------------------------------------- #
    _def(
        "breakeven_5y", "5y breakeven inflation", "inflation",
        "5-year breakeven (market-implied average inflation) — inflation-regime gauge.",
        ("fred_macro_latest:T5YIE",), "float", "daily", 1,
        "T5YIE level (%).",
        ("liquidity premia distort breakevens", "holiday gaps"),
        allowed_lag_days=1,
    ),
    _def(
        "breakeven_5y_change_63d", "5y breakeven 63d change", "inflation",
        "~3-month change in the 5y breakeven — inflation-momentum precursor.",
        ("fred_macro_latest:T5YIE",), "float", "daily", 63,
        "T5YIE[t] - T5YIE[t-63] (pp).",
        ("noisy", "supply-shock vs demand-driven indistinguishable"),
        allowed_lag_days=1,
    ),
    _def(
        "commodity_return_63d", "Commodity 63d return", "inflation",
        "Trailing ~3-month broad-commodity return (DBC) — confirms inflation/commodity "
        "regimes via price action.",
        ("stooq_ohlcv_mvp:DBC",), "float", "daily", 63,
        "ln(close[t] / close[t-63]) on a broad commodity ETF.",
        ("ETF roll/contango drag", "single-proxy concentration (energy weight)"),
    ),
    # --- breadth / leadership --------------------------------------------- #
    _def(
        "rsp_spy_relative_63d", "RSP vs SPY 63d relative", "breadth",
        "Equal-weight (RSP) vs cap-weight (SPY) 3-month relative return — market "
        "breadth proxy (rising = broadening).",
        ("stooq_ohlcv_mvp:RSP", "stooq_ohlcv_mvp:SPY"), "float", "daily", 63,
        "ln(RSP[t]/RSP[t-63]) - ln(SPY[t]/SPY[t-63]).",
        ("sector tilts in RSP confound breadth", "single-window fragility"),
    ),
    _def(
        "qqq_spy_relative_63d", "QQQ vs SPY 63d relative", "leadership",
        "QQQ vs SPY 3-month relative return — growth/tech leadership gauge.",
        ("stooq_ohlcv_mvp:QQQ", "stooq_ohlcv_mvp:SPY"), "float", "daily", 63,
        "ln(QQQ[t]/QQQ[t-63]) - ln(SPY[t]/SPY[t-63]).",
        ("leadership is lagging & lies at inflections (legacy lesson)",),
    ),
    _def(
        "sector_dispersion_63d", "Sector 63d return dispersion", "breadth",
        "Cross-sectional dispersion of sector-ETF 3-month returns — high dispersion = "
        "rotation/regime change.",
        ("stooq_ohlcv_mvp:XLK", "stooq_ohlcv_mvp:XLF", "stooq_ohlcv_mvp:XLE",
         "stooq_ohlcv_mvp:XLI", "stooq_ohlcv_mvp:XLV", "stooq_ohlcv_mvp:XLY"),
        "float", "daily", 63,
        "stdev over sectors of ln(close[t]/close[t-63]).",
        ("needs a full sector ETF panel (not in P1 MVP)", "outlier sector dominates"),
        status="proposed",
        metadata={"blocked_on": "sector ETF panel ingestion (post-MVP)"},
    ),
    # --- risk appetite ---------------------------------------------------- #
    _def(
        "hyg_tlt_relative_63d", "HYG vs TLT 63d relative", "risk_appetite",
        "High-yield (HYG) vs long Treasuries (TLT) 3-month relative return — "
        "credit risk appetite (rising = risk-on).",
        ("stooq_ohlcv_mvp:HYG", "stooq_ohlcv_mvp:TLT"), "float", "daily", 63,
        "ln(HYG[t]/HYG[t-63]) - ln(TLT[t]/TLT[t-63]).",
        ("duration vs credit effects entangled", "ETF total-return vs price gap"),
    ),
    _def(
        "shy_spy_relative_63d", "SHY vs SPY 63d relative", "risk_appetite",
        "Short Treasuries (SHY) vs SPY 3-month relative return — flight-to-safety "
        "gauge (rising = risk-off).",
        ("stooq_ohlcv_mvp:SHY", "stooq_ohlcv_mvp:SPY"), "float", "daily", 63,
        "ln(SHY[t]/SHY[t-63]) - ln(SPY[t]/SPY[t-63]).",
        ("SHY tiny moves vs SPY large", "rate moves drive SHY independently"),
    ),
    # --- data quality ----------------------------------------------------- #
    _def(
        "source_freshness_lag_days", "Source freshness lag (days)", "data_quality",
        "Days between asof_date and the most recent known_at across required inputs — "
        "guards the monitor against stale data.",
        ("dataset_snapshot:metadata",), "float", "daily", 1,
        "asof_date - max(known_at.date over required inputs), in days.",
        ("stale macro silently degrades the regime call", "calendar/timezone misalignment"),
        metadata={"meta_feature": True},
    ),
    _def(
        "missing_feature_count", "Missing feature count", "data_quality",
        "Number of required regime features unavailable at a given asof — confidence "
        "gate for the monitor.",
        ("feature_store:state",), "int", "daily", 0,
        "count of required feature_ids with no valid FeatureValue at asof.",
        ("partial inputs bias the regime call", "silent zero when nothing computed"),
        metadata={"meta_feature": True},
    ),
)

_BY_ID = {d.feature_id: d for d in _DEFINITIONS}


# --------------------------------------------------------------------------- #
# accessors
# --------------------------------------------------------------------------- #
def all_feature_definitions() -> Tuple[FeatureDefinition, ...]:
    return _DEFINITIONS


def get_feature_definition(feature_id: str) -> FeatureDefinition:
    try:
        return _BY_ID[feature_id]
    except KeyError:
        raise KeyError(f"unknown feature_id: {feature_id!r}")


def approved_feature_ids() -> Tuple[str, ...]:
    return tuple(d.feature_id for d in _DEFINITIONS if d.status == "approved")


def feature_families_covered() -> Tuple[str, ...]:
    return tuple(sorted({d.family for d in _DEFINITIONS}))


def regime_monitor_feature_set() -> FeatureSetDefinition:
    """The v0 regime-monitor bundle: every *approved* definition."""
    fs = FeatureSetDefinition(
        feature_set_id=REGIME_MONITOR_FEATURE_SET_ID,
        name=REGIME_MONITOR_FEATURE_SET_NAME,
        version=_VERSION,
        feature_ids=approved_feature_ids(),
        purpose="Point-in-time inputs required by the future Market Regime Monitor "
                "(read-only classifier; not implemented in v0).",
        metadata={"step": "48", "calculation": "not_implemented"},
    )
    fs.definition_hash = compute_feature_set_hash(fs)
    return fs


def build_default_registry() -> FeatureRegistry:
    """A registry pre-loaded with all definitions + the regime-monitor feature set."""
    reg = FeatureRegistry()
    for defn in _DEFINITIONS:
        reg.register_definition(defn)
    reg.register_feature_set(regime_monitor_feature_set())
    return reg
