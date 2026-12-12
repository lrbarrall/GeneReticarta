# Mouse cardiac proteomics over-representation example

[Exploratory interactive map](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/#context) · [FDR-supported view](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/) · [Build manifest](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/provenance.json)

This independent non-transcriptomic example starts from the normalized PC1468
sham versus cardiac-injury protein table. The background contains 7,302
non-contaminant single protein accessions with finite tests. The exploratory
query contains 410 accessions with a source nominal P below 0.05. No retained
individual protein passed the source q-value cutoff of 0.05. The downstream
pathway q values are conditional on that exploratory query.

Reactome v98 Mus musculus UniProt mappings were restricted to the measured
background. Pathways with 10–500 measured accessions were tested. BH was
applied to the 912 size-eligible pathways. Jaccard 0.15 and at least two shared
query accessions define links. The source workbook and mappings are CC0.
The fixture contains derived accession lists and memberships. Per-animal
quantities are available from the original record.

- [PC1468 normalized data](https://doi.org/10.5281/zenodo.23067982)
- [Reactome v98](https://doi.org/10.5281/zenodo.24067822)
- [Reactome data licence](https://reactome.org/license)

```sh
data=examples/proteomics_ora
python -m build_interactive_enrichment_map build \
  --query "$data/query.txt" --background "$data/background.txt" \
  --sets "$data/sets.tsv" --config "$data/config.json" \
  --study "PC1468 mouse cardiac injury proteomics" \
  --reference https://doi.org/10.5281/zenodo.23067982 --out pc1468-output
python scripts/check_real_ora.py pc1468-output --source Reactome
```

Open `pc1468-output/index.html`. To prepare the same fixed-graph clustering analysis as the public demo, run `python scripts/publish_demo.py pc1468-output pc1468-demo` and open `pc1468-demo/index.html`.

To regenerate the fixture, download the
normalized workbook from PC1468 and the versioned
`https://reactome.org/download/98/UniProt2Reactome_All_Levels.txt` mapping.
Run `python examples/proteomics_ora/prepare.py WORKBOOK MAPPING EMPTY_OUTPUT_PATH`
with openpyxl 3.1.5. The saved input provenance records the digests.
