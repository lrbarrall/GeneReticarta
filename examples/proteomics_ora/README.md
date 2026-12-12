# Mouse cardiac proteomics over-representation example

[Exploratory interactive map](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/#context) · [FDR-supported view](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/) · [Integrated analysis methods](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/comparison.html) · [Build manifest](https://lrbarrall.github.io/interactive-gene-set-enrichment-maps/proteomics/provenance.json)

The live map combines Reactome, WikiPathways, GO Biological Process and Cellular Component, and STRING local clusters on a shared background of 7,119 measured mouse Entrez genes. One BH correction covers all 7,115 tested terms. Use **STRING protein associations** in the same viewer to see the native protein network. These results are conditional on the nominal protein query.

## Original Reactome-only fixture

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

## Rebuild the integrated map

Use the existing PC1468 fixture and the dated mouse WikiPathways GMT, the mouse STRING 12.5 species files, and the Bioconductor annotation versions listed in the integrated analysis methods. Copy the included CC0 mouse WikiPathways GMT into `comparison-work/wp.gmt`. Download the three STRING files into the same directory as `aliases.gz`, `terms.gz`, and `links.gz`. The STRING files are mouse taxon 10090 downloads for protein aliases, enrichment terms, and scored protein links. A verified input checksum for each source is in the integrated map's provenance.

```sh
data=examples/proteomics_ora
raw=comparison-work
p="$raw/combined-inputs"
Rscript --vanilla "$data/compare_go.R" "$data" "$raw"
python "$data/prepare_comparisons.py" "$raw" "$data" "$p"
python -m build_interactive_enrichment_map build \
  --query "$p/combined/query.txt" --background "$p/combined/background.txt" \
  --sets "$p/combined/sets.tsv" --config "$data/config.json" \
  --study "PC1468 mouse cardiac injury | Integrated proteomics ORA" \
  --reference https://doi.org/10.5281/zenodo.23067982 --out "$raw/combined-build"
python scripts/check_real_ora.py "$raw/combined-build" --all-sources > "$raw/combined-validation.json"
python scripts/publish_demo.py "$raw/combined-build" "$raw/combined-site"
Rscript --vanilla "$data/string_layout.R" "$p/string-nodes.tsv" "$p/string-edges.tsv" "$p/string-layout.tsv"
python "$data/render_string.py" "$p" "$p/string-network.html"
python "$data/publish_comparisons.py" "$raw" integrated-proteomics
```

Open `integrated-proteomics/index.html#context`. The HTML includes both enrichment views and the STRING network. The adjacent methods, full term results and manifests are available as separate audit files.
