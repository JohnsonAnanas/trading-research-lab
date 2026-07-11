# Lab Architecture Questions

_DRAFT_V1 — 2026-06-08. Les questions à **trancher avant de coder**. On ne répond pas
toutes ici ; on les pose proprement, on note les options et un penchant initial informé
par le legacy. L'objectif : éviter que le code redevienne « un tas de scripts » (c'est ce
qu'est en partie devenu le legacy : 116 reports, 55 docs, `_pytest_tmp*` partout, 2 copies
du projet)._

## Format

Chaque question : **options → penchant initial → pourquoi → à décider en 45C/ultérieur**.

---

### Q1. Monorepo ou modules séparés ?
- Options : monorepo unique / packages séparés (data, research, execution).
- **Penchant** : monorepo modulaire (un repo, des packages internes clairs).
- Pourquoi : un lab solo gagne en cohérence ; la séparation se fait par **frontières de
  modules**, pas par repos. Le legacy mélangeait tout dans `whale_trader/` — frontières à
  reposer.

### Q2. Base de données unique ou data lake ?
- Options : une DB relationnelle / un data lake (fichiers) / hybride.
- **Penchant** : hybride — **lake de fichiers** (parquet) pour la donnée brute/features
  volumineuses + **DB légère** (catalogue/métadonnées/résultats d'expériences).
- Pourquoi : le legacy a multiplié les `.db` SQLite par phase (phase13, phase15, phase16…)
  → isolation OK mais éparpillement. Un catalogue central + lake serait plus propre.

### Q3. Format de stockage : parquet / csv / sqlite / postgres ?
- Options et usages :
  - **Parquet** : séries temporelles & features (colonnaire, compressé, rapide). Penchant fort.
  - **CSV** : échanges/petits outputs lisibles seulement.
  - **SQLite** : métadonnées locales, catalogue (zéro setup).
  - **Postgres** : si multi-utilisateur/concurrence (pas nécessaire au début).
- **Penchant** : parquet (data) + SQLite (catalogue) au démarrage, Postgres seulement si besoin.

### Q4. Ingestion : batch ou streaming ?
- Options : batch planifié / streaming temps réel / hybride.
- **Penchant** : **batch** pour la recherche (EOD suffit) ; streaming réservé à une
  éventuelle couche exécution future.
- Pourquoi : la recherche se fait sur données EOD/historiques ; le streaming est une
  complexité prématurée (le legacy était batch EOD, c'était le bon choix).

### Q5. Comment gérer le point-in-time ?
- Le problème central d'un lab honnête. Options : vintages (ALFRED), snapshots datés,
  bitemporal (valid_time + knowledge_time).
- **Penchant** : modèle **bitemporel** sur les données fondamentales/macro/estimates ;
  stocker `as_of_date` systématiquement.
- Pourquoi : sans ça, lookahead garanti (cf [`../03_research_protocol/backtest_standards.md`](../03_research_protocol/backtest_standards.md)).

### Q6. Métadonnées / provenance des sources ?
- Options : aucune / colonnes ad hoc / catalogue de provenance (source, fetch_time,
  version, transformation).
- **Penchant** : **catalogue de provenance obligatoire** — toute donnée trace sa source,
  sa date de fetch et ses transformations.
- Pourquoi : auditer un signal exige de remonter à la donnée brute.

### Q7. Versioning des datasets ?
- Options : pas de versioning / git-lfs / DVC / partitions datées immuables.
- **Penchant** : **partitions datées immuables** (append-only) + hash de contenu ; DVC à
  évaluer.
- Pourquoi : reproductibilité d'un backtest = figer la donnée exacte utilisée.

### Q8. Versioning des expériences ?
- Options : convention de nommage (legacy : `stepNN_*`) / registre d'expériences /
  MLflow-like.
- **Penchant** : **registre d'expériences** (id, hypothèse, données@version, params,
  résultats, gate) plutôt que la convention `stepNN` qui a explosé en 116 rapports.
- Pourquoi : retrouver, comparer, et ne pas re-tester une impasse.

### Q9. Séparer research et execution ?
- Options : même base / frontière stricte.
- **Penchant** : **frontière stricte**. La recherche ne doit jamais pouvoir déclencher un
  ordre. (Le legacy l'imposait : « paper-track jamais lancé par daily-ops », DB runtime
  isolée — bonne pratique à garder.)

### Q10. Comment auditer un signal ?
- Exigence : depuis une décision, remonter à la feature → à la donnée brute → à la source.
- **Penchant** : chaque signal porte un **lineage** (data version, feature def, params).
- Pourquoi : sans audit, on ne peut pas distinguer edge réel et bug.

### Q11. Comment produire des rapports lisibles ?
- Options : markdown généré (legacy) / notebooks / dashboard.
- **Penchant** : **markdown généré** versionné (le legacy le faisait bien : verdicts
  chiffrés clairs) + éventuellement un dashboard read-only plus tard.
- Pourquoi : un rapport doit être lisible, diffable, archivable.

### Q12. Comment éviter le « tas de scripts » ?
- Le risque #1 (le legacy y a partiellement succombé : 2 copies, scripts `.bat`/`.ps1`
  dispersés, `_pytest_tmp*`, `.tmp`).
- **Penchant** : (a) un seul point d'entrée CLI/API ; (b) pas de scripts one-shot non
  versionnés ; (c) tests + structure de packages imposée ; (d) un registre d'expériences
  au lieu de fichiers `stepNN` qui prolifèrent.

---

## Méta-décisions à prendre en priorité (Step 45C+)

1. **Point-in-time** (Q5) — le choix le plus structurant ; tout en dépend.
2. **Stockage & versioning** (Q3, Q7) — figer la donnée pour la reproductibilité.
3. **Registre d'expériences** (Q8) — éviter la prolifération `stepNN`.
4. **Frontière research/execution** (Q9) — sécurité by design.

Le reste peut se décider en avançant. **Aucune de ces décisions ne se prend en codant** —
elles se prennent en écrivant le [`future_system_blueprint.md`](future_system_blueprint.md).
