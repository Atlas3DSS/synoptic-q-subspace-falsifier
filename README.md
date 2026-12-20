# Synoptic Q Subspace Falsifier

**Scope: thank, replicate, falsify, label. Nothing else.**

This repository provides a pre-registered, pure-stdlib quantitative philology harness for testing published source-dependency hypotheses on the Synoptic Gospels (Matthew, Mark, Luke, with John as outgroup) using open-license Koine Greek texts.

It makes **zero theological, historical-truth, or ideological claims**. Every published scholarly family is credited symmetrically and evaluated against identical mathematical observables, register controls, and pericope-block bootstrap nulls. All outputs are strictly numerical tables, confidence intervals, confound flags, and mechanical cell labels (`CONSISTENT_WITH_OBSERVABLE`, `DISFAVORED_BY_OBSERVABLE`, `UNDERDETERMINED_OR_CONFOUNDED`, `FALSIFIED_STRICT_VERSION`).

---

## Acknowledgments and Scholarly Lineage

This harness builds directly on two centuries of philological and statistical work across all competing traditions of Synoptic scholarship:

| Hypothesis Family | Directed Dependency Graph | Primary Works Credited |
|---|---|---|
| **Two-Source / Four-Document (2SH/4DH)** | `Mk -> Mt`, `Mk -> Lk`, `Q -> Mt`, `Q -> Lk` (`+M`, `+L`) | C. H. Weisse (1838); H. J. Holtzmann (1863); B. H. Streeter (1924); J. S. Kloppenborg (2000, ISBN `9780800626013`) |
| **Farrer-Goulder-Goodacre (FH)** | `Mk -> Mt`, `Mk -> Lk`, `Mt -> Lk` (no Q) | A. Farrer (1955); M. D. Goulder (1989, ISBN `9781850751043`); M. Goodacre (2002, ISBN `9781563383342`) |
| **Two-Gospel / Griesbach (2GH)** | `Mt -> Lk`, `{Mt, Lk} -> Mk` (no Q) | J. J. Griesbach (1789); W. R. Farmer (1964) |
| **Matthean Posteriority / Wilke (MPH)** | `Mk -> Lk`, `{Mk, Lk} -> Mt` (no Q; Garrow conflation variant) | C. G. Wilke (1838); R. K. MacEwen (2015, ISBN `9780567364340`); A. Garrow (2016, *NTS* 62(2):207-226, `doi:10.1017/S0028688515000454`) |
| **Augustinian** | `Mt -> Mk -> Lk` | Augustine (c. 400 CE); B. C. Butler (1951) |
| **Multi-Stage / Proto-Gospel** | Intermediate written strata (`Proto-Mk`, `Proto-Mt`, recensions) | M.-E. Boismard et al. (1972); P. Rolland (1984); D. Burkett (2004, ISBN `9780567025401`) |
| **Oral / Memory-Tradition** | Shared oral performance and eyewitness memory substrate | J. D. G. Dunn (2003); T. C. Mournet (2005, ISBN `3161484541`); R. Bauckham (2006/2017, ISBN `9780802874313`) |

Prior quantitative and computational benchmarks explicitly credited and replicated/extended here:
- A. M. Honore (1968), *NovT* 10(2/3):95-147 (`doi:10.1163/156853668X00084`)
- C. E. Carlston & D. A. Norlin (1971), *HTR* 64(1):59-78 (`doi:10.1017/S0017816000018034`); (1999) *NovT* 41:108-123
- R. Morgenthaler (1971), *Statistische Synopse*
- P. Buneman (1971), *The recovery of trees from measures of dissimilarity*, Edinburgh Univ. Press, pp. 387-395
- F. Neirynck (1974), *The Minor Agreements*
- D. L. Mealand (1995), *LLC* 10(3):171-182 (`doi:10.1093/llc/10.3.171`); (2011), *NTS* 57(4):483-507 (`doi:10.1017/S002868851100018X`)
- A. J. M. Linmans (1998), *LLC* 13(1):1-13 (`doi:10.1093/llc/13.1.1`)
- M. Goodacre (1998), *NTS* 44(1):45-58 (`doi:10.1017/S0028688500016349`)
- S. C. Carlson (2001), *NTS*; Synoptic Problem Website (`hypotyposeis.org`)
- A. Abakuks (2006) *JRSS-A* 169(1):49-60; (2007) *JRSS-A* 170(3):841-850; (2012) *JRSS-A* 175(4):959-975; (2014) *The Synoptic Problem and Statistics* (CRC Press, ISBN `9781466572010`)
- S. Robert-Hayek, J. Istas, F. M. Rey (2023), *CHR 2023*, CEUR-WS Vol. 3558

---

## Pre-Registered Observables and Confound Guardrails

All thresholds and hypothesis mappings are frozen pre-data in [`evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json`](evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json). Under strict `author != auditor` separation, the project initiator's informal pre-data intuition is logged inside the pre-registration with **`audit_weight = 0.0`**.

1. **O1: Triple-Tradition (TT) Markan Lemma Retention Coupling.** Length/pericope-stratified Mantel-Haenszel odds ratio and mutual information of binary Markan content-lemma retention `(I_Mt, I_Lk)` with pericope-block bootstrap `99% CI`.
2. **O2: Non-Trivial Minor Agreements (MA).** Shared `Mt+Lk` content lemmas absent from `Mk` in TT pericopes vs an independent-redaction pericope-permutation null.
3. **O3: Double-Tradition (DT) Verbatim Runs and Order.** Distribution of maximal consecutive exact Greek lemma runs (`p50`, `p90`, `max`, pericopes with runs `>= 8` lemmas vs within-pericope shuffled-order null) alongside Kendall-tau parallel pericope order in DT vs TT.
4. **O4: Register-Controlled Redactional Vocabulary Bleed.** Out-of-pericope smoothed log-odds profile of `Mt`-unique (`M`) vs `Lk`-unique (`L`) vocabulary scored on `Lk DT` and `Mt DT` **strictly stratified by discourse register** (`sayings_direct` vs `narrative`) to control for the Linmans (1998) register confound.
5. **O5: Buneman (1971) 4-Point Tree-Additivity Residual.** Exact 4-point condition `Delta = (s1 - s2) / s1` over Jensen-Shannon content-lemma distances on `{Mt, Mk, Lk, Jn}` with chapter-block bootstrap `99% CI`.
6. **O6: Confound & Edition Sensitivity Audit.** Mandatory reporting of register imbalance, function-word exclusion, pericope autocorrelation, unobserved-latent-node identifiability limits, and cross-edition stability (`MorphGNT/SBLGNT` CC-BY 4.0 vs `Nestle 1904` Public Domain).

---

## Measured Results on Open Koine Greek Corpora (SBLGNT + Nestle 1904)

Bundled strictly as numerical outputs and mechanical cell labels in [`evidence/synoptic_real_greek_results_01.json`](evidence/synoptic_real_greek_results_01.json) (`sha256=944d7427`, `B=2000` pericope-block bootstrap/permutation resamples, `seed=20261219`, `258` deduplicated non-infancy Aland pericopes: `128` TT, `47` DT, `22` M-only, `37` L-only). No Greek corpus files are redistributed; upstream input SHA-256 hashes are recorded in the JSON.

### Summary of Measured Observables (Non-Infancy Strict, `SBLGNT` vs `Nestle 1904`)

| Observable | `SBLGNT` (`MorphGNT`) | `Nestle 1904` (PD) | Delta (`SBL - N1904`) | Confound / Methodological Note |
|---|---:|---:|---:|---|
| **O1: TT Markan retention Mantel-Haenszel OR** (`99% CI`) | `4.2889` (`[3.255, 5.745]`) | `4.3405` (`[3.311, 5.817]`) | `-0.0516` | Confound: does not separate direct Mt/Lk coupling from shared Markan narrative salience. |
| **O2: Non-trivial Minor Agreements** (`obs` vs null mean, `z`) | `631` vs `121.1` (`z = +40.61`, `p = 0.0005`) | `628` (`z = +40.71`, `p = 0.0005`) | `-0.097 z` | Confound: pools direct copying, Mark-Q overlap, and early scribal harmonization. |
| **O3: DT exact Greek lemma runs** (`p50 / p90 / max`, `>=8` count) | `7 / 26 / 31`, `19/47` (`22.24%` in `>=6`, `p = 0.0005`) | `19/47` (`p = 0.0005`) | `0` pericopes | TT Mt-Lk runs `>=6` are `8.48%` (`2.62x` lower than DT). |
| **O3: Parallel pericope-order `Kendall tau`** (`DT` vs `TT`) | `DT = 0.3636` vs `TT = 0.7197` | identical | `0.0000` | High DT verbatim runs coexist with half the pericope-order correlation of TT. |
| **O4: Register-controlled `M - L` midpoint** (`99% CI`) | `-0.1413` (`[-0.272, -0.015]`) | `-0.1503` (`[-0.282, -0.015]`) | `+0.0090` | **Confound flagged:** `Lk_DT = -0.210` reflects Lukan self-style (`M->Lk` bleed absent); `Mt_DT = -0.073` (`99% CI [-0.228, +0.067]` straddles `0`). Needs balanced-N cross-author-only split in v1.1. |
| **O5: Buneman 4-point residual `Delta`** (`{Mt, Mk, Lk, Jn}`, `99% CI`) | `0.0349` (`[0.0001, 0.0529]`) | `0.0374` (`[0.0001, 0.0510]`) | `-0.0025` | Implied split `Mt\|Lk // Mk\|Jn` in `75.55%` of chapter bootstraps (`Mt\|Mk // Lk\|Jn` `23.05%`); CI lower bound sits on `0.0001`. |
| **O6: Cross-edition label agreement** (`35` cells) | `35/35` identical | `35/35` identical | `0` flips | Edition choice (`SBLGNT` vs `Nestle 1904`) does not alter any cell label. |

### Mechanical Pre-Registered Cell Labels (`35/35` Identical Across Both Editions)

| Hypothesis | `O1` TT Coupling | `O2` Minor Agrmts | `O3` DT Verbatim | `O4` Reg. Bleed | `O5` Buneman |
|---|---|---|---|---|---|
| `H1_2SH_4DH` (strict independent) | `FALSIFIED_STRICT_VERSION` | `FALSIFIED_STRICT_VERSION` | `CONSISTENT` | `DISFAVORED` | `CONSISTENT` |
| `H2_FARRER_GOULDER_GOODACRE` | `CONSISTENT` | `CONSISTENT` | `CONSISTENT` | `DISFAVORED` | `UNDERDETERMINED` |
| `H3_TWO_GOSPEL_GRIESBACH` | `CONSISTENT` | `CONSISTENT` | `CONSISTENT` | `UNDERDETERMINED` | `DISFAVORED` |
| `H4_MATTHEAN_POSTERIORITY` | `CONSISTENT` | `CONSISTENT` | `CONSISTENT` | `CONSISTENT` *(see O4 confound)* | `UNDERDETERMINED` |
| `H5_AUGUSTINIAN` | `CONSISTENT` | `CONSISTENT` | `CONSISTENT` | `UNDERDETERMINED` | `UNDERDETERMINED` |
| `H6_MULTISTAGE_PROTO_GOSPEL` | `UNDERDETERMINED` | `UNDERDETERMINED` | `CONSISTENT` | `UNDERDETERMINED` | `UNDERDETERMINED` |
| `H7_ORAL_MEMORY_TRADITION` (strict oral-only) | `UNDERDETERMINED` | `UNDERDETERMINED` | `FALSIFIED_STRICT_VERSION` | `DISFAVORED` | `UNDERDETERMINED` |

*(Abbreviated table labels map directly to the full schema strings in `evidence/synoptic_real_greek_results_01.json`. No theological or historical verdict is asserted; cells marked with explicit confound notes identify exact v1.1 falsification targets: Markan salience null for `O1`, harmonization stratification for `O2`, and balanced-N cross-author-only scoring for `O4`.)*

---

## Deep Replication and Verification

### 1. Run Unit Tests and Planted-Truth Calibration (Zero Dependencies)

```bash
python3 -m unittest discover -s tests -v
python3 synoptic_falsifier.py --smoke
```

### 2. Run on Open-License Koine Greek Corpora

Expected open-license inputs (not redistributed in this repository; fetch directly from upstream with full upstream attribution):
- **MorphGNT / SBLGNT** (`https://github.com/morphgnt/sblgnt`, text CC-BY 4.0, morphology CC-BY-SA): `61-Mt-morphgnt.txt`, `62-Mk-morphgnt.txt`, `63-Lk-morphgnt.txt`, `64-Jn-morphgnt.txt`
- **Edition sensitivity control**: Nestle 1904 Public Domain (`https://github.com/biblicalhumanities/nestle1904`)
- **Pericope alignment index**: JSON list of `{id, mt, mk, lk}` verse ranges (e.g. derived from Aland pericope numbering)

```bash
python3 synoptic_falsifier.py \
  --morphgnt-dir /path/to/sblgnt \
  --synopsis-json /path/to/pericope_alignments.json \
  --n-boot 2000 \
  --seed 20261219 \
  --out results_sblgnt.json
```

### 3. Verify Provenance Checksums

```bash
sha256sum -c provenance/SHA256SUMS.txt
```

## License

`MITNC-1.0` (see [`LICENSE`](LICENSE)). Upstream Greek corpora retain their respective open licenses (CC-BY 4.0 / CC-BY-SA / Public Domain).
