# Mouse cardiac proteomics over-representation example

[Exploratory interactive map](https://lrbarrall.github.io/GeneReticarta/proteomics/#context) · [FDR-supported view](https://lrbarrall.github.io/GeneReticarta/proteomics/) · [Integrated analysis methods](https://lrbarrall.github.io/GeneReticarta/proteomics/comparison.html) · [Build manifest](https://lrbarrall.github.io/GeneReticarta/proteomics/provenance.json)

The live map combines Reactome, WikiPathways, GO Biological Process and Cellular Component, and STRING local clusters on a shared background of 7,119 measured mouse Entrez genes. One BH correction covers all 7,115 tested terms. Use **STRING protein associations** in the same viewer to see the native protein network. These results are conditional on the nominal protein query.

Follow the [build setup](../../docs/MAKE_YOUR_OWN_MAP.md#1-obtain-the-build-software) and activate the Python environment before running these commands from the repository root. The independent validation script also requires SciPy and its NumPy dependency. Install them with `python -m pip install scipy==1.13.1`. For a build without the independent statistical check, skip the `check_real_ora.py` command.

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
gene-reticarta build \
  --query "$data/query.txt" --background "$data/background.txt" \
  --sets "$data/sets.tsv" --config "$data/config.json" \
  --r-library .Rlib \
  --study "PC1468 mouse cardiac injury proteomics" \
  --reference https://doi.org/10.5281/zenodo.23067982 --out pc1468-output
python scripts/check_real_ora.py pc1468-output --source Reactome
```

Open `pc1468-output/index.html`. To prepare the same fixed-graph clustering analysis as the public demo, run `R_LIBS_USER="$PWD/.Rlib" python scripts/publish_demo.py pc1468-output pc1468-demo` and open `pc1468-demo/index.html`.

To regenerate the fixture, download the
normalized workbook from PC1468 and the versioned
`https://reactome.org/download/98/UniProt2Reactome_All_Levels.txt` mapping.
Run `python examples/proteomics_ora/prepare.py WORKBOOK MAPPING EMPTY_OUTPUT_PATH`
with openpyxl 3.1.5. The saved input provenance records the digests.

## Rebuild the integrated map

Use the bundled PC1468 fixture and mouse WikiPathways GMT. Install the Bioconductor dependencies in the R library used for the rebuild. The reference run used AnnotationDbi 1.74.0, org.Mm.eg.db 3.22.0, GO.db 3.23.1, and clusterProfiler 4.20.0. The [build manifest and source checksums](https://lrbarrall.github.io/GeneReticarta/proteomics/comparison-provenance.json) identify the exact annotation inputs. Use a new working directory name for repeat builds.

The commands below download only the mouse taxon 10090 STRING v12.5 files. `links.gz` is the standard combined-score file with the original space-separated format. The pinned mouse OrgDb can be installed into an existing `.Rlib` using the command shown. Install the remaining Bioconductor dependencies for the versions above before running the rebuild.

```sh
data=examples/proteomics_ora
raw=comparison-work
p="$raw/combined-inputs"
export R_LIBS_USER="$PWD/.Rlib"
mkdir "$raw"
cp "$data/wikipathways-20261211-mouse.gmt" "$raw/wp.gmt"
string=https://stringdb-downloads.org/download
curl -fsSL "$string/protein.aliases.v12.5/10090.protein.aliases.v12.5.txt.gz" -o "$raw/aliases.gz"
curl -fsSL "$string/protein.enrichment.terms.v12.5/10090.protein.enrichment.terms.v12.5.txt.gz" -o "$raw/terms.gz"
curl -fsSL "$string/protein.links.v12.5/10090.protein.links.v12.5.txt.gz" -o "$raw/links.gz"
curl -fsSL https://bioconductor.org/packages/3.22/data/annotation/src/contrib/org.Mm.eg.db_3.22.0.tar.gz -o "$raw/org.Mm.eg.db.tar.gz"
R CMD INSTALL -l "$R_LIBS_USER" "$raw/org.Mm.eg.db.tar.gz"
Rscript --vanilla "$data/compare_go.R" "$data" "$raw"
python "$data/prepare_comparisons.py" "$raw" "$data" "$p"
gene-reticarta build \
  --query "$p/combined/query.txt" --background "$p/combined/background.txt" \
  --sets "$p/combined/sets.tsv" --config "$data/config.json" \
  --r-library .Rlib \
  --study "PC1468 mouse cardiac injury | Integrated proteomics ORA" \
  --reference https://doi.org/10.5281/zenodo.23067982 --out "$raw/combined-build"
python scripts/check_real_ora.py "$raw/combined-build" --all-sources > "$raw/combined-validation.json"
python scripts/publish_demo.py "$raw/combined-build" "$raw/combined-site"
Rscript --vanilla "$data/string_layout.R" "$p/string-nodes.tsv" "$p/string-edges.tsv" "$p/string-layout.tsv"
python "$data/render_string.py" "$p" "$p/string-network.html"
python "$data/publish_comparisons.py" "$raw" integrated-proteomics
```

Open `integrated-proteomics/index.html#context`. The HTML includes both enrichment views and the STRING network. The adjacent methods, full term results and manifests are available as separate audit files. The reference build tested 7,115 terms, found 50 at pooled BH FDR < 0.05, and retained 398 STRING associations among 199 connected proteins.
