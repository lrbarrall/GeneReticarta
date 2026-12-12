"""Prepare the PC1468 mouse cardiac proteomics ORA example from pinned source files."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import re

from openpyxl import load_workbook

PROTEOMICS_MD5 = "dd3068e2b44adc9273d6788f39098185"
ACCESSION = re.compile(r"[A-Z0-9]{6,10}")


def build(workbook, reactome, output):
    data_hash = hashlib.md5(workbook.read_bytes()).hexdigest()
    if data_hash != PROTEOMICS_MD5:
        raise ValueError("The protein workbook does not match the archived normalized table.")
    wb = load_workbook(workbook, read_only=True, data_only=True)
    sheet = wb["Proteins"].values
    header = next(sheet)
    columns = [header.index(k) for k in ("ProteinGroups", "Contaminant", "pvalue_Treatment/Sham", "qvalue_Treatment/Sham")]
    rows = {}
    excluded = defaultdict(int)
    for row in sheet:
        protein, contaminant, p, q = (row[k] for k in columns)
        if contaminant is not False:
            excluded["contaminant_or_unknown"] += 1
            continue
        if not isinstance(protein, str) or not ACCESSION.fullmatch(protein):
            excluded["non_single_accession"] += 1
            continue
        if not all(isinstance(x, (int,float)) and math.isfinite(x) and 0 <= x <= 1 for x in (p,q)):
            excluded["no_finite_test"] += 1
            continue
        if protein in rows:
            raise ValueError("Repeated retained protein accession: "+protein)
        rows[protein] = (p,q)
    wb.close()

    # The eligible background uses the same assay and protein-level contrast.
    query = {acc for acc, (p, _) in rows.items() if p < .05}
    memberships = defaultdict(set)
    names = {}
    with reactome.open() as handle:
        for accession, stable, url, title, _, species in csv.reader(handle, delimiter="\t"):
            if species == "Mus musculus" and stable.startswith("R-MMU-") and accession in rows:
                memberships[stable].add(accession)
                names[stable] = (title, url)
    output.mkdir(parents=True, exist_ok=False)
    for name, values in [("query.txt",query),("background.txt",rows)]:
        (output/name).write_text("\n".join(sorted(values))+"\n")
    with (output/"sets.tsv").open("w",newline="") as handle:
        writer=csv.writer(handle,delimiter="\t",lineterminator="\n")
        writer.writerow(["uid","source","term_id","term","source_url","genes"])
        for stable, members in sorted(memberships.items()):
            title,url=names[stable]
            writer.writerow([stable,"Reactome",stable,title,url,";".join(sorted(members))])
    settings = dict(min_set_size=10,max_set_size=500,nominal_p_cutoff=.05,fdr_cutoff=.05,
                    min_hits=3,min_shared_genes=2,min_jaccard=.15,stability_runs=0,apply_source_caps=False)
    (output/"config.json").write_text(json.dumps(settings,indent=2)+"\n")
    summary = dict(workbook_md5=data_hash,reactome_sha256=hashlib.file_digest(reactome.open("rb"),"sha256").hexdigest(),
                   background=len(rows),query=len(query),protein_q_below_0_05=sum(q < .05 for _,q in rows.values()),
                   excluded=dict(excluded),mapped_background=len(set().union(*memberships.values())),
                   tested_size_eligible=sum(10<=len(m)<=500 for m in memberships.values()))
    (output/"input-provenance.json").write_text(json.dumps(summary,indent=2)+"\n")


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    for name in ("workbook","reactome","output"):cli.add_argument(name,type=Path)
    args=cli.parse_args()
    build(args.workbook,args.reactome,args.output)
