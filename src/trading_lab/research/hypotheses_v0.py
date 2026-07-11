"""First 20 falsifiable edge hypotheses (Step 102).

Derived from the current lab knowledge (regime map v4, breadth, credit proxy).
**Claims, not strategies. No forward returns, no PnL, no signal.** Each is meant
to be refuted (Steps 104-109) before it could ever become an experiment.
"""
from __future__ import annotations

from typing import List

from .hypothesis_ontology import EdgeHypothesis

_H = EdgeHypothesis


def all_hypotheses() -> List[EdgeHypothesis]:
    hyps = [
        # --- regime_transition ------------------------------------------------ #
        _H("H01", "regime_transition", "Stress is foreshadowed, not instantaneous",
           "growth_risk_on days that flip to volatility_shock are preceded (within ~10 sessions) by "
           "rising vix_change_20d AND deteriorating hyg_tlt_relative_63d.",
           "Vol and credit microstructure lead price-trend breaks; dealers de-hedge before the index rolls.",
           required_datasets=["cboe_vix", "tiingo_etf"],
           feature_dependencies=["vix_change_20d", "hyg_tlt_relative_63d", "spy_price_above_sma200"],
           falsification_conditions=["precursors absent before >50% of such transitions",
                                     "precursors equally frequent on non-transition days"],
           false_positive_risk="vix rises constantly; precursor may fire without a transition",
           expected_horizon="1-2 weeks", why_not_beta="conditions on a STATE CHANGE, not on being long vol",
           screen_regimes=["growth_risk_on", "volatility_shock"]),
        _H("H02", "regime_transition", "Reflation matures into inflation measurably",
           "The early_cycle_reflation -> inflation_commodity transition coincides with a measurable rise "
           "in breakeven_5y_change_63d and commodity_return_63d while cyclical_vs_defensive_63d stays > 0.",
           "Early-cycle rate normalisation becomes inflation when breakevens and commodities lead.",
           required_datasets=["alfred_t5yie", "tiingo_etf", "sector_etf"],
           feature_dependencies=["breakeven_5y_change_63d", "commodity_return_63d", "cyclical_vs_defensive_63d"],
           falsification_conditions=["transition occurs without breakeven/commodity rise",
                                     "leadership shift not measurable"],
           false_positive_risk="breakevens noisy; commodity spikes idiosyncratic",
           expected_horizon="1-3 months", why_not_beta="describes a sequence between two states, not inflation beta",
           screen_regimes=["early_cycle_reflation", "inflation_commodity"]),
        _H("H03", "regime_transition", "Transition risk concentrates before changes",
           "Primary-regime changes are preceded by elevated transition_risk vs a random day (precursor count higher).",
           "Precursors (curve, credit, vol, liquidity) accumulate before regime breaks.",
           required_datasets=["composite"], feature_dependencies=["yield_curve_10y_2y", "hy_oas_change_20d",
                                                                   "vix_change_20d", "net_liquidity_change_4w"],
           falsification_conditions=["transition_risk no higher before changes than on average"],
           false_positive_risk="transition_risk elevated for long calm stretches too",
           expected_horizon="days-weeks", why_not_beta="about timing of CHANGES, not directional exposure",
           screen_regimes=[]),
        # --- regime_persistence ---------------------------------------------- #
        _H("H04", "regime_persistence", "Real regimes are stickier than the fallback",
           "growth_risk_on has a longer median run length (day-to-day persistence) than no_clear_signal.",
           "A genuine regime reflects a stable macro state; the fallback reflects indecision.",
           required_datasets=["composite"], feature_dependencies=["spy_price_above_sma200", "vix_level"],
           falsification_conditions=["run-length of growth_risk_on <= no_clear_signal"],
           false_positive_risk="thresholds can manufacture stickiness", expected_horizon="weeks",
           why_not_beta="about label persistence, not returns", screen_regimes=["growth_risk_on", "no_clear_signal"]),
        _H("H05", "regime_persistence", "Vol shocks are short, trends are long",
           "volatility_shock has a much shorter median run length than trend regimes (growth/inflation/broadening).",
           "Vol spikes mean-revert fast; trends grind.",
           required_datasets=["cboe_vix"], feature_dependencies=["vix_level", "vix_term_structure_slope"],
           falsification_conditions=["volatility_shock runs as long as trend regimes"],
           false_positive_risk="rare regime -> small sample", expected_horizon="days",
           why_not_beta="run-length asymmetry, not a vol trade", screen_regimes=["volatility_shock"]),
        # --- cross_asset_confirmation ---------------------------------------- #
        _H("H06", "cross_asset_confirmation", "Risk-off shows in two assets at once",
           "On risk-off days hyg_tlt_relative_63d falls AND shy_spy_relative_63d rises together (joint flight).",
           "Credit and duration both bid for safety when risk comes off.",
           required_datasets=["tiingo_etf"], feature_dependencies=["hyg_tlt_relative_63d", "shy_spy_relative_63d"],
           falsification_conditions=["the two move independently in risk-off windows"],
           false_positive_risk="rate-driven days decouple credit and duration", expected_horizon="days-weeks",
           why_not_beta="cross-asset agreement, not single-asset beta", screen_regimes=["volatility_shock", "recession"]),
        _H("H07", "cross_asset_confirmation", "Commodity moves need energy breadth",
           "commodity_return_63d only marks inflation_commodity when energy_commodity_confirmation > 0; "
           "a commodity move without energy breadth is a false inflation signal.",
           "Broad commodity inflation shows in energy equities too, not just a single future.",
           required_datasets=["tiingo_etf", "sector_etf"],
           feature_dependencies=["commodity_return_63d", "energy_commodity_confirmation"],
           falsification_conditions=["inflation_commodity equally likely with energy confirmation off"],
           false_positive_risk="DBC composition skews to energy anyway", expected_horizon="weeks",
           why_not_beta="confirmation filter, not commodity beta", screen_regimes=["inflation_commodity"]),
        _H("H08", "cross_asset_confirmation", "Curve inversion + defensive leadership co-occur",
           "recession-labelled days co-occur with curve inversion (yield_curve_10y_2y<0) AND defensive "
           "leadership (shy_spy_relative_63d>0) more than chance.",
           "A real late-cycle shows in both the curve and equity leadership.",
           required_datasets=["fred_rates", "tiingo_etf"],
           feature_dependencies=["yield_curve_10y_2y", "shy_spy_relative_63d"],
           falsification_conditions=["recession days lack one of the two confirmations"],
           false_positive_risk="curve can invert without recession (2022-23 debate)", expected_horizon="months",
           why_not_beta="joint condition, not duration beta", screen_regimes=["recession"]),
        # --- breadth_rotation ------------------------------------------------ #
        _H("H09", "breadth_rotation", "Narrow tech leadership is crowding, not breadth",
           "Days with high tech_vs_market_63d but low sector_breadth_positive_63d (<0.5) indicate "
           "concentration/crowding rather than a broad bull.",
           "Index strength carried by a few names is fragile vs a broad advance.",
           required_datasets=["sector_etf"], feature_dependencies=["tech_vs_market_63d", "sector_breadth_positive_63d"],
           falsification_conditions=["high tech leadership routinely coincides with broad breadth"],
           false_positive_risk="tech is a large index weight; mechanical overlap", expected_horizon="weeks-months",
           why_not_beta="breadth quality of an advance, not long-equity beta",
           screen_regimes=["growth_risk_on"]),
        _H("H10", "breadth_rotation", "Broad cyclical tilt sustains broadening",
           "Rising cyclical_vs_defensive_63d with broad breadth (sector_breadth_positive_63d>0.6) "
           "marks broadening_cyclical persistence (the rotation is durable, not a one-day blip).",
           "A broad cyclical bid reflects real cycle improvement.",
           required_datasets=["sector_etf"],
           feature_dependencies=["cyclical_vs_defensive_63d", "sector_breadth_positive_63d"],
           falsification_conditions=["broad cyclical tilt does not persist beyond a few days"],
           false_positive_risk="rotation chops at inflections (legacy lesson)", expected_horizon="weeks",
           why_not_beta="about rotation durability, not value beta", screen_regimes=["broadening_cyclical"]),
        _H("H11", "breadth_rotation", "Dispersion spikes at transitions",
           "sector_dispersion_63d is elevated around primary-regime transitions vs the regime interiors.",
           "Leadership churns when the macro state is changing.",
           required_datasets=["sector_etf"], feature_dependencies=["sector_dispersion_63d"],
           falsification_conditions=["dispersion no higher near transitions"],
           false_positive_risk="dispersion driven by single-sector shocks", expected_horizon="days-weeks",
           why_not_beta="dispersion is not a directional bet", screen_regimes=[]),
        # --- credit_stress_proxy --------------------------------------------- #
        _H("H12", "credit_stress_proxy", "Price proxy leads OAS PIT",
           "On the 2023+ overlap, hyg_tlt_relative_63d deteriorates BEFORE hy_oas_change_20d widens "
           "(the price proxy leads the spread).",
           "Liquid ETF prices reprice credit faster than OAS index marks.",
           required_datasets=["tiingo_etf", "alfred_oas"],
           feature_dependencies=["hyg_tlt_relative_63d", "hy_oas_change_20d"],
           falsification_conditions=["proxy lags or is contemporaneous with OAS",
                                     "no lead on the 2023+ overlap window"],
           false_positive_risk="short overlap (2023+) -> tiny sample", expected_horizon="days",
           why_not_beta="lead-lag of two credit measures, not credit beta",
           screen_regimes=[], pit_dependency="pit"),
        _H("H13", "credit_stress_proxy", "Proxy sees stress OAS PIT cannot",
           "hyg_drawdown captures the COVID-2020, 2022 and March-2023 credit-stress episodes that the "
           "OAS PIT layer (2023-06+) does not cover.",
           "A price proxy has the long history the PIT spread lacks.",
           required_datasets=["tiingo_etf"], feature_dependencies=["hyg_drawdown"],
           falsification_conditions=["hyg_drawdown stays shallow in those episodes"],
           false_positive_risk="drawdown also reflects rate moves, not pure credit", expected_horizon="event-driven",
           why_not_beta="coverage complement, not a position", screen_regimes=[], pit_dependency="labelled_non_pit_proxy"),
        _H("H14", "credit_stress_proxy", "Credit-vol joint stress",
           "hyg_vs_shy_relative turning negative co-occurs with rising vix_level (credit risk-off and vol "
           "spike happen together).",
           "Credit and vol are two faces of the same risk-off impulse.",
           required_datasets=["tiingo_etf", "cboe_vix"], feature_dependencies=["hyg_vs_shy_relative", "vix_level"],
           falsification_conditions=["credit risk-off and vol spikes are uncorrelated"],
           false_positive_risk="both proxy risk; near-tautological", expected_horizon="days",
           why_not_beta="joint condition, not a single risk premium", screen_regimes=["volatility_shock"]),
        # --- volatility_compression_expansion -------------------------------- #
        _H("H15", "volatility_compression_expansion", "Term-structure compression precedes vol",
           "vix_term_structure_slope compressing toward 0/negative precedes vix_level expansion.",
           "A flattening/inverting term structure signals near-dated stress building.",
           required_datasets=["cboe_vix"], feature_dependencies=["vix_term_structure_slope", "vix_level"],
           falsification_conditions=["compression not followed by expansion more than chance"],
           false_positive_risk="slope compresses in many benign calm spells", expected_horizon="days-weeks",
           why_not_beta="precursor ordering, not a vol-carry trade", screen_regimes=["volatility_shock"]),
        _H("H16", "volatility_compression_expansion", "Calm + low dispersion precedes dispersion expansion",
           "Sustained low vix_level AND low sector_dispersion_63d (compression) precedes a LARGER subsequent "
           "rise in sector_dispersion_63d (measured as dispersion change, NOT returns).",
           "Compressed vol and uniform sectors are an unstable equilibrium.",
           required_datasets=["cboe_vix", "sector_etf"], feature_dependencies=["vix_level", "sector_dispersion_63d"],
           falsification_conditions=["compression not followed by larger dispersion expansion"],
           false_positive_risk="calm can persist for very long", expected_horizon="weeks",
           why_not_beta="dispersion dynamics, not a short-vol position", screen_regimes=["sideways_choppy"]),
        # --- reflation_sequence ---------------------------------------------- #
        _H("H17", "reflation_sequence", "Reflation precedes inflation in time",
           "early_cycle_reflation reliably precedes inflation_commodity in calendar order within a cycle "
           "(reflation days cluster earlier than inflation days).",
           "Recovery normalises rates first, then overheats into inflation.",
           required_datasets=["composite", "sector_etf"],
           feature_dependencies=["cyclical_vs_defensive_63d", "dgs10_change_20d", "breakeven_5y_change_63d"],
           falsification_conditions=["inflation precedes reflation, or no temporal ordering"],
           false_positive_risk="one cycle in sample (2020-2026) -> weak generality", expected_horizon="months",
           why_not_beta="sequence claim, not an inflation tilt", screen_regimes=["early_cycle_reflation", "inflation_commodity"]),
        _H("H18", "reflation_sequence", "Reflation is base-rate dependent",
           "The same cyclical leadership is early_cycle_reflation only when rates rise from a LOW base "
           "(dgs10_level<4); identical leadership at a HIGH rate base is NOT reflation.",
           "Early-cycle reflation requires policy room; high-rate cyclical strength is a different state.",
           required_datasets=["fred_rates", "sector_etf"],
           feature_dependencies=["dgs10_level", "dgs10_change_20d", "cyclical_vs_defensive_63d"],
           falsification_conditions=["reflation label fires identically at high and low rate bases"],
           false_positive_risk="4.0 cutoff is arbitrary", expected_horizon="months",
           why_not_beta="state definition depends on the rate REGIME, not rate beta",
           screen_regimes=["early_cycle_reflation"]),
        # --- crowding_bubble_precursor --------------------------------------- #
        _H("H19", "crowding_bubble_precursor", "Euphoria is narrow and clustered",
           "bubble-like conditions (high tech_vs_market_63d, negative rsp_spy_relative_63d, very low vix_level) "
           "are rare and cluster in time, and are distinct from growth_risk_on.",
           "Euphoric melt-ups are narrow, low-vol and self-reinforcing until they break.",
           required_datasets=["sector_etf", "tiingo_etf", "cboe_vix"],
           feature_dependencies=["tech_vs_market_63d", "rsp_spy_relative_63d", "vix_level"],
           falsification_conditions=["bubble conditions are frequent/diffuse or indistinct from growth_risk_on"],
           false_positive_risk="very rare -> hard to validate", expected_horizon="weeks-months",
           why_not_beta="about leadership NARROWNESS, not long-equity beta",
           screen_regimes=["bubble_euphoria", "growth_risk_on"]),
        _H("H20", "crowding_bubble_precursor", "Crowding needs options skew to confirm",
           "Extreme tech_vs_market_63d with falling sector_breadth_positive_63d is a crowding precursor, but "
           "the PRICE-ONLY version is incomplete; confirming requires options skew (not yet available).",
           "True crowding shows in option positioning (skew/gamma), not only in price breadth.",
           required_datasets=["sector_etf", "options_vol_surface"],
           feature_dependencies=["tech_vs_market_63d", "sector_breadth_positive_63d", "skew_25d_spx"],
           falsification_conditions=["price-only crowding signal is already sufficient (skew adds nothing)"],
           false_positive_risk="price breadth alone is mechanically tech-weighted", expected_horizon="weeks",
           why_not_beta="positioning/crowding, not beta", screen_regimes=["bubble_euphoria"],
           paid_data=True, pit_dependency="pit"),
    ]
    for h in hyps:
        h.validate()
    return hyps
