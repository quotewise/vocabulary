"""Run: python3 -m unittest"""

import copy
import unittest

from build import check, render


def make_term(id, **over):
    return {
        "id": id, "term": id.title(), "group": "g", "everyday_phrases": ["so-called " + id],
        "definition": f"What {id} means.", "tests": [], "tell_user": "Say so.",
        "example": {"text": "Hello.", "credited_to": "A. Person", "why": "It fits.", "sources": []},
        "quotewise_labels": [], "quotewise_term": False, "other_usage": "", "wikidata": None,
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

    def test_contents_link_every_term_and_a_rule_parts_the_entries(self):
        md = render(DATA)
        self.assertIn("- [Group](#g): [Alpha](#alpha), [Beta](#beta)", md)
        self.assertIn('\n---\n\n<a id="beta"></a>\n### Beta', md)
        self.assertNotIn('---\n\n<a id="alpha">', md)

    def test_own_term_says_whether_quotewise_stores_a_label(self):
        data = copy.deepcopy(DATA)
        data["terms"][0].update(quotewise_term=True, quotewise_labels=["x"])
        data["terms"][1].update(quotewise_term=True)
        md = render(data)
        self.assertIn("**Our own term.** Quotewise label: `x`", md)
        self.assertIn("**Our own term.** Quotewise has no stored label for it.", md)

    def test_wikidata_item_is_linked_with_how_well_it_fits(self):
        data = copy.deepcopy(DATA)
        data["terms"][0]["wikidata"] = {"id": "Q5", "label": "human", "match": "closeMatch"}
        data["terms"][1]["wikidata"] = {"id": "Q386724", "label": "work", "match": "broadMatch"}
        md = render(data)
        self.assertIn("[human (Q5)](https://www.wikidata.org/wiki/Q5), a close match.", md)
        self.assertIn("[work (Q386724)](https://www.wikidata.org/wiki/Q386724), which is broader.", md)

    def test_unknown_term_is_named(self):
        data = copy.deepcopy(DATA)
        data["terms"][0]["tests"][0]["versus"] = "gamma"
        self.assertEqual(check(data), ["term alpha: test names unknown term gamma"])

    def test_retired_term_points_to_its_replacement(self):
        data = copy.deepcopy(DATA)
        data["terms"][0].update(retired=True, replaced_by="beta")
        self.assertEqual(check(data), [])
        self.assertIn("Retired. Use [Beta](#beta)", render(data))

    def test_retired_term_without_a_usable_replacement_is_named(self):
        for target in (None, "gamma", "alpha"):
            data = copy.deepcopy(DATA)
            data["terms"][0].update(retired=True, replaced_by=target)
            self.assertEqual(
                check(data), [f"term alpha: retired, so replaced_by must name a term in use, not {target}"]
            )


if __name__ == "__main__":
    unittest.main()
