"""Reconstruct the exact frozen BrainSeq GO BP membership table from Enrichr."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gmt", type=Path, help="Use a previously downloaded Enrichr file")
    parser.add_argument("--output", type=Path, default=ROOT / "sets.tsv")
    args = parser.parse_args()
    spec = json.loads((ROOT / "membership_provenance.json").read_text())
    if args.gmt:
        source = args.gmt.read_bytes()
    else:
        with urlopen(spec["enrichr_download"], timeout=60) as response:
            source = response.read()
    library = {}
    for line in source.decode("utf-8-sig").splitlines():
        term, _, *genes = line.split("\t")
        if term in library:
            raise SystemExit(f"Duplicate pathway in Enrichr input: {term}")
        library[term] = {gene.split(",", 1)[0].strip() for gene in genes if gene.strip()}
    for term, changes in spec["membership_changes"].items():
        library[term].difference_update(changes["remove"])
        library[term].update(changes["add"])

    # Render and verify the archived table before writing the requested output.
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t")
    writer.writerow(["uid", "source", "term_id", "term", "source_url", "genes"])
    for identifier in spec["pathway_order"]:
        name, term_id = re.fullmatch(r"(.+) \((GO:\d+)\)", identifier).groups()
        writer.writerow([
            f"GO_Biological_Process_2025::{identifier}", "GO BP", term_id, name,
            f"https://amigo.geneontology.org/amigo/term/{term_id}",
            ";".join(sorted(library[identifier])),
        ])
    result = buffer.getvalue().encode("utf-8")
    digest = sha256(result).hexdigest()
    if digest != spec["frozen_sets_sha256"]:
        raise SystemExit("The reconstructed memberships do not match the frozen study input. Check the upstream library or use the recorded Enrichr download.")
    with args.output.open("xb") as handle:
        handle.write(result)
    print(f"{digest}  {args.output}")


if __name__ == "__main__":
    main()
