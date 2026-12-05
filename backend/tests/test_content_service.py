import unittest

from app.services.content_service import extract_text, split_text
from app.utils.exceptions import ValidationError


class ContentServiceTests(unittest.TestCase):
    def test_extracts_utf8_text(self):
        text = extract_text("notice.txt", "text/plain", "नमस्ते policy".encode("utf-8"))

        self.assertEqual(text, "नमस्ते policy")

    def test_rejects_unsupported_document_types(self):
        with self.assertRaises(ValidationError):
            extract_text("notice.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", b"data")

    def test_chunks_cover_long_text_with_bounded_size(self):
        text = "word " * 800
        chunks = split_text(text)

        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(0 < len(chunk) <= 1200 for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
