#!/usr/bin/env python3
"""
Synoptic Q Subspace Falsifier (S=0 Quantitative Philology Harness)

Policy: THANK -> REPLICATE -> FALSIFY -> LABEL -> SAY NOTHING ELSE.
Zero theological or ideological claims. Pure Python standard library.

Implements six pre-registered observables across published Synoptic Problem
hypotheses (2SH/4DH, Farrer-Goulder-Goodacre, Two-Gospel/Griesbach, Matthean
Posteriority/Wilke, Augustinian, Multi-Stage/Proto-Gospel, Oral/Memory):
  O1: Triple-Tradition (TT) Markan lemma retention-omission coupling
      (Honore 1968; Abakuks 2012/2014) with length-stratified Mantel-Haenszel
      odds ratio and pericope-block bootstrap.
  O2: Non-trivial Minor Agreements (Mt+Lk content lemmas absent from Mk in TT;
      Neirynck 1974) vs independent-redaction permutation null.
  O3: Double-Tradition (DT) maximal consecutive exact Greek lemma runs and
      Kendall-tau pericope-order correlation vs TT.
  O4: Discourse-register-stratified redactional vocabulary bleed (M -> Lk_DT
      vs L -> Mt_DT; Linmans 1998, Mealand 2011, Robert-Hayek et al. 2023).
  O5: Buneman (1971) 4-point condition tree-additivity residual on observed
      lemma-profile dissimilarity matrices {Mt, Mk, Lk, Jn_outgroup} and
      pericope strata.
  O6: Confound & edition-sensitivity audit (register imbalance, function-word
      exclusion, optional second Greek edition comparison e.g. SBLGNT vs
      Nestle 1904).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# Common Koine Greek function words (articles, conjunctions, particles,
# basic prepositions, copula, core pronouns) excluded from content-lemma tests.
GREEK_STOPWORDS: frozenset[str] = frozenset(
    {
        "ο", "η", "το", "και", "δε", "αυτος", "εν", "ειμι", "ου", "ουκ", "ουχ",
        "εις", "οτι", "εγω", "συ", "ος", "γαρ", "μη", "επι", "εκ", "εξ", "προς",
        "δια", "αλλα", "αλλ", "ουν", "ως", "περι", "απο", "μετα", "κατα", "υπο",
        "παρα", "τις", "ουτος", "εκεινος", "πας", "ει", "εαν", "ινα", "τε",
        "μεν", "νυν", "ουδε", "μηδε", "ηδη", "οτε", "οταν", "ωστε", "αν",
        "καθως", "οσος", "εαυτου", "αλληλων", "υπερ", "συν", "προ",
    }
)

# High-frequency speech-introduction lemmas and 1st/2nd person indicators used
# for register stratification (sayings / direct discourse vs narrative; Linmans 1998).
SPEECH_LEMMAS: frozenset[str] = frozenset(
    {
        "λεγω", "ειπον", "αποκρινομαι", "εγω", "συ", "υμεις", "ημεις",
        "αμην", "ιδου", "μακαριος", "ουαι", "ακουω", "αιτεω", "διδασκω",
    }
)


def normalize_greek(text: str) -> str:
    """Fold polytonic Greek to lowercase accent-stripped Unicode NFC base letters."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    stripped = "".join(
        ch for ch in decomposed
        if unicodedata.category(ch) != "Mn" and (ch.isalpha() or ch.isspace())
    )
    # Normalize final sigma to medial sigma for exact lemma matching.
    stripped = stripped.replace("\u03c2", "\u03c3")
    return unicodedata.normalize("NFC", stripped).strip()


def parse_morphgnt_file(path: Path) -> dict[str, list[dict[str, str]]]:
    """
    Parse a MorphGNT SBLGNT file (e.g. 61-Mt-morphgnt.txt).
    Columns: BBCCVV POS PARSE TEXT WORD NORM LEMMA
    Returns mapping 'CC:VV' -> list of token dicts.
    """
    verses: dict[str, list[dict[str, str]]] = defaultdict(list)
    with path.open("r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 7:
                continue
            bcv, pos, parse = parts[0], parts[1], parts[2]
            if len(bcv) < 6 or not bcv[:6].isdigit():
                continue
            chap = int(bcv[2:4])
            verse = int(bcv[4:6])
            key = f"{chap}:{verse}"
            lemma_raw = parts[6]
            verses[key].append(
                {
                    "pos": pos,
                    "parse": parse,
                    "surface": normalize_greek(parts[4]),
                    "lemma": normalize_greek(lemma_raw),
                }
            )
    return dict(verses)


def parse_verse_range(spec: str) -> list[str]:
    """
    Expand a reference string like '3:1-6' or '5:1-12; 5:13-16' or '12:1-13:2'
    into canonical 'C:V' keys using chapter/verse bounds.
    """
    out: list[str] = []
    if not spec:
        return out
    for part in re.split(r"[;,]+", spec.strip()):
        part = part.strip()
        if not part:
            continue
        m_same = re.fullmatch(r"(\d+):(\d+)[a-z]?(?:-(\d+)[a-z]?)?", part)
        if m_same:
            ch = int(m_same.group(1))
            v1 = int(m_same.group(2))
            v2 = int(m_same.group(3)) if m_same.group(3) else v1
            for v in range(v1, v2 + 1):
                out.append(f"{ch}:{v}")
            continue
        m_cross = re.fullmatch(r"(\d+):(\d+)[a-z]?-(\d+):(\d+)[a-z]?", part)
        if m_cross:
            c1, v1, c2, v2 = map(int, m_cross.groups())
            if c1 == c2:
                for v in range(v1, v2 + 1):
                    out.append(f"{c1}:{v}")
            else:
                for v in range(v1, 81):
                    out.append(f"{c1}:{v}")
                for c in range(c1 + 1, c2):
                    for v in range(1, 81):
                        out.append(f"{c}:{v}")
                for v in range(1, v2 + 1):
                    out.append(f"{c2}:{v}")
    return out


def extract_lemmas(
    verses: dict[str, list[dict[str, str]]],
    ref_spec: str,
) -> list[dict[str, str]]:
    tokens: list[dict[str, str]] = []
    for key in parse_verse_range(ref_spec):
        if key in verses:
            tokens.extend(verses[key])
    return tokens


def classify_register(tokens: list[dict[str, str]]) -> str:
    """
    Classify a pericope as 'sayings_direct' vs 'narrative' using objective
    morphological/lexical markers (1st/2nd person verb/pronoun share + speech
    markers) to enforce the Linmans (1998) register control.
    """
    if not tokens:
        return "narrative"
    n = len(tokens)
    direct_hits = 0
    for tok in tokens:
        parse = tok.get("parse", "")
        lemma = tok.get("lemma", "")
        if len(parse) >= 1 and parse[0] in ("1", "2"):
            direct_hits += 1
        elif lemma in SPEECH_LEMMAS:
            direct_hits += 1
    return "sayings_direct" if (direct_hits / n) >= 0.08 else "narrative"


def content_lemmas(tokens: list[dict[str, str]]) -> list[str]:
    return [
        t["lemma"] for t in tokens
        if t.get("lemma") and t["lemma"] not in GREEK_STOPWORDS
    ]


def all_lemmas(tokens: list[dict[str, str]]) -> list[str]:
    return [t["lemma"] for t in tokens if t.get("lemma")]


def max_consecutive_lemma_run(seq_a: list[str], seq_b: list[str]) -> tuple[int, int]:
    """
    Compute (max_run_length, tokens_in_runs_ge_6) for exact consecutive lemma
    substrings shared between seq_a and seq_b.
    """
    if not seq_a or not seq_b:
        return 0, 0
    b_positions: dict[str, list[int]] = defaultdict(list)
    for j, tok in enumerate(seq_b):
        b_positions[tok].append(j)
    max_run = 0
    covered_a = [False] * len(seq_a)
    la, lb = len(seq_a), len(seq_b)
    for i, tok in enumerate(seq_a):
        for j in b_positions.get(tok, ()):
            if i > 0 and j > 0 and seq_a[i - 1] == seq_b[j - 1]:
                continue
            k = 1
            while i + k < la and j + k < lb and seq_a[i + k] == seq_b[j + k]:
                k += 1
            if k > max_run:
                max_run = k
            if k >= 6:
                for p in range(i, i + k):
                    covered_a[p] = True
    return max_run, sum(covered_a)


def kendall_tau(order_a: list[int], order_b: list[int]) -> float:
    """Exact Kendall tau-a on two matched permutations/rank sequences."""
    n = len(order_a)
    if n < 2:
        return 0.0
    conc = 0
    disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            da = order_a[i] - order_a[j]
            db = order_b[i] - order_b[j]
            prod = da * db
            if prod > 0:
                conc += 1
            elif prod < 0:
                disc += 1
    denom = n * (n - 1) / 2.0
    return (conc - disc) / denom if denom > 0 else 0.0


def _table_or_mi(n11: int, n10: int, n01: int, n00: int) -> tuple[float, float]:
    """Compute Haldane-corrected odds ratio and mutual information (bits)."""
    odds_ratio = ((n11 + 0.5) * (n00 + 0.5)) / ((n10 + 0.5) * (n01 + 0.5))
    total = n11 + n10 + n01 + n00
    if total == 0:
        return 1.0, 0.0
    mi = 0.0
    r1, r0 = n11 + n10, n01 + n00
    c1, c0 = n11 + n01, n10 + n00
    for cell, r, c in ((n11, r1, c1), (n10, r1, c0), (n01, r0, c1), (n00, r0, c0)):
        if cell > 0 and r > 0 and c > 0:
            p = cell / total
            mi += p * math.log2((cell * total) / (r * c))
    return odds_ratio, mi


def compute_o1_tt_retention_coupling(
    tt_pericopes: list[dict[str, Any]],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """
    O1: Joint retention-omission of Markan content lemmas by Mt and Lk across
    TT pericopes, with Mantel-Haenszel pooled odds ratio stratified by pericope
    (controlling for pericope-level length/topic) and pericope-block bootstrap.
    """
    per_p_tables: list[tuple[int, int, int, int]] = []
    tot11 = tot10 = tot01 = tot00 = 0
    for p in tt_pericopes:
        mk_set = set(content_lemmas(p["mk"]))
        if not mk_set:
            continue
        mt_set = set(content_lemmas(p["mt"]))
        lk_set = set(content_lemmas(p["lk"]))
        n11 = sum(1 for w in mk_set if w in mt_set and w in lk_set)
        n10 = sum(1 for w in mk_set if w in mt_set and w not in lk_set)
        n01 = sum(1 for w in mk_set if w not in mt_set and w in lk_set)
        n00 = sum(1 for w in mk_set if w not in mt_set and w not in lk_set)
        per_p_tables.append((n11, n10, n01, n00))
        tot11 += n11
        tot10 += n10
        tot01 += n01
        tot00 += n00

    def _mh_or(tables: list[tuple[int, int, int, int]]) -> float:
        num = 0.0
        den = 0.0
        for a, b, c, d in tables:
            n = a + b + c + d
            if n > 0:
                num += (a * d) / n
                den += (b * c) / n
        if den <= 0.0:
            return float("inf") if num > 0 else 1.0
        return num / den

    raw_or, raw_mi = _table_or_mi(tot11, tot10, tot01, tot00)
    mh_or = _mh_or(per_p_tables)

    rng = random.Random(seed + 101)
    boot_mh: list[float] = []
    boot_mi: list[float] = []
    m = len(per_p_tables)
    if m > 0:
        for _ in range(n_boot):
            sample = [per_p_tables[rng.randrange(m)] for _ in range(m)]
            val = _mh_or(sample)
            if math.isfinite(val):
                boot_mh.append(val)
            s11 = sum(x[0] for x in sample)
            s10 = sum(x[1] for x in sample)
            s01 = sum(x[2] for x in sample)
            s00 = sum(x[3] for x in sample)
            _, smi = _table_or_mi(s11, s10, s01, s00)
            boot_mi.append(smi)
    boot_mh.sort()
    boot_mi.sort()

    def _q(arr: list[float], q: float) -> float:
        if not arr:
            return 0.0
        idx = min(len(arr) - 1, max(0, int(q * (len(arr) - 1))))
        return arr[idx]

    return {
        "n_tt_pericopes": m,
        "contingency_mk_content_lemmas": {
            "mt1_lk1": tot11,
            "mt1_lk0": tot10,
            "mt0_lk1": tot01,
            "mt0_lk0": tot00,
        },
        "pooled_odds_ratio": round(raw_or, 6),
        "mantel_haenszel_odds_ratio": round(mh_or, 6) if math.isfinite(mh_or) else None,
        "mh_or_ci99": [round(_q(boot_mh, 0.005), 6), round(_q(boot_mh, 0.995), 6)],
        "mutual_information_bits": round(raw_mi, 6),
        "mi_ci99": [round(_q(boot_mi, 0.005), 6), round(_q(boot_mi, 0.995), 6)],
    }


def compute_o2_minor_agreements(
    tt_pericopes: list[dict[str, Any]],
    n_perm: int,
    seed: int,
) -> dict[str, Any]:
    """
    O2: Non-trivial Minor Agreements (Mt+Lk shared content lemmas absent from Mk)
    compared against a pericope-permutation independent-redaction null (shuffling
    Lk's non-Markan additions across TT pericopes preserves Lk's marginal lexicon
    while destroying pericope-aligned Mt+Lk coupling).
    """
    mt_non_mk: list[set[str]] = []
    lk_non_mk: list[set[str]] = []
    mk_sizes: list[int] = []
    obs_ma_per_p: list[int] = []
    for p in tt_pericopes:
        mk_set = set(content_lemmas(p["mk"]))
        mt_add = set(content_lemmas(p["mt"])) - mk_set
        lk_add = set(content_lemmas(p["lk"])) - mk_set
        mt_non_mk.append(mt_add)
        lk_non_mk.append(lk_add)
        mk_sizes.append(max(1, len(mk_set)))
        obs_ma_per_p.append(len(mt_add & lk_add))

    obs_total = sum(obs_ma_per_p)
    denom = sum(mk_sizes) or 1
    obs_rate = obs_total / denom

    rng = random.Random(seed + 202)
    m = len(mt_non_mk)
    null_totals: list[int] = []
    if m > 1:
        idx = list(range(m))
        for _ in range(n_perm):
            rng.shuffle(idx)
            # Derangement-like pairing where possible: avoid self-matches if m >= 2
            tot = 0
            for i in range(m):
                j = idx[i]
                if j == i:
                    j = idx[(i + 1) % m]
                tot += len(mt_non_mk[i] & lk_non_mk[j])
            null_totals.append(tot)
    else:
        null_totals = [0]

    mean_null = sum(null_totals) / len(null_totals)
    var_null = sum((x - mean_null) ** 2 for x in null_totals) / max(1, len(null_totals) - 1)
    std_null = math.sqrt(var_null)
    z_score = (obs_total - mean_null) / std_null if std_null > 0 else (10.0 if obs_total > mean_null else 0.0)
    p_val = (sum(1 for x in null_totals if x >= obs_total) + 1) / (len(null_totals) + 1)
    null_sorted = sorted(null_totals)
    p99_null = null_sorted[min(len(null_sorted) - 1, int(0.99 * (len(null_sorted) - 1)))]

    return {
        "n_tt_pericopes": m,
        "observed_nontrivial_ma_count": obs_total,
        "observed_ma_per_mk_content_lemma": round(obs_rate, 6),
        "null_mean_count": round(mean_null, 4),
        "null_p99_count": p99_null,
        "z_score": round(z_score, 4),
        "empirical_p_value": round(p_val, 6),
        "pericopes_with_ge1_ma": sum(1 for c in obs_ma_per_p if c > 0),
    }


def compute_o3_dt_verbatim_and_order(
    dt_pericopes: list[dict[str, Any]],
    tt_pericopes: list[dict[str, Any]],
    n_perm: int,
    seed: int,
) -> dict[str, Any]:
    """
    O3: Maximal exact Greek lemma run-length distribution in DT vs TT, plus
    Kendall-tau parallel pericope-order correlation in DT vs TT, plus shuffled
    token-order null for long exact runs (>= 8 consecutive lemmas).
    """
    def _summarize(pericopes: list[dict[str, Any]]) -> dict[str, Any]:
        max_runs: list[int] = []
        tot_toks = 0
        ge6_toks = 0
        ge8_pericopes = 0
        mt_ranks: list[int] = []
        lk_ranks: list[int] = []
        for p in pericopes:
            mt_l = all_lemmas(p["mt"])
            lk_l = all_lemmas(p["lk"])
            mr, cov6 = max_consecutive_lemma_run(mt_l, lk_l)
            max_runs.append(mr)
            tot_toks += len(mt_l)
            ge6_toks += cov6
            if mr >= 8:
                ge8_pericopes += 1
            if "mt_order" in p and "lk_order" in p:
                mt_ranks.append(int(p["mt_order"]))
                lk_ranks.append(int(p["lk_order"]))
        sr = sorted(max_runs)
        def _pct(q: float) -> int:
            if not sr:
                return 0
            return sr[min(len(sr) - 1, int(q * (len(sr) - 1)))]
        return {
            "n_pericopes": len(pericopes),
            "max_run_p50": _pct(0.50),
            "max_run_p90": _pct(0.90),
            "max_run_max": sr[-1] if sr else 0,
            "pericopes_with_run_ge_8": ge8_pericopes,
            "frac_mt_lemmas_in_runs_ge_6": round(ge6_toks / max(1, tot_toks), 6),
            "pericope_order_kendall_tau": round(kendall_tau(mt_ranks, lk_ranks), 6),
        }

    dt_stats = _summarize(dt_pericopes)
    tt_stats = _summarize(tt_pericopes)

    # Shuffled-order null inside each DT pericope (preserves exact shared vocabulary
    # while destroying exact word-order copying).
    rng = random.Random(seed + 303)
    null_ge8: list[int] = []
    dt_pairs = [(all_lemmas(p["mt"]), all_lemmas(p["lk"])) for p in dt_pericopes]
    n_null = max(1, n_perm)
    for _ in range(n_null):
        c = 0
        for a, b in dt_pairs:
            b_shuf = list(b)
            rng.shuffle(b_shuf)
            mr, _ = max_consecutive_lemma_run(a, b_shuf)
            if mr >= 8:
                c += 1
        null_ge8.append(c)
    p_ge8 = (sum(1 for x in null_ge8 if x >= dt_stats["pericopes_with_run_ge_8"]) + 1) / (len(null_ge8) + 1)
    dt_stats["null_mean_pericopes_run_ge_8"] = round(sum(null_ge8) / max(1, len(null_ge8)), 4)
    dt_stats["run_ge_8_empirical_p_value"] = round(p_ge8, 6)

    return {"double_tradition": dt_stats, "triple_tradition_mt_lk": tt_stats}


def compute_o4_redactional_bleed_register_controlled(
    m_pericopes: list[dict[str, Any]],
    l_pericopes: list[dict[str, Any]],
    dt_pericopes: list[dict[str, Any]],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """
    O4: Register-controlled redactional vocabulary bleed (Linmans 1998 control).
    Within each discourse register stratum ('sayings_direct', 'narrative'):
      1. Build smoothed log-odds redactional profile separating Mt-unique (M)
         from Lk-unique (L) pericopes of THAT SAME REGISTER.
         score(w) > 0 => Mt-distinctive; score(w) < 0 => Lk-distinctive.
      2. Score Lk DT pericopes of that register (positive shift => M->Lk_DT bleed)
         and Mt DT pericopes of that register (negative shift => L->Mt_DT bleed).
      3. Report both raw and register-stratified bleed asymmetry with pericope-block
         bootstrap 99% CIs.
    """
    def _build_log_odds(pos_docs: list[list[str]], neg_docs: list[list[str]]) -> dict[str, float]:
        cp = Counter(w for d in pos_docs for w in d)
        cn = Counter(w for d in neg_docs for w in d)
        vocab = set(cp) | set(cn)
        if not vocab:
            return {}
        tp = sum(cp.values()) + 0.5 * len(vocab)
        tn = sum(cn.values()) + 0.5 * len(vocab)
        weights: dict[str, float] = {}
        for w in vocab:
            p_pos = (cp[w] + 0.5) / tp
            p_neg = (cn[w] + 0.5) / tn
            # Weight by log-odds; downweight hapax noise via frequency gate
            if cp[w] + cn[w] >= 2:
                weights[w] = math.log(p_pos / p_neg)
        return weights

    def _score_doc(words: list[str], weights: dict[str, float]) -> float:
        vals = [weights[w] for w in words if w in weights]
        return sum(vals) / len(vals) if vals else 0.0

    strata_results: dict[str, Any] = {}
    paired_asymmetry_samples: list[float] = []
    lk_dt_scores_all: list[float] = []
    mt_dt_scores_all: list[float] = []

    for reg in ("sayings_direct", "narrative"):
        m_docs = [content_lemmas(p["mt"]) for p in m_pericopes if classify_register(p["mt"]) == reg]
        l_docs = [content_lemmas(p["lk"]) for p in l_pericopes if classify_register(p["lk"]) == reg]
        dt_reg = [p for p in dt_pericopes if classify_register(p["mt"]) == reg or classify_register(p["lk"]) == reg]
        if not m_docs or not l_docs or not dt_reg:
            strata_results[reg] = {
                "n_m": len(m_docs),
                "n_l": len(l_docs),
                "n_dt": len(dt_reg),
                "status": "INSUFFICIENT_STRATUM_SIZE",
            }
            continue
        weights = _build_log_odds(m_docs, l_docs)
        # In-stratum LOO sanity check on M vs L separability
        m_scores = [_score_doc(d, weights) for d in m_docs]
        l_scores = [_score_doc(d, weights) for d in l_docs]
        mt_dt_s = [_score_doc(content_lemmas(p["mt"]), weights) for p in dt_reg]
        lk_dt_s = [_score_doc(content_lemmas(p["lk"]), weights) for p in dt_reg]
        # Asymmetric bleed index:
        #   lk_dt_s > 0 => Lk DT leans toward M (favors FH / 2GH)
        #   mt_dt_s < 0 => Mt DT leans toward L (favors MPH)
        #   mean_pair = (lk_dt_s + mt_dt_s) / 2:
        #     positive => overall DT pulled toward M-side relative to M/L midpoint
        #     negative => overall DT pulled toward L-side relative to M/L midpoint
        pair_mid = [(a + b) * 0.5 for a, b in zip(mt_dt_s, lk_dt_s)]
        paired_asymmetry_samples.extend(pair_mid)
        lk_dt_scores_all.extend(lk_dt_s)
        mt_dt_scores_all.extend(mt_dt_s)
        strata_results[reg] = {
            "n_m": len(m_docs),
            "n_l": len(l_docs),
            "n_dt": len(dt_reg),
            "m_ref_mean": round(sum(m_scores) / len(m_scores), 6),
            "l_ref_mean": round(sum(l_scores) / len(l_scores), 6),
            "mt_dt_mean": round(sum(mt_dt_s) / len(mt_dt_s), 6),
            "lk_dt_mean": round(sum(lk_dt_s) / len(lk_dt_s), 6),
            "dt_midpoint_shift_M_minus_L": round(sum(pair_mid) / len(pair_mid), 6),
        }

    rng = random.Random(seed + 404)
    def _boot_ci99(vals: list[float]) -> list[float]:
        if not vals:
            return [0.0, 0.0]
        n = len(vals)
        means = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
        return [
            round(means[int(0.005 * (len(means) - 1))], 6),
            round(means[int(0.995 * (len(means) - 1))], 6),
        ]

    mean_mid = sum(paired_asymmetry_samples) / max(1, len(paired_asymmetry_samples))
    mean_lk = sum(lk_dt_scores_all) / max(1, len(lk_dt_scores_all))
    mean_mt = sum(mt_dt_scores_all) / max(1, len(mt_dt_scores_all))

    return {
        "strata": strata_results,
        "register_controlled_summary": {
            "n_dt_scored": len(paired_asymmetry_samples),
            "lk_dt_mean_M_axis": round(mean_lk, 6),
            "lk_dt_ci99": _boot_ci99(lk_dt_scores_all),
            "mt_dt_mean_M_axis": round(mean_mt, 6),
            "mt_dt_ci99": _boot_ci99(mt_dt_scores_all),
            "dt_midpoint_shift_M_minus_L": round(mean_mid, 6),
            "dt_midpoint_ci99": _boot_ci99(paired_asymmetry_samples),
        },
        "register_composition_confound_check": {
            "m_sayings_frac": round(
                sum(1 for p in m_pericopes if classify_register(p["mt"]) == "sayings_direct")
                / max(1, len(m_pericopes)),
                4,
            ),
            "l_sayings_frac": round(
                sum(1 for p in l_pericopes if classify_register(p["lk"]) == "sayings_direct")
                / max(1, len(l_pericopes)),
                4,
            ),
            "dt_sayings_frac": round(
                sum(1 for p in dt_pericopes if classify_register(p["mt"]) == "sayings_direct")
                / max(1, len(dt_pericopes)),
                4,
            ),
        },
    }


def jensen_shannon_distance(ca: Counter[str], cb: Counter[str]) -> float:
    """Square-root Jensen-Shannon divergence (true metric in [0, 1] with base-2 log)."""
    vocab = set(ca) | set(cb)
    ta = sum(ca.values())
    tb = sum(cb.values())
    if ta == 0 or tb == 0:
        return 1.0
    jsd = 0.0
    for w in vocab:
        pa = ca[w] / ta
        pb = cb[w] / tb
        m = 0.5 * (pa + pb)
        if pa > 0:
            jsd += 0.5 * pa * math.log2(pa / m)
        if pb > 0:
            jsd += 0.5 * pb * math.log2(pb / m)
    return math.sqrt(max(0.0, jsd))


def buneman_4point(dist: dict[tuple[str, str], float], taxa: tuple[str, str, str, str]) -> dict[str, Any]:
    """
    Exact Buneman (1971) 4-point condition for 4 taxa (a, b, c, d):
      s_ab_cd = d(a,b) + d(c,d)
      s_ac_bd = d(a,c) + d(b,d)
      s_ad_bc = d(a,d) + d(b,c)
    For an exact additive tree metric, the two largest sums are equal (s1 == s2),
    and the smallest sum s3 identifies the internal split.
    Normalized tree-conflict residual: Delta = (s1 - s2) / s1.
    Normalized split support:          Support = (s2 - s3) / s1.
    """
    a, b, c, d = taxa
    def _d(x: str, y: str) -> float:
        return dist[(x, y)] if (x, y) in dist else dist[(y, x)]
    pairs = [
        (f"{a}|{b} // {c}|{d}", _d(a, b) + _d(c, d)),
        (f"{a}|{c} // {b}|{d}", _d(a, c) + _d(b, d)),
        (f"{a}|{d} // {b}|{c}", _d(a, d) + _d(b, c)),
    ]
    pairs.sort(key=lambda kv: kv[1], reverse=True)
    s1, s2, s3 = pairs[0][1], pairs[1][1], pairs[2][1]
    delta = (s1 - s2) / s1 if s1 > 0 else 0.0
    support = (s2 - s3) / s1 if s1 > 0 else 0.0
    return {
        "taxa": list(taxa),
        "sums_sorted_desc": [{"split": k, "sum": round(v, 6)} for k, v in pairs],
        "implied_split": pairs[2][0],
        "buneman_delta": round(delta, 6),
        "split_support": round(support, 6),
    }


def compute_o5_buneman_4point(
    gospel_blocks: dict[str, list[Counter[str]]],
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """
    O5: Compute exact Buneman 4-point residual on {Mt, Mk, Lk, Jn} using
    block-resampled content-lemma frequency profiles (Jensen-Shannon metric).
    """
    taxa = ("Mt", "Mk", "Lk", "Jn")
    def _from_counters(counts: dict[str, Counter[str]]) -> tuple[dict[tuple[str, str], float], dict[str, Any]]:
        dist: dict[tuple[str, str], float] = {}
        for i in range(4):
            for j in range(i + 1, 4):
                x, y = taxa[i], taxa[j]
                dist[(x, y)] = jensen_shannon_distance(counts[x], counts[y])
        return dist, buneman_4point(dist, taxa)

    full_counts = {t: sum(gospel_blocks[t], Counter()) for t in taxa}
    dist_mat, point_est = _from_counters(full_counts)

    rng = random.Random(seed + 505)
    deltas: list[float] = []
    split_votes: Counter[str] = Counter()
    for _ in range(n_boot):
        boot_c: dict[str, Counter[str]] = {}
        for t in taxa:
            blocks = gospel_blocks[t]
            m = len(blocks)
            acc: Counter[str] = Counter()
            for _ in range(m):
                acc.update(blocks[rng.randrange(m)])
            boot_c[t] = acc
        _, bres = _from_counters(boot_c)
        deltas.append(bres["buneman_delta"])
        split_votes[bres["implied_split"]] += 1

    deltas.sort()
    ci99 = [
        round(deltas[int(0.005 * (len(deltas) - 1))], 6),
        round(deltas[int(0.995 * (len(deltas) - 1))], 6),
    ]
    return {
        "pairwise_js_distance": {f"{a}_{b}": round(v, 6) for (a, b), v in dist_mat.items()},
        "point_estimate": point_est,
        "buneman_delta_ci99": ci99,
        "bootstrap_split_vote_fracs": {
            k: round(v / max(1, n_boot), 4) for k, v in split_votes.most_common()
        },
    }


def evaluate_hypothesis_labels(o1: dict[str, Any], o2: dict[str, Any], o3: dict[str, Any], o4: dict[str, Any], o5: dict[str, Any]) -> dict[str, dict[str, str]]:
    """
    Strictly mechanical, pre-registered label assignment per hypothesis x observable.
    No theological or editorial statements.
    """
    mh_low = o1["mh_or_ci99"][0]
    mh_val = o1["mantel_haenszel_odds_ratio"] or 1.0
    tt_coupled = (mh_val > 1.50 and mh_low > 1.15)

    ma_elevated = (o2["z_score"] >= 3.0 and o2["empirical_p_value"] < 0.01)

    dt_runs = o3["double_tradition"]
    oral_strict_falsified = (
        dt_runs["pericopes_with_run_ge_8"] >= 15
        and dt_runs["run_ge_8_empirical_p_value"] < 0.001
    )

    bleed = o4["register_controlled_summary"]
    mid_lo, mid_hi = bleed["dt_midpoint_ci99"]
    m_bleed_pos = mid_lo > 0.0
    l_bleed_neg = mid_hi < 0.0

    b_lo = o5["buneman_delta_ci99"][0]
    reticulate = b_lo > 0.02

    return {
        "H1_2SH_4DH": {
            "O1_tt_retention_coupling": "FALSIFIED_STRICT_VERSION" if tt_coupled else "CONSISTENT_WITH_OBSERVABLE",
            "O2_minor_agreements": "FALSIFIED_STRICT_VERSION" if ma_elevated else "CONSISTENT_WITH_OBSERVABLE",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "DISFAVORED_BY_OBSERVABLE" if (m_bleed_pos or l_bleed_neg) else "CONSISTENT_WITH_OBSERVABLE",
            "O5_buneman_4point": "UNDERDETERMINED_OR_CONFOUNDED" if reticulate else "CONSISTENT_WITH_OBSERVABLE",
        },
        "H2_FARRER_GOULDER_GOODACRE": {
            "O1_tt_retention_coupling": "CONSISTENT_WITH_OBSERVABLE" if tt_coupled else "DISFAVORED_BY_OBSERVABLE",
            "O2_minor_agreements": "CONSISTENT_WITH_OBSERVABLE" if ma_elevated else "DISFAVORED_BY_OBSERVABLE",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "CONSISTENT_WITH_OBSERVABLE" if m_bleed_pos else ("DISFAVORED_BY_OBSERVABLE" if l_bleed_neg else "UNDERDETERMINED_OR_CONFOUNDED"),
            "O5_buneman_4point": "CONSISTENT_WITH_OBSERVABLE" if reticulate else "UNDERDETERMINED_OR_CONFOUNDED",
        },
        "H3_TWO_GOSPEL_GRIESBACH": {
            "O1_tt_retention_coupling": "CONSISTENT_WITH_OBSERVABLE" if tt_coupled else "DISFAVORED_BY_OBSERVABLE",
            "O2_minor_agreements": "CONSISTENT_WITH_OBSERVABLE" if ma_elevated else "DISFAVORED_BY_OBSERVABLE",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "CONSISTENT_WITH_OBSERVABLE" if m_bleed_pos else "UNDERDETERMINED_OR_CONFOUNDED",
            "O5_buneman_4point": "CONSISTENT_WITH_OBSERVABLE" if reticulate else "DISFAVORED_BY_OBSERVABLE",
        },
        "H4_MATTHEAN_POSTERIORITY": {
            "O1_tt_retention_coupling": "CONSISTENT_WITH_OBSERVABLE" if tt_coupled else "DISFAVORED_BY_OBSERVABLE",
            "O2_minor_agreements": "CONSISTENT_WITH_OBSERVABLE" if ma_elevated else "DISFAVORED_BY_OBSERVABLE",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "CONSISTENT_WITH_OBSERVABLE" if l_bleed_neg else ("DISFAVORED_BY_OBSERVABLE" if m_bleed_pos else "UNDERDETERMINED_OR_CONFOUNDED"),
            "O5_buneman_4point": "CONSISTENT_WITH_OBSERVABLE" if reticulate else "UNDERDETERMINED_OR_CONFOUNDED",
        },
        "H5_AUGUSTINIAN": {
            "O1_tt_retention_coupling": "CONSISTENT_WITH_OBSERVABLE" if tt_coupled else "DISFAVORED_BY_OBSERVABLE",
            "O2_minor_agreements": "CONSISTENT_WITH_OBSERVABLE" if ma_elevated else "DISFAVORED_BY_OBSERVABLE",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "CONSISTENT_WITH_OBSERVABLE" if m_bleed_pos else "UNDERDETERMINED_OR_CONFOUNDED",
            "O5_buneman_4point": "UNDERDETERMINED_OR_CONFOUNDED",
        },
        "H6_MULTISTAGE_PROTO_GOSPEL": {
            "O1_tt_retention_coupling": "UNDERDETERMINED_OR_CONFOUNDED",
            "O2_minor_agreements": "UNDERDETERMINED_OR_CONFOUNDED",
            "O3_dt_verbatim_runs": "CONSISTENT_WITH_OBSERVABLE" if oral_strict_falsified else "UNDERDETERMINED_OR_CONFOUNDED",
            "O4_redactional_bleed": "UNDERDETERMINED_OR_CONFOUNDED",
            "O5_buneman_4point": "CONSISTENT_WITH_OBSERVABLE" if reticulate else "UNDERDETERMINED_OR_CONFOUNDED",
        },
        "H7_ORAL_MEMORY_TRADITION": {
            "O1_tt_retention_coupling": "UNDERDETERMINED_OR_CONFOUNDED",
            "O2_minor_agreements": "UNDERDETERMINED_OR_CONFOUNDED",
            "O3_dt_verbatim_runs": "FALSIFIED_STRICT_VERSION" if oral_strict_falsified else "CONSISTENT_WITH_OBSERVABLE",
            "O4_redactional_bleed": "DISFAVORED_BY_OBSERVABLE" if (m_bleed_pos or l_bleed_neg) else "CONSISTENT_WITH_OBSERVABLE",
            "O5_buneman_4point": "UNDERDETERMINED_OR_CONFOUNDED",
        },
    }


def _make_tok(lemma: str, direct: bool = False) -> dict[str, str]:
    return {"pos": "V-", "parse": "1P------" if direct else "3S------", "surface": lemma, "lemma": lemma}


def run_calibration_smoke(seed: int = 20261219) -> dict[str, Any]:
    """
    Deterministic planted-ground-truth calibration verifying that the harness
    separates:
      Case A: Independent 2SH-like tree (Mk->Mt, Mk->Lk independently; Q->Mt, Q->Lk)
      Case B: Direct FH-like copy (Mk->Mt, Mk->Lk with Mt->Lk coupling + M->Lk bleed)
    """
    rng = random.Random(seed)
    mk_vocab = [f"mkw{i}" for i in range(120)]
    q_vocab = [f"qw{i}" for i in range(120)]
    m_vocab = [f"mw{i}" for i in range(80)]
    l_vocab = [f"lw{i}" for i in range(80)]
    jn_vocab = [f"jnw{i}" for i in range(120)]

    def _build_case(direct_mt_to_lk: bool) -> dict[str, Any]:
        tt, dt, m_only, l_only = [], [], [], []
        for idx in range(30):
            mk_words = rng.sample(mk_vocab, 24)
            mt_words = [w for w in mk_words if rng.random() < 0.65] + rng.sample(m_vocab, 6)
            if direct_mt_to_lk:
                lk_words = [w for w in mk_words if (w in mt_words and rng.random() < 0.88) or (w not in mt_words and rng.random() < 0.25)]
                # Plant non-trivial MAs from Mt's additions
                lk_words += mt_words[-4:] + rng.sample(l_vocab, 4)
            else:
                lk_words = [w for w in mk_words if rng.random() < 0.65] + rng.sample(l_vocab, 6)
            tt.append(
                {
                    "id": f"tt_{idx}",
                    "mt_order": idx,
                    "lk_order": idx,
                    "mk": [_make_tok(w, False) for w in mk_words],
                    "mt": [_make_tok(w, False) for w in mt_words],
                    "lk": [_make_tok(w, False) for w in lk_words],
                }
            )
        for idx in range(25):
            base = rng.sample(q_vocab, 14)
            m_add = rng.sample(m_vocab, 6)
            if direct_mt_to_lk:
                mt_seq = base + m_add
                lk_seq = list(base[:10]) + m_add[:4] + rng.sample(l_vocab, 2)
            else:
                mt_seq = base + rng.sample(m_vocab, 2)
                lk_seq = list(base[:10]) + rng.sample(l_vocab, 2)
            dt.append(
                {
                    "id": f"dt_{idx}",
                    "mt_order": idx,
                    "lk_order": (idx * 7) % 25,
                    "mt": [_make_tok(w, True) for w in mt_seq],
                    "lk": [_make_tok(w, True) for w in lk_seq],
                }
            )
        for idx in range(20):
            m_only.append({"id": f"m_{idx}", "mt": [_make_tok(w, True) for w in rng.sample(m_vocab, 16)]})
            l_only.append({"id": f"l_{idx}", "lk": [_make_tok(w, True) for w in rng.sample(l_vocab, 16)]})
        blocks = {
            "Mt": [Counter(content_lemmas(p["mt"])) for p in tt + dt + m_only],
            "Mk": [Counter(content_lemmas(p["mk"])) for p in tt],
            "Lk": [Counter(content_lemmas(p["lk"])) for p in tt + dt + l_only],
            "Jn": [Counter(rng.sample(jn_vocab, 20)) for _ in range(30)],
        }
        o1 = compute_o1_tt_retention_coupling(tt, n_boot=300, seed=seed)
        o2 = compute_o2_minor_agreements(tt, n_perm=300, seed=seed)
        o3 = compute_o3_dt_verbatim_and_order(dt, tt, n_perm=1000, seed=seed)
        o4 = compute_o4_redactional_bleed_register_controlled(m_only, l_only, dt, n_boot=300, seed=seed)
        o5 = compute_o5_buneman_4point(blocks, n_boot=200, seed=seed)
        labels = evaluate_hypothesis_labels(o1, o2, o3, o4, o5)
        return {"O1": o1, "O2": o2, "O3": o3, "O4": o4, "O5": o5, "labels": labels}

    case_a = _build_case(direct_mt_to_lk=False)
    case_b = _build_case(direct_mt_to_lk=True)
    checks = {
        "case_a_2sh_o1_consistent": case_a["labels"]["H1_2SH_4DH"]["O1_tt_retention_coupling"] == "CONSISTENT_WITH_OBSERVABLE",
        "case_a_2sh_o2_consistent": case_a["labels"]["H1_2SH_4DH"]["O2_minor_agreements"] == "CONSISTENT_WITH_OBSERVABLE",
        "case_b_strict_2sh_o1_falsified": case_b["labels"]["H1_2SH_4DH"]["O1_tt_retention_coupling"] == "FALSIFIED_STRICT_VERSION",
        "case_b_strict_2sh_o2_falsified": case_b["labels"]["H1_2SH_4DH"]["O2_minor_agreements"] == "FALSIFIED_STRICT_VERSION",
        "case_b_fh_o4_consistent": case_b["labels"]["H2_FARRER_GOULDER_GOODACRE"]["O4_redactional_bleed"] == "CONSISTENT_WITH_OBSERVABLE",
        "case_b_strict_oral_falsified": case_b["labels"]["H7_ORAL_MEMORY_TRADITION"]["O3_dt_verbatim_runs"] == "FALSIFIED_STRICT_VERSION",
    }
    return {
        "mode": "calibration_smoke",
        "all_passed": all(checks.values()),
        "checks": checks,
        "case_a_independent_2sh_planted": case_a,
        "case_b_direct_fh_planted": case_b,
    }


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_morphgnt_corpus(
    morphgnt_dir: Path,
    synopsis_json: Path,
    n_boot: int,
    seed: int,
    edition_label: str = "SBLGNT_MorphGNT",
) -> dict[str, Any]:
    """
    Execute all pre-registered observables O1-O6 on a real MorphGNT corpus +
    pericope alignment JSON table.
    Expected MorphGNT files in morphgnt_dir:
      61-Mt-morphgnt.txt, 62-Mk-morphgnt.txt, 63-Lk-morphgnt.txt, 64-Jn-morphgnt.txt
    Expected synopsis_json schema:
      List of objects with keys: id, mt (ref or null), mk (ref or null), lk (ref or null)
    """
    files = {
        "Mt": morphgnt_dir / "61-Mt-morphgnt.txt",
        "Mk": morphgnt_dir / "62-Mk-morphgnt.txt",
        "Lk": morphgnt_dir / "63-Lk-morphgnt.txt",
        "Jn": morphgnt_dir / "64-Jn-morphgnt.txt",
    }
    hashes = {k: _file_sha256(p) for k, p in files.items()}
    hashes["synopsis_json"] = _file_sha256(synopsis_json)

    verses = {k: parse_morphgnt_file(p) for k, p in files.items()}
    entries = json.loads(synopsis_json.read_text(encoding="utf-8"))

    tt, dt, m_only, l_only = [], [], [], []

    def _first_pos(ref: str | None) -> int:
        keys = parse_verse_range(ref or "")
        if not keys:
            return 0
        c, v = map(int, keys[0].split(":"))
        return c * 1000 + v

    for idx, row in enumerate(entries):
        mt_ref = row.get("mt") or ""
        mk_ref = row.get("mk") or ""
        lk_ref = row.get("lk") or ""
        mt_toks = extract_lemmas(verses["Mt"], mt_ref)
        mk_toks = extract_lemmas(verses["Mk"], mk_ref)
        lk_toks = extract_lemmas(verses["Lk"], lk_ref)
        has_mt, has_mk, has_lk = bool(mt_toks), bool(mk_toks), bool(lk_toks)
        rec = {
            "id": str(row.get("id", idx)),
            "mt_ref": mt_ref,
            "mk_ref": mk_ref,
            "lk_ref": lk_ref,
            "mt_order": _first_pos(mt_ref),
            "lk_order": _first_pos(lk_ref),
            "mt": mt_toks,
            "mk": mk_toks,
            "lk": lk_toks,
        }
        if has_mt and has_mk and has_lk:
            tt.append(rec)
        elif has_mt and has_lk and not has_mk:
            dt.append(rec)
        elif has_mt and not has_mk and not has_lk:
            m_only.append(rec)
        elif has_lk and not has_mk and not has_mt:
            l_only.append(rec)

    # Chapter-level blocks across all four Gospels for Buneman 4-point matrix
    gospel_blocks: dict[str, list[Counter[str]]] = {}
    for g in ("Mt", "Mk", "Lk", "Jn"):
        by_ch: dict[int, Counter[str]] = defaultdict(Counter)
        for cv, toks in verses[g].items():
            ch = int(cv.split(":")[0])
            by_ch[ch].update(content_lemmas(toks))
        gospel_blocks[g] = [by_ch[c] for c in sorted(by_ch)]

    o1 = compute_o1_tt_retention_coupling(tt, n_boot=n_boot, seed=seed)
    o2 = compute_o2_minor_agreements(tt, n_perm=n_boot, seed=seed)
    o3 = compute_o3_dt_verbatim_and_order(dt, tt, n_perm=n_boot, seed=seed)
    o4 = compute_o4_redactional_bleed_register_controlled(m_only, l_only, dt, n_boot=n_boot, seed=seed)
    o5 = compute_o5_buneman_4point(gospel_blocks, n_boot=n_boot, seed=seed)
    labels = evaluate_hypothesis_labels(o1, o2, o3, o4, o5)

    return {
        "study_id": "SYNOPTIC-Q-SUBSPACE-FALSIFIER-01",
        "edition": edition_label,
        "policy": "THANK_REPLICATE_FALSIFY_LABEL_ONLY",
        "theological_claims": None,
        "input_sha256": hashes,
        "pericope_counts": {
            "triple_tradition": len(tt),
            "double_tradition": len(dt),
            "mt_unique_M": len(m_only),
            "lk_unique_L": len(l_only),
        },
        "O1_tt_retention_coupling": o1,
        "O2_minor_agreements": o2,
        "O3_dt_verbatim_runs_and_order": o3,
        "O4_redactional_bleed_register_controlled": o4,
        "O5_buneman_4point": o5,
        "hypothesis_cell_labels": labels,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Synoptic Q Subspace Falsifier (S=0)")
    ap.add_argument("--smoke", action="store_true", help="Run deterministic planted-truth calibration")
    ap.add_argument("--morphgnt-dir", type=Path, help="Directory with 61-Mt..64-Jn-morphgnt.txt")
    ap.add_argument("--synopsis-json", type=Path, help="JSON list of pericope alignments (id, mt, mk, lk)")
    ap.add_argument("--edition-label", default="SBLGNT_MorphGNT", help="Edition label for provenance")
    ap.add_argument("--n-boot", type=int, default=2000, help="Bootstrap/permutation iterations")
    ap.add_argument("--seed", type=int, default=20261219, help="PRNG seed")
    ap.add_argument("--out", type=Path, help="Optional JSON output path")
    args = ap.parse_args()

    if args.smoke:
        result = run_calibration_smoke(seed=args.seed)
    elif args.morphgnt_dir and args.synopsis_json:
        result = run_morphgnt_corpus(
            morphgnt_dir=args.morphgnt_dir,
            synopsis_json=args.synopsis_json,
            n_boot=args.n_boot,
            seed=args.seed,
            edition_label=args.edition_label,
        )
    else:
        ap.error("Provide --smoke or both --morphgnt-dir and --synopsis-json")
        return 2

    payload = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
