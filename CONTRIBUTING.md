# Suggest a change

Open an issue or a pull request. Corrections, missing terms and better sources are all welcome, and so is an argument that a definition is wrong.

For a new term or a changed definition, please give:

1. **A source.** Link to a page or a work that uses the term this way, and quote the sentence. If a respected source uses the word differently, tell us that too.
2. **A test.** Name the word it gets confused with, and say how to tell the two apart.
3. **An example.** Use a real quote, with a link that shows the evidence.

If you know who coined a term, or an earlier use than the one we cite, send it. Credit is the point.

## Files

Edit `vocabulary.json`, then run:

```
python3 build.py
python3 -m unittest
```

Commit `VOCABULARY.md` with your change. Do not edit it by hand.

Keep every `id`. To retire a term, set `retired` to `true` and put the new term's `id` in `replaced_by`.

## Terms for contributors

You keep the copyright in what you write. By contributing, you license it to everyone under [CC BY-SA 4.0](LICENSE), the same license that covers the rest of the vocabulary. Quotewise gets no extra rights.
