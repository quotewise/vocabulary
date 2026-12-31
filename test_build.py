"""Run: python3 -m unittest"""

import copy
import unittest

from build import check, render


def make_term(id, **over):
    return {
        "id": id, "term": id.title(), "group": "g", "everyday_phrases": ["so-called " + id],
        "definition": f"What {id} means.", "tests": [], "tell_user": "Say so.",
        "example": {"text": "Hello.", "credited_to": "A. Person", "why": "It fits.", "sources": []},
        "quotewise_labels": [], "quotewise_term": False, "other_usage": "",
        "footnotes": [{"text": f"Source for {id}.", "url": "https://example.org/" + id}],
        "retired": False, "replaced_by": None, **over,
    }  # fmt: skip


DATA = {
    "name": "Vocabulary", "description": "Words.", "version": "9.8.7", "released": "2027-01-01",
    "url": "https://example.org/", "license": {"name": "CC BY-SA 4.0", "url": "https://example.org/license"},
    "reuse": "Use these terms freely.", "credit_line": "Credit us.",
    "groups": [{"id": "g", "name": "Group", "description": "A group."}],
    "chooser": [{"id": "one", "question": "Which?", "answers": [{"answer": "This", "term": "alpha"}]}],
    "terms": [
        make_term("alpha", tests=[{"versus": "beta", "how_to_tell": "Look."}]),
        make_term("beta", tests=[{"versus": "alpha", "how_to_tell": "Look."}]),
    ],
}  # fmt: skip


class BuildTest(unittest.TestCase):
    def test_markdown_carries_terms_footnotes_license_and_version(self):
        self.assertEqual(check(DATA), [])
        md = render(DATA)
        for text in ("### Alpha", "### Beta", "Source for alpha.", "Source for beta.", "CC BY-SA 4.0", "9.8.7"):
            self.assertIn(text, md)

    def test_unknown_term_is_named(self):
        data = copy.deepcopy(DATA)
        data["terms"][0]["tests"][0]["versus"] = "gamma"
        self.assertEqual(check(data), ["term alpha: test names unknown term gamma"])

    def test_retired_term_points_to_its_replacement(self):
        data = copy.deepcopy(DATA)
        data["terms"][0].update(retired=True, replaced_by="beta")
        self.assertIn("Retired. Use [Beta](#beta)", render(data))


if __name__ == "__main__":
    unittest.main()
