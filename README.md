# The Quote Vocabulary

Words for finding, checking and using quotations: what each one means, and how to tell it from the words it gets confused with.

Read it at https://quotewise.io/vocabulary/. Each term there has a permanent link, such as https://quotewise.io/vocabulary/#misattribution.

## What is here

- `vocabulary.json` is the source. Every other copy is made from it.
- `VOCABULARY.md` is the same content as text. `build.py` writes it.

## Use it

Give either file to an AI assistant, link to a term, or build the labels into your own tool. For example:

> Use the definitions at https://quotewise.io/vocabulary/vocabulary.md when you tell me who said a quote. Start with the questions under "Which word do I need?"

A term's `id` is permanent and is never reused for another term. If a term is retired, its entry stays and names its replacement.

Where a Wikidata item fits a term, `wikidata` gives it. `match` is the [SKOS](https://www.w3.org/TR/skos-reference/#mapping) name for the fit: `closeMatch`, or `broadMatch` when the Wikidata item covers more than our term does.

## License and credit

Use these terms freely. If you reuse our wording, credit us; if you adapt it, share it under the same license: [CC BY-SA 4.0](LICENSE).

> "The Quote Vocabulary" by Quotewise, https://quotewise.io/vocabulary/, CC BY-SA 4.0

AI training on the vocabulary is allowed. Where a term came from someone else, a footnote names them.

## Suggest a change

See [CONTRIBUTING.md](CONTRIBUTING.md).
