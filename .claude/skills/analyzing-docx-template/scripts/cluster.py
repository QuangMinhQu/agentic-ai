#!/usr/bin/env python3
"""Step 4: cluster the direct formatting that no style name can hold.

A role is defined with nothing to choose:

    a role is a maximal set of paragraphs whose DIRECT (non-inherited) property record is
    identical.

officecli makes that exact: it reports `effective.<prop>` for an inherited value and the
bare property for one set locally, so the feature set is whatever the template itself chose
to override -- data, not a decision. An earlier version clustered on a hand-picked
`(size, bold, italic)` tuple; on three templates it collapsed 39/27/11 distinct formats down
to 6/7/4, merging exactly the axes that carried the meaning.

    cluster.py --evidence template.evidence

Reads  `<evidence>/paragraphs.tsv` (written by the officecli query in step 4).
Writes `<evidence>/clusters.tsv`; prints the ranked list with sample text.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import sys
from pathlib import Path

# Clusters with no real text are capped, because they are spacing artefacts and a long tail
# of them buries the ones that matter. Clusters WITH real text are never capped -- measured
# 2026-08-08: one template has 14 clusters, the old block printed the top 12, and #13 carried
# real text. A cluster nobody is shown cannot become a role, which is the flattening finding
# one level up.
EMPTY_CLUSTER_CAP = 12


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path)
    args = parser.parse_args()

    source = args.evidence / "paragraphs.tsv"
    if not source.is_file():
        print("STOP: %s does not exist -- run `survey.py --tpl <template.docx>` first; its\n       step 4 writes this file." % source,
              file=sys.stderr)
        return 2

    groups: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for line in source.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        if len(fields) < 4 or fields[1] != "[Normal]":
            continue        # already on a named style -- reachable without a role
        record = " ".join(x for x in fields[3:] if not x.endswith("="))
        if record:
            groups[record].append((fields[0], fields[2].strip('"')))

    # Ties broken by the record itself, not by insertion order. Two clusters with the same
    # paragraph count used to land in whichever order the dict happened to hold them, so an
    # unrelated change upstream could swap them -- and `pick.json` addresses clusters BY
    # NUMBER, which means the swap silently repoints a role at different geometry.
    ranked = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    rows, shown = [], 0
    for number, (record, items) in enumerate(ranked, 1):
        # A short fingerprint of what this cluster IS, printed beside the number and written
        # into the TSV. The number is a rank and ranks move: measured 2026-08-16, widening the
        # survey by one property renumbered the figure-caption cluster from #15 to #14, and a
        # curated `pick.json` saying `"cluster": 15` then compiled against a body cluster. The
        # compiler caught it only because that map happened to account for every cluster; with
        # a less complete `skipped` list it would have compiled the wrong geometry in silence.
        # `pick.json` may carry `"fingerprint": "…"` beside `"cluster": N`, and compile_map.py
        # verifies the pair.
        fp = hashlib.sha256(record.encode()).hexdigest()[:4]
        in_table = sum(1 for path, _ in items if "/tbl" in path)
        # `text.strip()`, not `text`: a paragraph holding a single space is not real text,
        # and counting it as such forces step 5 to write a `skipped` reason for a cluster
        # that carries nothing. Measured 2026-08-11 on the Springer template -- 5 of its 90
        # "real text" clusters were whitespace-only spacer paragraphs.
        body = [text for path, text in items
                if "/tbl" not in path and text.strip() and text != "(empty)"]
        rows.append("%d\t%d\t%d\t%d\t%s\t%s"
                    % (number, len(items), in_table, len(body), record, fp))
        if not body and shown >= EMPTY_CLUSTER_CAP:
            continue
        shown += 1
        where = ("body" if in_table == 0 else
                 "ALL IN TABLE CELLS -- data, not a role" if in_table == len(items) else
                 "%d of %d in table cells" % (in_table, len(items)))
        print("#%-2d (%s)  %3d paragraphs  [%s]\n     %s"
              % (number, fp, len(items), where, record))
        for text in (body or [t for _, t in items])[:3]:
            print("       | %s" % (text[:86] if text else "(empty paragraph)"))
        print()
    (args.evidence / "clusters.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
