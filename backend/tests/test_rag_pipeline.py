import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.ai.rag_pipeline import run_rag


class RagPipelineTests(unittest.TestCase):
    def setUp(self):
        self.user = SimpleNamespace(
            language_pref="en",
            age=30,
            gender="Female",
            occupation="Farmer",
            state="Telangana",
            district=None,
            income=50000,
            category="OBC",
            disability=False,
            disability_type=None,
            family_size=None,
            dependents_count=None,
            household_type=None,
        )

    @patch("app.ai.rag_pipeline.retrieve_chunks", return_value=[])
    @patch("app.ai.rag_pipeline.semantic_search", return_value=[])
    def test_no_sources_returns_clear_insufficient_evidence(self, _search, _chunks):
        answer, scheme_refs, citations = run_rag(object(), self.user, "What are my rights?")

        self.assertIn("couldn't find", answer)
        self.assertEqual(scheme_refs, [])
        self.assertEqual(citations, [])

    @patch("app.ai.rag_pipeline.generate_text", return_value="The catalog lists this scheme.")
    @patch("app.ai.rag_pipeline.retrieve_chunks", return_value=[])
    @patch("app.ai.rag_pipeline.semantic_search")
    def test_answer_sources_are_returned_with_verification_status(self, search, _chunks, generate):
        scheme = SimpleNamespace(
            id="scheme-id",
            scheme_name="Sample scheme",
            state="Central",
            description="A scheme description.",
            benefits="A stated benefit.",
            documents=["Proof of income"],
            eligibility={"max_income": 100000},
            application_link=None,
            source_verified=False,
            source_title=None,
            source_url=None,
            issuing_authority=None,
            publication_date=None,
            source_language=None,
        )
        search.return_value = [scheme]

        answer, refs, citations = run_rag(object(), self.user, "Tell me about this scheme.")

        self.assertEqual(answer, "The catalog lists this scheme.")
        self.assertEqual(refs, ["scheme-id"])
        self.assertFalse(citations[0]["is_verified"])
        self.assertIn("untrusted data", generate.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
