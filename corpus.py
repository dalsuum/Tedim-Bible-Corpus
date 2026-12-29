"""Build private review files from Lai Siangtho JSON, using Python 3.10+."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import re
import unicodedata

WORD = re.compile(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*")


def words(text):
    return WORD.findall(text.casefold().replace("’", "'"))


def read(path, language):
    raw = Path(path).read_bytes()
    doc = json.loads(raw)
    info = doc["info"]
    if info["language"]["iso"]["639-3"] != language:
        raise ValueError(f"Unexpected language in {path}")
    rows = {}
    for b, book in doc["book"].items():
        for c, chapter in book["chapter"].items():
            for v, row in chapter["verse"].items():
                key = int(b), int(c), int(v), int(row.get("merge", v))
                text = unicodedata.normalize("NFC", " ".join(row["text"].split()))
                if not text or key in rows or min(key) < 1 or key[3] < key[2]:
                    raise ValueError(f"Invalid record {key} in {path}")
                rows[key] = text
    if not rows:
        raise ValueError("Empty edition")
    return rows, dict(edition=info["identify"], records=len(rows),
                      sha256=hashlib.sha256(raw).hexdigest())


def ref(key):
    b, c, v, end = key
    return f"{b:02}.{c:03}.{v:03}" + (f"-{end:03}" if end != v else "")


def build(tedim, english, myanmar, output):
    data, sources = {}, {}
    for lang, path in [('ctd', tedim), ('eng', english), ('mya', myanmar)]:
        if path:
            data[lang], sources[lang] = read(path, lang)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)

    def table(name, header, rows):
        with (out / (name + '.csv')).open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    def lines(name, rows):
        with (out / (name + '.jsonl')).open('w', encoding='utf-8') as f:
            for row in rows:
                print(json.dumps(row, ensure_ascii=False), file=f)

    counts, first, prompts = Counter(), {}, {}
    ted = data['ctd']
    for k in sorted(ted):
        tokens = words(ted[k])
        counts.update(tokens)
        for word in tokens:
            first.setdefault(word, ref(k))
        if 5 <= len(tokens) <= 18 and not any(ch.isdigit() for ch in ted[k]):
            prompts.setdefault(ted[k], ref(k))
    table('vocabulary', ['word', 'frequency', 'first_ref', 'english', 'myanmar', 'verified'],
          ((w, n, first[w], '', '', 'false') for w, n in counts.most_common()))
    table('prompts', ['id', 'text', 'status'],
          ((i, t, 'review') for t, i in prompts.items()))
    lines('verses', (dict(id=ref(k), book=k[0], chapter=k[1], verse=k[2],
                          end=k[3], ctd=ted[k]) for k in sorted(ted)))
    common = set.intersection(*(set(rows) for rows in data.values()))
    if len(data) > 1:
        lines('parallel', (dict(id=ref(k), verified=False,
                                **{l: rows[k] for l, rows in data.items()})
                           for k in sorted(common)))
        unmatched = set.union(*(set(rows) for rows in data.values())) - common
        table('review', ['id', 'missing_exact_range'],
              ((ref(k), ' '.join(l for l in data if k not in data[l])) for k in sorted(unmatched)))
    summary = dict(sources=sources, books=len({k[0] for k in ted}),
                   merged=sum(k[2] != k[3] for k in ted), tokens=sum(counts.values()),
                   distinct_forms=len(counts), prompt_candidates=len(prompts),
                   parallel_candidates=len(common) if len(data) > 1 else 0)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tedim')
    parser.add_argument('--english')
    parser.add_argument('--myanmar')
    parser.add_argument('--output', default='private')
    print(json.dumps(build(**vars(parser.parse_args())), indent=2))
