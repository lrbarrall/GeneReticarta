"""Prepare GeneReticarta inputs from the GSE14308 annotation snapshots."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
import shutil
import sqlite3
import tarfile
from tempfile import TemporaryDirectory


def go_labels(path):
    labels = {}
    for stanza in path.read_text(encoding="utf-8").split("\n[Term]\n")[1:]:
        stanza = stanza.split("\n[", 1)[0]
        fields = dict(line.split(": ", 1) for line in stanza.splitlines() if ": " in line)
        if fields.get("is_obsolete") != "true":
            labels[fields["id"]] = fields["name"]
    return labels


def prepare(downloads, output):
    with (downloads / "naive.vs.th1.rnk").open() as handle:
        ranks = [(row["ID"], float(row["t"])) for row in csv.DictReader(handle, delimiter="\t")]
    background = {gene for gene, _ in ranks}
    query = sorted(ranks, key=lambda rank: (-rank[1], rank[0]))[:300]
    if len(ranks) != 12000 or len(background) != 12000 or query[-1][1] <= 0:
        raise ValueError("Expected 12,000 unique ranked genes and 300 positive query scores.")

    names = {}
    for line in (downloads / "kegg-names.tsv").read_text().splitlines():
        pathway, name = line.split("\t")
        names[pathway] = name.removesuffix(" - Mus musculus (house mouse)")
    kegg = defaultdict(set)
    for line in (downloads / "kegg-links.tsv").read_text().splitlines():
        gene, pathway = line.split("\t")
        if gene.removeprefix("mmu:") in background:
            kegg[pathway.removeprefix("path:")].add(gene.removeprefix("mmu:"))

    labels = go_labels(downloads / "go-basic.obo")
    output.mkdir()
    (output / "query.txt").write_text("".join(f"{gene}\n" for gene, _ in query))
    (output / "background.txt").write_text("".join(f"{gene}\n" for gene, _ in ranks))
    with (output / "sets.tsv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(("uid", "source", "term_id", "term", "source_url", "genes"))

        def write(source, term_id, label, url, genes):
            writer.writerow((f"{source}::{term_id}", source, term_id, label, url, ";".join(genes)))

        for line in (downloads / "mouse.reactome.gmt").read_text().splitlines():
            label, term_id, *genes = line.split("\t")
            write("Reactome", term_id, label.partition("_")[2].replace("_", " "), "", genes)
        for pathway, genes in sorted(kegg.items()):
            write("KEGG", pathway, names[pathway], f"https://www.kegg.jp/pathway/{pathway}", sorted(genes))

        with TemporaryDirectory() as temp:
            database = Path(temp) / "mouse.sqlite"
            with tarfile.open(downloads / "org.Mm.eg.db.tar.gz") as archive:
                member = archive.extractfile("org.Mm.eg.db/inst/extdata/org.Mm.eg.sqlite")
                with member, database.open("wb") as destination:
                    shutil.copyfileobj(member, destination)
            connection = sqlite3.connect(database)
            try:
                for branch, table in (("BP", "go_bp_all"), ("CC", "go_cc_all"), ("MF", "go_mf_all")):
                    genes_by_term = defaultdict(set)
                    for term_id, gene in connection.execute(
                        f"SELECT go_id, gene_id FROM {table} JOIN genes USING (_id)"
                    ):
                        if gene in background and term_id and term_id.startswith("GO:"):
                            genes_by_term[term_id].add(gene)
                    for term_id, genes in sorted(genes_by_term.items()):
                        write(f"GO {branch}", term_id, labels.get(term_id, term_id),
                              f"https://amigo.geneontology.org/amigo/term/{term_id}", sorted(genes))
            finally:
                connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downloads", type=Path)
    parser.add_argument("output", type=Path, help="New directory for the canonical inputs")
    options = parser.parse_args()
    prepare(options.downloads, options.output)
