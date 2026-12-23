import unittest

from brain import (
    BrainCore,
    LMLMBerryRanker,
    RankingCandidate,
    RankingWeights,
)


class LMLMBerryRankerTests(unittest.TestCase):
    def setUp(self):
        self.ranker = LMLMBerryRanker()

    def test_hybrid_features_rank_stronger_candidate_first(self):
        candidates = [
            RankingCandidate("weak", "unrelated notes", semantic_score=0.1),
            RankingCandidate(
                "strong", "BERT semantic ranking", semantic_score=0.9,
                recency_score=0.8, memory_score=0.7, quality_score=0.9,
            ),
        ]
        result = self.ranker.rank("BERT semantic ranking", candidates)
        self.assertEqual([item.candidate.candidate_id for item in result],
                         ["strong", "weak"])
        self.assertGreater(result[0].score, result[1].score)

    def test_missing_optional_features_are_batch_renormalized(self):
        result = self.ranker.rank(
            "semantic search",
            [RankingCandidate("a", "semantic search")],
        )[0]
        self.assertAlmostEqual(result.score, 1.0)
        self.assertEqual(result.effective_weights, (("lexical", 1.0),))

    def test_missing_candidate_signal_does_not_change_batch_scale(self):
        result = self.ranker.rank(
            "query",
            [
                RankingCandidate("with-signal", "query", semantic_score=1.0),
                RankingCandidate("without-signal", "query"),
            ],
        )
        self.assertEqual(result[0].candidate.candidate_id, "with-signal")
        self.assertAlmostEqual(result[0].score, 1.0)
        self.assertAlmostEqual(result[1].score, 0.25 / 0.60)
        self.assertEqual(result[0].effective_weights, result[1].effective_weights)

    def test_feature_scores_and_weights_are_explainable(self):
        result = self.ranker.rank(
            "model ranking",
            [RankingCandidate("a", "model ranking", semantic_score=0.8)],
        )[0]
        self.assertIn(("semantic", 0.8), result.feature_scores)
        self.assertAlmostEqual(sum(w for _, w in result.effective_weights), 1.0)

    def test_custom_weights(self):
        ranker = LMLMBerryRanker(
            RankingWeights(semantic=0.0, lexical=1.0, recency=0.0,
                           memory=0.0, quality=0.0)
        )
        result = ranker.rank(
            "alpha beta",
            [RankingCandidate("a", "alpha"), RankingCandidate("b", "beta alpha")],
        )
        self.assertEqual(result[0].candidate.candidate_id, "b")

    def test_invalid_weights_rejected(self):
        for values in (
            {"semantic": -0.1},
            {"semantic": "high"},
            {"semantic": True},
            {"semantic": float("nan")},
        ):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    RankingWeights(**values)

    def test_invalid_query_and_scores_rejected(self):
        with self.assertRaises(ValueError):
            self.ranker.rank("   ", [])
        with self.assertRaises(ValueError):
            self.ranker.rank(
                "query", [RankingCandidate("a", "query", semantic_score=1.2)]
            )

    def test_duplicate_ids_rejected(self):
        candidates = [
            RankingCandidate("same", "query"),
            RankingCandidate("same", "query"),
        ]
        with self.assertRaises(ValueError):
            self.ranker.rank("query", candidates)

    def test_empty_candidate_list(self):
        self.assertEqual(self.ranker.rank("query", []), [])


class BrainCoreRankingTests(unittest.TestCase):
    def test_core_exposes_rank_candidates(self):
        brain = BrainCore()
        result = brain.rank_candidates(
            "semantic retrieval",
            [
                RankingCandidate("a", "semantic retrieval system"),
                RankingCandidate("b", "unrelated topic"),
            ],
        )
        self.assertEqual(result[0].candidate.candidate_id, "a")


if __name__ == "__main__":
    unittest.main()
