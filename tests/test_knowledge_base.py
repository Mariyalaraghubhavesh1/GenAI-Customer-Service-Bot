import unittest
from src.knowledge_base import KnowledgeBase, chunk_text, extract_text


class KnowledgeBaseTests(unittest.TestCase):
    def test_extract_markdown(self):
        self.assertIn("seven days", extract_text("faq.md", b"Returns in seven days"))

    def test_reject_unsupported_file(self):
        with self.assertRaises(ValueError):
            extract_text("malware.exe", b"data")

    def test_chunking(self):
        chunks = chunk_text("alpha beta gamma " * 20, "sample.txt", 50, 10)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(c.source == "sample.txt" for c in chunks))

    def test_retrieval(self):
        chunks = chunk_text(
            "Returns are accepted within seven calendar days. "
            "Refunds are processed after inspection. Warranty covers defects.",
            "faq.md", 200, 0)
        results = KnowledgeBase(chunks).retrieve("How long can I return an order?")
        self.assertTrue(results)
        self.assertIn("Returns", results[0][0].text)

    def test_empty_index(self):
        self.assertEqual(KnowledgeBase().retrieve("delivery time"), [])


if __name__ == "__main__":
    unittest.main()
