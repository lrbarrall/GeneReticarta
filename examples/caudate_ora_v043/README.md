# Rebuild the Caudate ORA map in RStudio

This example starts with the published BrainSeq caudate differential-expression table and uses `GeneReticarta::gene_reticarta()` from the archived v0.4.3 release. The walkthrough, coding-gene mapping, and membership reconstruction files come from this GitHub directory. The script downloads the study table from the publisher and the versioned GO Biological Process library from Enrichr. You can supply local copies using `source_file` and `enrichr_gmt`. [BrainSeq source study](https://doi.org/10.1038/s41593-022-01182-7) · [Enrichr](https://doi.org/10.1093/nar/gkw377)

## Setup

Download or clone this repository. Open RStudio with the repository root as its working directory. Use R 4.6.1 and Python 3.12 on macOS or Ubuntu. Run these commands from the repository root in the Terminal pane:

```sh
curl -fL https://codeload.github.com/lrbarrall/GeneReticarta/tar.gz/51577b950200833fb0c4666ed4b3bb9a29d2fa84 -o GeneReticarta-v0.4.3-source.tar.gz
tar -xzf GeneReticarta-v0.4.3-source.tar.gz
release="GeneReticarta-51577b950200833fb0c4666ed4b3bb9a29d2fa84"
python3.12 -m venv .venv-caudate-v043
.venv-caudate-v043/bin/python -m pip install --no-deps "$release/software/gene_reticarta-0.4.3-py3-none-any.whl"
Rscript --vanilla "$release/scripts/install_r_dependencies.R" .Rlib-caudate-v043
R CMD INSTALL --library=.Rlib-caudate-v043 "$release/software/GeneReticarta"
```

The installer creates `.Rlib-caudate-v043` on your machine using the release's CRAN lock file. It contains installed packages for your operating system and R version.

## Run in the RStudio console

```r
bundle <- "examples/caudate_ora_v043"
rlib <- ".Rlib-caudate-v043"
release <- "GeneReticarta-51577b950200833fb0c4666ed4b3bb9a29d2fa84"
python <- normalizePath(".venv-caudate-v043/bin/python")
cli <- normalizePath(".venv-caudate-v043/bin/gene-reticarta")

source(file.path(bundle, "rebuild_caudate_ora.R"))
inputs <- prepare_caudate_ora(bundle, "caudate-ora-run", python)
loadNamespace("GeneReticarta", lib.loc = rlib)
stopifnot(packageVersion("GeneReticarta") == "0.4.3",
          identical(system2(cli, "--version", stdout = TRUE), "0.4.3"))

result <- GeneReticarta::gene_reticarta(
  query = inputs$query,
  background = inputs$background,
  gene_sets = inputs$gene_sets,
  config = inputs$config,
  r_library = rlib,
  executable = cli,
  out = file.path(inputs$output, "map")
)
html <- publish_caudate_ora(result, release, rlib, python)
browseURL(html)
```

Choose a fresh output directory for each run. Select a connected pathway in the viewer to open its elliptical neighborhood. The expected FDR-supported view contains 13 pathways and 10 links after correction across 3,228 tests. For the separate signed Caudate GSEA example, see the [v0.4.3 manuscript reproduction](../r_reproduction_v043/README.md).

## Build the combined Reactome, KEGG and GO viewer

Use the same archived v0.4.3 setup above. From the root of the downloaded walkthrough checkout, run:

```r
inputs <- prepare_caudate_ora(bundle, "caudate-combined-run", python,
                              multi_source = TRUE)
loadNamespace("GeneReticarta", lib.loc = rlib)
stopifnot(packageVersion("GeneReticarta") == "0.4.3",
          identical(system2(cli, "--version", stdout = TRUE), "0.4.3"))

result <- GeneReticarta::gene_reticarta(
  query = inputs$query,
  background = inputs$background,
  gene_sets = inputs$gene_sets,
  config = inputs$config,
  r_library = rlib,
  executable = cli,
  study = "BrainSeq caudate | Reactome, KEGG and GO ORA",
  out = file.path(inputs$output, "map")
)
html <- publish_caudate_ora(result, ".", rlib, python, max_pathways = 100)
browseURL(html)
```

The preparation step writes `query.txt`, `background.txt`, and `combined-sets.tsv` from the public inputs. The explicit R command runs ORA using the archived v0.4.3 engine and R interface. The publisher comes from this walkthrough checkout and applies its 100-pathway display option. The workflow retains frozen GO BP and downloads GO CC 2025, GO MF 2025, Reactome Pathways 2024, and KEGG 2021 Human from Enrichr. The four additional GMT files are saved under `prepared-inputs/`. Supply `additional_gmt_dir` to reuse those exact files in a later run.

The analysis applies pooled Benjamini–Hochberg correction across all eligible pathways. The viewer selects a shared pool of up to 100 across all five collections, ordered by adjusted P, then nominal P, then pathway ID. Each view applies its own evidence criteria within this pool. Select a connected pathway to open its elliptical neighborhood. The reference run tested 6,007 terms. The FDR-supported view contained 31 pathways and 39 links. The exploratory view contained 82 pathways and 97 links, including two KEGG pathways. Counts can change if the upstream library files change. Full results are in `map/tables/all_terms.tsv`.
