# Tedim-Bible-Corpus

Build a Tedim vocabulary list, speech prompts and optional translation review files locally with Python 3.10 or later. No external libraries or network calls are needed during extraction.

## Start with the vocabulary

Open vocabulary.csv as UTF-8 in a spreadsheet. Sort by frequency, then look up first_ref in verses.jsonl to see the context. Add English and Myanmar meanings after native-speaker review. The verified field starts as false. A word form may have multiple senses or be a name, inflection or spelling variant.

## Rebuild

Use authorized local copies of the JSON files from [dalsuum/bible at b490470](https://github.com/dalsuum/bible/tree/b49047068130887455dc8f760ebe2e0f3d94c6b0/json). Place them in raw/ beside corpus.py. The source identifier tedim1932 is a file label. Its historical edition has not been independently established.

```sh
python -m unittest
python corpus.py raw/tedim1932.json --english raw/web2000.json --myanmar raw/judson1835.json --output private
```

Omit both optional languages for Tedim alone. Use a new output folder each run to protect edits.

## Results from the pinned files

| File | Contents |
| --- | --- |
| verses.jsonl | 30,715 Tedim records across 66 books, including 272 merged ranges |
| vocabulary.csv | 832,296 tokens and 19,443 distinct forms |
| prompts.csv | 7,929 unique candidate readings of 5–18 tokens without digits |
| parallel.jsonl | 30,000 exact reference matches across all three editions |
| review.csv | 1,581 distinct references lacking an exact match in one or more editions |
| summary.json | Source identifiers, SHA-256 digests and counts |

IDs use book.chapter.verse with an optional inclusive end verse. For example, 01.001.017-018 spans two verses. Only verse text is included. Whitespace is collapsed and Unicode normalized to NFC. Counts ignore case, preserve internal hyphens and normalize internal curly apostrophes. Trailing apostrophes are excluded, which can combine grammatical forms.

Matching references alone cannot establish translation equivalence. Inspect merged verses, different numbering and surrounding context before training. Check reading candidates for fragments and names before recording. No audio is included.

## Permissions

Keep generated files private pending confirmation of rights for each use, including training, redistribution and recording. The upstream software license alone does not establish permissions for individual translations. Obtain speaker consent separately. The public project contains code and aggregate results only.
