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
        hits = self.retriever.search("¿Cuántos días dura el préstamo de libros?")
        self.assertEqual(hits[0].chunk.source, "biblioteca.md")
        self.assertIn("siete días", hits[0].chunk.text)

    def test_enrollment_retrieves_documents(self):
        hits = self.retriever.search("¿Qué documentos necesito para la matrícula?")
        self.assertEqual(hits[0].chunk.source, "matricula.md")
        self.assertIn("comprobante de pago", hits[0].chunk.text)

    def test_unknown_vocabulary_abstains(self):
        self.assertEqual(self.retriever.search("astronautas galaxias pluton"), [])

    def test_accents_do_not_prevent_retrieval(self):
        self.assertEqual(self.retriever.search("matricula documentos")[0].chunk.source, "matricula.md")

    def test_word_windows_preserve_overlap_and_last_word(self):
        chunks = split_text("uno dos tres cuatro cinco seis siete ocho nueve diez once", size=6, overlap=2)
        self.assertEqual(chunks, ["uno dos tres cuatro cinco seis", "cinco seis siete ocho nueve diez", "nueve diez once"])

    def test_invalid_overlap_fails(self):
        with self.assertRaises(ValueError):
            split_text("texto", size=5, overlap=5)

    def test_empty_corpus_fails_with_clear_error(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "No hay documentos"):
                Retriever(Path(folder))

    def test_prompt_contains_question_and_retrieved_evidence(self):
        question = "¿Cuánto dura el préstamo de libros?"
        hits = self.retriever.search(question)
        messages = build_messages(question, hits)
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn(question, messages[1]["content"])
        self.assertIn("[1] biblioteca.md", messages[1]["content"])
        self.assertIn("siete días", messages[1]["content"])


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
            response = self.client.post("/api/ask", json={"question": "astronautas galaxias pluton"})
        self.assertEqual(response.json()["answer"], NO_EVIDENCE)
        self.assertFalse(response.json()["generated"])
        self.assertEqual(response.json()["sources"], [])
        generator.assert_not_called()

    def test_response_exposes_sources_and_uses_context(self):
        generator = Mock()
        generator.generate.return_value = "El préstamo dura siete días calendario [1]."
        with patch("app.get_generator", return_value=generator):
            response = self.client.post("/api/ask", json={"question": "¿Cuántos días dura el préstamo de libros?"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["generated"])
        self.assertEqual(response.json()["sources"][0]["file"], "biblioteca.md")
        self.assertIn("siete días", generator.generate.call_args.args[0][1]["content"])

    def test_model_failure_is_not_disguised_as_answer(self):
        with patch("app.get_generator", side_effect=RuntimeError("download failed")):
            with self.assertLogs("app", level="ERROR"):
                response = self.client.post("/api/ask", json={"question": "préstamo libros"})
        self.assertEqual(response.status_code, 503)

    def test_busy_model_returns_retryable_error(self):
        with patch("app.generation_lock") as lock:
            lock.acquire.return_value = False
            response = self.client.post("/api/ask", json={"question": "préstamo libros"})
        self.assertEqual(response.status_code, 429)


if __name__ == "__main__":
    unittest.main()
