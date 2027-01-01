#!/usr/bin/env python3
"""Check vocabulary.json and write VOCABULARY.md from it.

Usage: python3 build.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
WIKIDATA_MATCH = {"closeMatch": "a close match", "broadMatch": "which is broader"}


def check(data):
    """Return a list of problems; empty means the file is sound."""
    problems = []
    ids = [t["id"] for t in data["terms"]]
    current = {t["id"] for t in data["terms"] if not t["retired"]}
    questions = [q["id"] for q in data["chooser"]]
    groups = {g["id"] for g in data["groups"]}
    for name, values in (("term", ids), ("chooser question", questions)):
        problems += [f"duplicate {name} id: {v}" for v in sorted({v for v in values if values.count(v) > 1})]
    for t in data["terms"]:
        where = f"term {t['id']}"
        if t["group"] not in groups:
            problems.append(f"{where}: unknown group {t['group']}")
        problems += [f"{where}: test names unknown term {x['versus']}" for x in t["tests"] if x["versus"] not in ids]
        if t["retired"]:
            if t["replaced_by"] not in current:
                problems.append(f"{where}: retired, so replaced_by must name a term in use, not {t['replaced_by']}")
        else:
            problems += [f"{where}: no {k}" for k in ("definition", "tests", "tell_user", "example") if not t[k]]
            if not t["footnotes"] and not t["quotewise_term"]:
                problems.append(f"{where}: needs a footnote or quotewise_term")
    for q in data["chooser"]:
        for a in q["answers"]:
            if a.get("term") not in ids and a.get("question") not in questions:
                problems.append(f"chooser {q['id']}: answer {a['answer']!r} leads nowhere")
    return problems


def link(url, text):
    return f"[{text}]({url})" if url else text


def anchor(id):
    """A permanent link target. It sits on the line above its heading, so a link lands on the heading."""
    return f'<a id="{id}"></a>'


def render_term(t, names, first_note):
    out = [anchor(t["id"]), f"### {t['term']}", ""]
    if t["retired"]:
        out += [f"*Retired. Use [{names[t['replaced_by']]}](#{t['replaced_by']}) instead.*", ""]
    marks = "".join(f"[^{first_note + i}]" for i in range(len(t["footnotes"])))
    out += [t["definition"] + marks, ""]
    if t["everyday_phrases"]:
        out += ["**People also say:** " + "; ".join(f'"{p}"' for p in t["everyday_phrases"]), ""]
    if t["tests"]:
        out += ["**How to tell it apart**", ""]
        out += [f"- From [{names[x['versus']]}](#{x['versus']}): {x['how_to_tell']}" for x in t["tests"]] + [""]
    if t["tell_user"]:
        out += [f"**What to tell people:** {t['tell_user']}", ""]
    if e := t["example"]:
        out += ["**Example**", "", f"> {e['text']}"]
        out += [">", f"> Credited to {e['credited_to']}"] if e["credited_to"] else []
        out += ["", e["why"], ""]
        out += [f"- {link(s['url'], s['title'])}" for s in e["sources"]] + [""]
    if t["other_usage"]:
        out += [f"**Used differently elsewhere:** {t['other_usage']}", ""]
    if w := t["wikidata"]:
        item = link(f"https://www.wikidata.org/wiki/{w['id']}", f"{w['label']} ({w['id']})")
        out += [f"**On Wikidata:** {item}, {WIKIDATA_MATCH[w['match']]}.", ""]
    labels = ", ".join(f"`{x}`" for x in t["quotewise_labels"])
    if t["quotewise_term"]:
        label = f"Quotewise label: {labels}" if labels else "Quotewise has no stored label for it."
        out += [f"**Our own term.** {label}", ""]
    elif labels:
        out += [f"**Quotewise label:** {labels}", ""]
    return out


def render(data):
    names = {t["id"]: t["term"] for t in data["terms"]}
    questions = {q["id"]: n for n, q in enumerate(data["chooser"], 1)}
    out = [
        f"# {data['name']}",
        "",
        "<!-- Generated from vocabulary.json by build.py. Edit the JSON, not this file. -->",
        "",
        data["description"],
        "",
        f"Version {data['version']}, released {data['released']}. Read it at <{data['url']}>.",
        "",
        f"{data['reuse']} License: {link(data['license']['url'], data['license']['name'])}.",
        "",
        f"Credit line: {data['credit_line']}",
        "",
        anchor("contents"),
        "## Contents",
        "",
        "- [Which word do I need?](#which-word)",
    ]
    for g in data["groups"]:
        terms = [f"[{t['term']}](#{t['id']})" for t in data["terms"] if t["group"] == g["id"] and not t["retired"]]
        out.append(f"- [{g['name']}](#{g['id']}): " + ", ".join(terms))
    out += [
        "- [Sources](#sources)",
        "",
        anchor("which-word"),
        "## Which word do I need?",
        "",
        "Start at question 1 with the quote you have. The last two questions stand apart: ask them of any quote. They do not change its type.",
        "",
    ]
    for n, q in enumerate(data["chooser"], 1):
        out.append(f"{n}. {q['question']}")
        for a in q["answers"]:
            if "term" in a:
                to = f"**[{names[a['term']]}](#{a['term']})**"
            else:
                to = f"go to question {questions[a['question']]}"
            out.append(f"   - {a['answer']}: {to}")
    out.append("")
    notes = []
    for g in data["groups"]:
        out += [anchor(g["id"]), f"## {g['name']}", "", g["description"], ""]
        rule = []  # goes between entries, so it is empty before the first
        for t in data["terms"]:
            if t["group"] == g["id"]:
                out += rule + render_term(t, names, len(notes) + 1)
                notes += t["footnotes"]
                rule = ["---", ""]
        out += ["[Back to contents](#contents)", ""]
    out += [anchor("sources"), "## Sources", ""]
    for n, f in enumerate(notes, 1):
        out.append(f"[^{n}]: {f['text']}" + (f" <{f['url']}>" if f["url"] else ""))
    return "\n".join(out).rstrip() + "\n"


def main():
    data = json.loads((HERE / "vocabulary.json").read_text(encoding="utf-8"))
    if problems := check(data):
        sys.exit("\n".join(problems))
    (HERE / "VOCABULARY.md").write_text(render(data), encoding="utf-8")
    print(f"VOCABULARY.md: {len(data['terms'])} terms, version {data['version']}")


if __name__ == "__main__":
    main()
