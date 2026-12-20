"""Unit tests for the Synoptic Q Subspace Falsifier harness."""

import unittest

import synoptic_falsifier as sf


class TestSynopticFalsifier(unittest.TestCase):
    """Offline unit and planted-truth calibration tests for the harness."""

    def test_greek_normalization_and_final_sigma(self) -> None:
        """Verify accent stripping, punctuation removal, and sigma folding."""
        self.assertEqual(sf.normalize_greek("λόγος,"), "λογοσ")
        self.assertEqual(sf.normalize_greek("Ἀρχὴ"), "αρχη")
        self.assertEqual(sf.normalize_greek("εἶπεν"), "ειπεν")

    def test_buneman_4point_exact_tree_vs_reticulate(self) -> None:
        """Verify Buneman delta is zero on trees and positive on reticules."""
        # Exact additive tree: (A:1, B:1) --2-- (C:1, D:1)
        # d(A,B)=2, d(C,D)=2, d(A,C)=4, d(B,D)=4, d(A,D)=4, d(B,C)=4
        tree_dist = {
            ("A", "B"): 2.0, ("C", "D"): 2.0,
            ("A", "C"): 4.0, ("B", "D"): 4.0,
            ("A", "D"): 4.0, ("B", "C"): 4.0,
        }
        res_tree = sf.buneman_4point(tree_dist, ("A", "B", "C", "D"))
        self.assertAlmostEqual(res_tree["buneman_delta"], 0.0, places=6)
        self.assertEqual(res_tree["implied_split"], "A|B // C|D")
        self.assertGreater(res_tree["split_support"], 0.4)

        # Horizontal transfer pulling A closer to C breaks additivity (s1 > s2)
        retic_dist = dict(tree_dist)
        retic_dist[("A", "C")] = 2.6
        res_retic = sf.buneman_4point(retic_dist, ("A", "B", "C", "D"))
        self.assertGreater(res_retic["buneman_delta"], 0.15)

    def test_max_consecutive_lemma_run_and_kendall_tau(self) -> None:
        """Verify exact consecutive run length, >=6 coverage, and tau-a."""
        a = ["a", "b", "c", "d", "e", "f", "g", "h", "x"]
        b = ["z", "b", "c", "d", "e", "f", "g", "h", "y"]
        mr, cov6 = sf.max_consecutive_lemma_run(a, b)
        self.assertEqual(mr, 7)
        self.assertEqual(cov6, 7)
        self.assertAlmostEqual(
            sf.kendall_tau([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, places=6
        )
        self.assertAlmostEqual(
            sf.kendall_tau([1, 2, 3, 4], [4, 3, 2, 1]), -1.0, places=6
        )

    def test_verse_range_expansion(self) -> None:
        """Verify expansion of intra-chapter ranges and semicolon lists."""
        keys = sf.parse_verse_range("3:1-3; 4:5")
        self.assertEqual(keys, ["3:1", "3:2", "3:3", "4:5"])

    def test_register_classifier_separates_direct_speech_from_narrative(
        self,
    ) -> None:
        """Verify direct-speech tokens separate from narrative tokens."""
        direct = [sf._make_tok("λεγω", direct=True) for _ in range(10)]
        narr = [sf._make_tok("πορευομαι", direct=False) for _ in range(10)]
        self.assertEqual(sf.classify_register(direct), "sayings_direct")
        self.assertEqual(sf.classify_register(narr), "narrative")

    def test_calibration_smoke_separates_planted_2sh_and_fh(self) -> None:
        """Verify planted 2SH vs FH separation and exact seed determinism."""
        res = sf.run_calibration_smoke(seed=20261219)
        self.assertTrue(
            res["all_passed"],
            f"Failed calibration checks: {res['checks']}",
        )
        res2 = sf.run_calibration_smoke(seed=20261219)
        self.assertEqual(res["checks"], res2["checks"])
        self.assertEqual(
            res["case_b_direct_fh_planted"]["O1"][
                "mantel_haenszel_odds_ratio"
            ],
            res2["case_b_direct_fh_planted"]["O1"][
                "mantel_haenszel_odds_ratio"
            ],
        )


if __name__ == "__main__":
    unittest.main()
