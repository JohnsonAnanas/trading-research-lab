# Steps 114-118 — Non-PnL Falsification of the Top-5

> ⚠️ **Réfutation structurelle. AUCUN rendement forward, PnL, Sharpe, CAGR.** On cherche à TUER les
> idées faibles avant tout backtest. Données : panel strict + timeline v4. JSON :
> `step114_118_falsification.json`.

## H13 (credit proxy voit les stress que l'OAS PIT rate) — **PASS**

| fenêtre | HYG drawdown min | OAS PIT dispo |
|---|---|---|
| COVID 2020 | −22.4 % | non |
| rates 2022 | −19.6 % | non |
| banking 2023 | −17.4 % | non |

Le proxy se détériore profondément dans **les 3** fenêtres, où l'**OAS PIT est absent** → il comble
réellement la lacune. **Réserve** : ces stress font aussi spiker le VIX → la **distinction vs VIX**
n'est pas établie, et il n'y a que **3 épisodes** (petit échantillon). → survit, mais **WATCH** en
décision.

## H11 (la dispersion sectorielle pique aux transitions) — **KILL**

Médiane `sector_dispersion_63d` aux transitions = **0.0586** vs intérieur des régimes = **0.0628**.
La dispersion est **plus basse** (pas plus haute) aux transitions → **hypothèse réfutée**. La
dispersion ne marque pas les transitions dans ces données.

## H04 (vrais régimes plus persistants que no_clear_signal) — **KILL**

Run médian `growth_risk_on` = **2** jours vs `no_clear_signal` = **3** jours. Le **fallback est
PLUS persistant** que le « vrai » régime → **hypothèse réfutée**. growth bascule souvent autour des
seuils crédit/vol tandis que no_clear s'installe dans de longues plages ambiguës.

## H09 (tech étroit + breadth faible = état distinct) — **PASS**

**120 jours** (7.4 %) avec `tech_vs_market_63d > 0.05` ET `sector_breadth_positive_63d < 0.5`,
répartis sur **plusieurs labels** : no_clear 63, growth 33, volatility_shock 15, recession 7,
inflation 2. → ce n'est **pas** un simple relabel d'un régime existant : c'est un **état transverse
distinct** (crowding), basé breadth (pas VIX/SPY). Survit.

## H07 (commodity = inflation seulement si l'énergie confirme) — **PASS**

Parmi les jours `commodity_return_63d > 0.05` : part étiquetée `inflation_commodity` **avec**
confirmation énergie = **0.492** vs **sans** = **0.333**. La confirmation **ajoute** du signal
inflation → la commodity seule est plus bruitée. Survit.

## Bilan

**2 KILL (H11, H04)** réfutées par la structure · **3 survivent (H13 WATCH, H09 PASS, H07 PASS)**.
La réfutation non-PnL a fait son travail : tuer 40 % des « meilleures » idées **sans regarder la
performance**.
