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
result <- run_caudate_ora(bundle, "caudate-ora-run", rlib, executable = cli, python = python)
html <- publish_caudate_ora(result, release, rlib, python)
browseURL(html)
```

Choose a fresh output directory for each run. Select a connected pathway in the viewer to open its elliptical neighborhood. The expected FDR-supported view contains 13 pathways and 10 links after correction across 3,228 tests. For the separate signed Caudate GSEA example, see the [v0.4.3 manuscript reproduction](../r_reproduction_v043/README.md).
