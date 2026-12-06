from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from app import app
from rag import NO_EVIDENCE, Retriever, build_messages, split_text


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = Retriever()

    def test_book_loan_retrieves_evidence(self):
        hits = self.retriever.search("How many days can I borrow library books?")
        self.assertEqual(hits[0].chunk.source, "library.md")
        self.assertIn("seven calendar days", hits[0].chunk.text)

    def test_enrollment_retrieves_documents(self):
        hits = self.retriever.search("What documents do I need for enrollment?")
        self.assertEqual(hits[0].chunk.source, "enrollment.md")
        self.assertIn("proof of payment", hits[0].chunk.text)

    def test_unknown_vocabulary_abstains(self):
        self.assertEqual(self.retriever.search("astronauts galaxies pluto"), [])

    def test_uppercase_does_not_prevent_retrieval(self):
        self.assertEqual(self.retriever.search("ENROLLMENT DOCUMENTS")[0].chunk.source, "enrollment.md")

    def test_word_windows_preserve_overlap_and_last_word(self):
        chunks = split_text("one two three four five six seven eight nine ten eleven", size=6, overlap=2)
        self.assertEqual(chunks, ["one two three four five six", "five six seven eight nine ten", "nine ten eleven"])

    def test_invalid_overlap_fails(self):
        with self.assertRaises(ValueError):
            split_text("text", size=5, overlap=5)

    def test_empty_corpus_fails_with_clear_error(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "No nonempty Markdown"):
                Retriever(Path(folder))

    def test_prompt_contains_question_and_retrieved_evidence(self):
        question = "How long is the book loan period?"
        hits = self.retriever.search(question)
        messages = build_messages(question, hits)
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn(question, messages[1]["content"])
        self.assertIn("[1] library.md", messages[1]["content"])
        self.assertIn("seven calendar days", messages[1]["content"])


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_does_not_load_model(self):
        with patch("app.get_generator") as generator:
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertGreater(response.json()["chunks"], 0)
        generator.assert_not_called()

    def test_html_is_available(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("CampusRAG", response.text)

    def test_empty_and_oversized_questions_are_rejected(self):
        for question in ("", "   ", "x" * 501):
            with self.subTest(question=question[:10]):
                self.assertEqual(self.client.post("/api/ask", json={"question": question}).status_code, 422)

    def test_no_context_skips_generation(self):
        with patch("app.get_generator") as generator:
            response = self.client.post("/api/ask", json={"question": "astronauts galaxies pluto"})
        self.assertEqual(response.json()["answer"], NO_EVIDENCE)
        self.assertFalse(response.json()["generated"])
        self.assertEqual(response.json()["sources"], [])
        generator.assert_not_called()

    def test_response_exposes_sources_and_uses_context(self):
        generator = Mock()
        generator.generate.return_value = "The book loan period is seven calendar days [1]."
        with patch("app.get_generator", return_value=generator):
            response = self.client.post("/api/ask", json={"question": "How many days can I borrow library books?"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["generated"])
        self.assertEqual(response.json()["sources"][0]["file"], "library.md")
        self.assertIn("seven calendar days", generator.generate.call_args.args[0][1]["content"])

    def test_model_failure_is_not_disguised_as_answer(self):
        with patch("app.get_generator", side_effect=RuntimeError("download failed")):
            with self.assertLogs("app", level="ERROR"):
                response = self.client.post("/api/ask", json={"question": "book loans"})
        self.assertEqual(response.status_code, 503)

    def test_busy_model_returns_retryable_error(self):
        with patch("app.generation_lock") as lock:
            lock.acquire.return_value = False
            response = self.client.post("/api/ask", json={"question": "book loans"})
        self.assertEqual(response.status_code, 429)


if __name__ == "__main__":
    unittest.main()
