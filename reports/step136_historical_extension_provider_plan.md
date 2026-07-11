# Step 136 — Historical Extension Provider Plan

> ⚠️ But : **plus de cycles, pas plus de paramètres.** Étendre l'historique pour multiplier les
> épisodes H09 indépendants **sans changer la définition** (sinon ce n'est plus H09). Aucun fetch
> ici. Matrice : `step136_provider_matrix.csv`.

## La contrainte qui domine tout : XLC (2018-06)

H09 utilise la **breadth des 11 ETF sectoriels**. Or **XLC (communication services) n'existe que
depuis 2018-06** et **XLRE depuis 2015-10**. ⇒ le panel **11 secteurs** ne peut **pas** remonter
avant **2018-06** sans changer la définition de la breadth. C'est le **plafond dur** de l'historique
H09.

| ce qu'on veut étendre | jusqu'où c'est possible | gain en cycles |
|---|---|---|
| **breadth 11 secteurs (H09)** | **2018-06** (XLC) | + le selloff Q4-2018, COVID-2020, 2022 |
| breadth 9 secteurs (pré-XLC) | ~1999 | GFC 2008, 2011, 2015-16 — **MAIS** = définition différente (9≠11) → **nouvelle hypothèse**, pas H09 |
| SPY/QQQ/credit/vol/macro | 1990-2007 | longs, mais ne lèvent pas la contrainte breadth |

## Sources possibles (par ordre de simplicité)

1. **Tiingo deeper range** — **recommandé** : même pipeline que Step 57 (aucune nouvelle
   architecture), il suffit d'un `start_date` plus ancien (ex. 2018-06). Couvre tous les ETF depuis
   leur inception. Gratuit/freemium, token déjà en place.
2. **Stooq CSV manuel** — fallback hors-ligne (import manuel, cf Step 55) si Tiingo limite la
   profondeur.
3. **Norgate / EOD provider payant** — survivorship-aware, propre, mais **payant** → seulement si
   un edge le justifie (pas maintenant).

## Plan (sans fetch maintenant)

- **Phase A (gratuite, sous GO fetch séparé)** : re-fetch Tiingo des 11 secteurs + ETF à partir de
  **2018-06**, **même schéma**, pour étendre le panel H09 de ~1.5 an (ajoute Q4-2018). Petit gain
  en épisodes, mais réel et **sans retuning**.
- **Phase B (décision séparée)** : si on veut les cycles 2008/2011/2015, il faut **redéfinir** la
  breadth (9 secteurs) → ce serait une **nouvelle hypothèse pré-enregistrée**, pas H09. À ne pas
  confondre.

→ Conclusion : l'extension utile **pour H09** est bornée à **2018-06** (Tiingo, gratuit, même
archi). Au-delà = nouvelle hypothèse. **Aucun fetch sans GO explicite.**
