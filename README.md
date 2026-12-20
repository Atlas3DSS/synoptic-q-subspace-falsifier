# Synoptic Q Subspace Falsifier

**Scope: thank, replicate, falsify, label. Nothing else.**

---

## Plain-English Overview

- **Who:** Maintained by Atlas 3D Support Solutions (`Atlas3DSS`) for computational philologists, biblical scholars, and statisticians who want an auditable, zero-dependency implementation of classical quantitative Synoptic Problem tests.
- **What:** A pre-registered, pure Python standard-library harness (`synoptic_falsifier.py`) that evaluates seven published source-dependency hypothesis families for the Synoptic Gospels (Matthew, Mark, Luke, with John as outgroup) against six pre-registered mathematical observables (`O1`-`O6`). Outputs are strictly numerical tables, pericope-block bootstrap confidence intervals, confound flags, and mechanical cell labels (`CONSISTENT_WITH_OBSERVABLE`, `DISFAVORED_BY_OBSERVABLE`, `UNDERDETERMINED_OR_CONFOUNDED`, `FALSIFIED_STRICT_VERSION`).
- **Where:** Runs locally on any standard CPU workstation using open-license Koine Greek corpora (`MorphGNT/SBLGNT` and `Nestle 1904`) and an Aland pericope alignment table. Frozen pre-registration and measured JSON outputs live under [`evidence/`](evidence/).
- **When:** Pre-registration (`SYNOPTIC-Q-SUBSPACE-FALSIFIER-01`, v1.0.0) was locked before corpus evaluation on `2026-12-20T07:08:00Z` (`audit_weight = 0.0` for informal author prior). Measured results cover `B = 2000` resamples (`seed = 20261219`) across both Greek editions.
- **Why:** Quantitative Synoptic studies often mix scoring choices, register confounds, or edition differences without pre-registered falsification criteria. Freezing thresholds before touching the Greek text and publishing every confound flag makes each hypothesis family testable on identical footing.
- **What-Not:** This repository makes **zero theological, historical-truth, or ideological claims**. It does not redistribute copyrighted or upstream Greek text corpora, does not prove or disprove the historical existence of any lost document, and does not assert a single winning Synoptic solution.

---

## Target System, Data Provenance & How to Reproduce

### System Requirements

| Component | Requirement |
|---|---|
| Operating System | Linux, macOS, or Windows (tested on Linux x86_64) |
| Python | `>=3.10` (verified on Python `3.12.3`) |
| Runtime Dependencies | None (pure Python standard library; see [`pyproject.toml`](pyproject.toml) and [`requirements.txt`](requirements.txt)) |
| Hardware | Any single-core CPU; GPU not required (< 2 s for unit tests and synthetic calibration; < 30 s for `B = 2000` full-corpus runs) |

### Data Provenance & Limitations

No neural weights or learned training datasets are used. All computations run deterministically on external open-license Greek corpora (not redistributed in this repository; upstream file SHA-256 digests are pinned in [`evidence/synoptic_real_greek_results_01.json`](evidence/synoptic_real_greek_results_01.json)):

- **Primary corpus:** MorphGNT / SBLGNT (`https://github.com/morphgnt/sblgnt`, text CC-BY 4.0, morphology CC-BY-SA): `61-Mt-morphgnt.txt`, `62-Mk-morphgnt.txt`, `63-Lk-morphgnt.txt`, `64-Jn-morphgnt.txt`.
- **Edition-sensitivity control:** Nestle 1904 Greek New Testament (`https://github.com/biblicalhumanities/nestle1904`, Public Domain).
- **Pericope alignment index:** Derived from the Aland Gospel Synopsis Pericope Reference Index (`https://github.com/cbop-dev/aland-gospel-synopsis`) formatted as a JSON list of `{id, mt, mk, lk}` verse ranges. The strict non-infancy benchmark uses `258` deduplicated non-infancy pericopes (`128` TT, `47` DT, `22` M-only, `37` L-only); the full all-Aland run is archived alongside it in [`evidence/synoptic_real_greek_results_01.json`](evidence/synoptic_real_greek_results_01.json).

**Explicit Methodological Limitations:**
1. **Latent-node identifiability:** Unobserved sources (such as Q or Proto-Mark) cannot be observed directly; only conditional retention coupling, exact lemma runs, directional vocabulary bleed, and 4-point dissimilarity residuals are measured.
2. **O1 salience confound:** Mantel-Haenszel Markan retention coupling (`OR = 4.2889` on SBLGNT) does not separate direct Matthew-Luke copying from shared Markan narrative salience (targeted for a salience null in v1.1).
3. **O2 harmonization confound:** Non-trivial Minor Agreements (`631` vs null `121.1`, `z = +40.61`) pool direct copying, Mark-Q overlap, and early scribal harmonization (targeted for harmonization stratification in v1.1).
4. **O4 self-style confound:** Register-controlled `M - L` midpoint (`-0.1413`, `99% CI [-0.272, -0.015]`) reflects Lukan self-style (`Lk_DT = -0.210`; `M -> Lk` bleed absent) while `Mt_DT = -0.073` (`99% CI [-0.228, +0.067]`) straddles `0`. Balanced-N cross-author-only scoring is required in v1.1.
5. **O5 tree-residual bound:** The Buneman 4-point residual 99% CI lower bound sits at `0.0001`, so tree conflict is statistically indistinguishable from near-zero under chapter-block resampling.
6. **Shared background and autocorrelation:** Shared Septuagint (LXX) vocabulary is an unmodeled background source; pericope autocorrelation is controlled via pericope-block and chapter-block bootstrapping rather than i.i.d. token assumptions.

### Install, Test, and Verify

```bash
# 1. Clone and optionally install in editable mode (zero third-party packages)
git clone https://github.com/Atlas3DSS/synoptic-q-subspace-falsifier.git
cd synoptic-q-subspace-falsifier
python3 -m pip install -r requirements.txt
python3 -m pip install --no-deps -e .

# 2. Run offline unit tests and deterministic planted-truth calibration
python3 -B -m unittest discover -s tests -v
python3 -B synoptic_falsifier.py --smoke

# 3. Verify tracked file SHA-256 checksums
sha256sum -c provenance/SHA256SUMS.txt
```

### Run on Open-License Koine Greek Corpora

After downloading `61-Mt-morphgnt.txt` through `64-Jn-morphgnt.txt` from MorphGNT/SBLGNT (or converted Nestle 1904) and preparing a pericope alignment JSON (`[{id, mt, mk, lk}, ...]`), execute:

```bash
python3 -B synoptic_falsifier.py \
  --morphgnt-dir /path/to/sblgnt \
  --synopsis-json /path/to/pericope_alignments.json \
  --edition-label SBLGNT_MorphGNT \
  --n-boot 2000 \
  --seed 20261219 \
  --out results_sblgnt.json
```

---

## Technical Reference & Evidence Archive

<details>
<summary><strong>1. Acknowledgments and Scholarly Lineage (7 Hypothesis Families &amp; 11 Quantitative Benchmarks)</strong></summary>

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

</details>

<details>
<summary><strong>2. Pre-Registered Observables and Confound Guardrails (O1-O6)</strong></summary>

All thresholds and hypothesis mappings are frozen pre-data in [`evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json`](evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json). Under strict `author != auditor` separation, the project initiator's informal pre-data intuition is logged inside the pre-registration with **`audit_weight = 0.0`**.

1. **O1: Triple-Tradition (TT) Markan Lemma Retention Coupling.** Length/pericope-stratified Mantel-Haenszel odds ratio and mutual information of binary Markan content-lemma retention `(I_Mt, I_Lk)` with pericope-block bootstrap `99% CI`.
2. **O2: Non-Trivial Minor Agreements (MA).** Shared `Mt+Lk` content lemmas absent from `Mk` in TT pericopes vs an independent-redaction pericope-permutation null.
3. **O3: Double-Tradition (DT) Verbatim Runs and Order.** Distribution of maximal consecutive exact Greek lemma runs (`p50`, `p90`, `max`, pericopes with runs `>= 8` lemmas vs within-pericope shuffled-order null) alongside Kendall-tau parallel pericope order in DT vs TT.
4. **O4: Register-Controlled Redactional Vocabulary Bleed.** Out-of-pericope smoothed log-odds profile of `Mt`-unique (`M`) vs `Lk`-unique (`L`) vocabulary scored on `Lk DT` and `Mt DT` **strictly stratified by discourse register** (`sayings_direct` vs `narrative`) to control for the Linmans (1998) register confound.
5. **O5: Buneman (1971) 4-Point Tree-Additivity Residual.** Exact 4-point condition `Delta = (s1 - s2) / s1` over Jensen-Shannon content-lemma distances on `{Mt, Mk, Lk, Jn}` with chapter-block bootstrap `99% CI`.
6. **O6: Confound & Edition Sensitivity Audit.** Mandatory reporting of register imbalance, function-word exclusion, pericope autocorrelation, unobserved-latent-node identifiability limits, and cross-edition stability (`MorphGNT/SBLGNT` CC-BY 4.0 vs `Nestle 1904` Public Domain).

</details>

<details>
<summary><strong>3. Measured Results on Open Koine Greek Corpora (SBLGNT + Nestle 1904, B=2000)</strong></summary>

Bundled strictly as numerical outputs and mechanical cell labels in [`evidence/synoptic_real_greek_results_01.json`](evidence/synoptic_real_greek_results_01.json) (`sha256=944d7427`, `B=2000` pericope-block bootstrap/permutation resamples, `seed=20261219`, `258` deduplicated non-infancy Aland pericopes: `128` TT, `47` DT, `22` M-only, `37` L-only). No Greek corpus files are redistributed; upstream input SHA-256 hashes are recorded in the JSON.

#### Summary of Measured Observables (Non-Infancy Strict, `SBLGNT` vs `Nestle 1904`)

| Observable | `SBLGNT` (`MorphGNT`) | `Nestle 1904` (PD) | Delta (`SBL - N1904`) | Confound / Methodological Note |
|---|---:|---:|---:|---|
| **O1: TT Markan retention Mantel-Haenszel OR** (`99% CI`) | `4.2889` (`[3.255, 5.745]`) | `4.3405` (`[3.311, 5.817]`) | `-0.0516` | Confound: does not separate direct Mt/Lk coupling from shared Markan narrative salience. |
| **O2: Non-trivial Minor Agreements** (`obs` vs null mean, `z`) | `631` vs `121.1` (`z = +40.61`, `p = 0.0005`) | `628` (`z = +40.71`, `p = 0.0005`) | `-0.097 z` | Confound: pools direct copying, Mark-Q overlap, and early scribal harmonization. |
| **O3: DT exact Greek lemma runs** (`p50 / p90 / max`, `>=8` count) | `7 / 26 / 31`, `19/47` (`22.24%` in `>=6`, `p = 0.0005`) | `19/47` (`p = 0.0005`) | `0` pericopes | TT Mt-Lk runs `>=6` are `8.48%` (`2.62x` lower than DT). |
| **O3: Parallel pericope-order `Kendall tau`** (`DT` vs `TT`) | `DT = 0.3636` vs `TT = 0.7197` | identical | `0.0000` | High DT verbatim runs coexist with half the pericope-order correlation of TT. |
| **O4: Register-controlled `M - L` midpoint** (`99% CI`) | `-0.1413` (`[-0.272, -0.015]`) | `-0.1503` (`[-0.282, -0.015]`) | `+0.0090` | **Confound flagged:** `Lk_DT = -0.210` reflects Lukan self-style (`M->Lk` bleed absent); `Mt_DT = -0.073` (`99% CI [-0.228, +0.067]` straddles `0`). Needs balanced-N cross-author-only split in v1.1. |
| **O5: Buneman 4-point residual `Delta`** (`{Mt, Mk, Lk, Jn}`, `99% CI`) | `0.0349` (`[0.0001, 0.0529]`) | `0.0374` (`[0.0001, 0.0510]`) | `-0.0025` | Implied split `Mt\|Lk // Mk\|Jn` in `75.55%` of chapter bootstraps (`Mt\|Mk // Lk\|Jn` `23.05%`); CI lower bound sits on `0.0001`. |
| **O6: Cross-edition label agreement** (`35` cells) | `35/35` identical | `35/35` identical | `0` flips | Edition choice (`SBLGNT` vs `Nestle 1904`) does not alter any cell label. |

#### Mechanical Pre-Registered Cell Labels (`35/35` Identical Across Both Editions)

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

</details>

<details>
<summary><strong>4. Repository Layout &amp; Artifact Inventory</strong></summary>

- [`synoptic_falsifier.py`](synoptic_falsifier.py): Pure-stdlib CLI and statistical engine implementing observables `O1`-`O5`, mechanical labeling, and planted-truth smoke calibration.
- [`tests/test_synoptic_falsifier.py`](tests/test_synoptic_falsifier.py): Offline `unittest` suite verifying Greek normalization, Buneman 4-point geometry, consecutive lemma runs, Kendall tau, verse-range expansion, register classification, and deterministic planted-truth separation.
- [`evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json`](evidence/PREREG_SYNOPTIC_Q_SUBSPACE_FALSIFIER_01.json): Pre-data locked study specification, hypothesis predictions, and falsification thresholds.
- [`evidence/synoptic_real_greek_results_01.json`](evidence/synoptic_real_greek_results_01.json): Measured `B = 2000` results across `SBLGNT` (all-Aland and non-infancy strict) and `Nestle 1904` (non-infancy strict) with upstream SHA-256 digests.
- [`provenance/SHA256SUMS.txt`](provenance/SHA256SUMS.txt): SHA-256 verification manifest covering all tracked repository files.
- [`pyproject.toml`](pyproject.toml) / [`requirements.txt`](requirements.txt): Packaging metadata pinning `requires-python = ">=3.10"` and declaring zero third-party runtime dependencies.

</details>

---

## License

`MITNC-1.0` (see [`LICENSE`](LICENSE)). Upstream Greek corpora retain their respective open licenses (CC-BY 4.0 / CC-BY-SA / Public Domain).
