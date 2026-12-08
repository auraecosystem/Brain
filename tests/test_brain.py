import unittest

from brain import BrainCore, LocalMemory, RuleBasedReasoner


class RuleBasedReasonerTests(unittest.TestCase):
    def setUp(self):
        self.reasoner = RuleBasedReasoner()

    def test_question_intent(self):
        result = self.reasoner.analyze("How should I organize project files?")
        self.assertEqual(result.intent, "question")
        self.assertIn("organize", result.keywords)
        self.assertEqual(result.rules_fired[0], "question.detected")

    def test_instruction_intent(self):
        result = self.reasoner.analyze("Summarize the architecture")
        self.assertEqual(result.intent, "instruction")
        self.assertIn("instruction.imperative", result.rules_fired)

    def test_polite_instruction_intent(self):
        result = self.reasoner.analyze("Please summarize the architecture")
        self.assertEqual(result.intent, "instruction")

    def test_statement_intent(self):
        result = self.reasoner.analyze("Brain is a local research project.")
        self.assertEqual(result.intent, "statement")
        self.assertEqual(result.rules_fired[0], "statement.fallback")

    def test_keyword_extraction_is_stable_and_unique(self):
        result = self.reasoner.analyze("Review the model, review its tests")
        self.assertEqual(result.keywords.count("review"), 1)
        self.assertEqual(result.keywords, ("review", "model", "its", "tests"))

    def test_empty_input_rejected(self):
        for value in ("", "   ", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.reasoner.analyze(value)


class LocalMemoryTests(unittest.TestCase):
    def test_remember_recall_and_overwrite(self):
        memory = LocalMemory()
        memory.remember("topic", "cognition")
        self.assertEqual(memory.recall("topic"), "cognition")
        memory.remember("topic", "reasoning")
        self.assertEqual(memory.recall("topic"), "reasoning")

    def test_forget_reports_presence(self):
        memory = LocalMemory()
        memory.remember("x", 1)
        self.assertTrue(memory.forget("x"))
        self.assertFalse(memory.forget("x"))

    def test_snapshot_is_a_copy(self):
        memory = LocalMemory()
        memory.remember("x", 1)
        snapshot = memory.snapshot()
        snapshot["x"] = 2
        self.assertEqual(memory.recall("x"), 1)

    def test_empty_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalMemory().remember(" ", "value")


class BrainCoreTests(unittest.TestCase):
    def test_core_composes_reasoning_and_memory(self):
        brain = BrainCore()
        result = brain.think("Explain local memory")
        self.assertEqual(result.intent, "instruction")
        brain.remember("last_intent", result.intent)
        self.assertEqual(brain.recall("last_intent"), "instruction")
        self.assertTrue(brain.forget("last_intent"))
        self.assertIsNone(brain.recall("last_intent"))


if __name__ == "__main__":
    unittest.main()
