# Reproduce GeneReticarta v0.4.3 from R

This workflow rebuilds the manuscript analyses using the archived v0.4.3 release at commit `51577b950200833fb0c4666ed4b3bb9a29d2fa84`. It uses the GeneReticarta R interface for the manuscript ORA builds. That interface invokes the release's Python CLI, and the GSEA viewer builder uses Python.

GeneReticarta v0.4.3 is the software release. R 4.6.1 is the interpreter used for the verified run.

## Rebuild just the elliptical Caudate map

Install R 4.6.1 and Python 3.12. Open this directory in RStudio and run:

```r
source("reproduce_caudate.R")
reproduce_caudate(bundle_dir = ".", output_dir = "caudate-reproduction")
```

The script downloads the pinned GitHub source and restores its locked R dependencies. For the BMC package, extract Additional files 3 and 4 separately, open `R-reproduction-v0.4.3/` from Additional file 3 in RStudio, and pass the extracted `genereticarta-0.4.3` directory as `release_dir`. You can also pass `r_library` to reuse an existing locked library and `python` to specify the path to Python 3.12.

Open `caudate-reproduction/caudate-viewer/index.html` and select a connected pathway to see its elliptical neighborhood. The archived signed GSEA viewer has 31 FDR-supported pathways and 80 links, 78 exploratory pathways and 200 links, and 14 other significant pathways in a separate table. The script checks that the HTML and network data match the v0.4.3 archive byte for byte before writing `verification.tsv`. It imports the archived GO and Reactome enrichment statistics and leading edges. The Caudate ORA runs below start from gene lists and report their own results.

## Rebuild all manuscript examples

Use R 4.6.1 and Python 3.12 on macOS or Ubuntu. On Windows, use [Ubuntu under WSL](../../docs/WINDOWS.md). Download and extract these two ZIPs into separate directories:

| Download | Set the variable to… | SHA-256 |
| --- | --- | --- |
| [Manuscript inputs from Additional file 3](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-manuscript-inputs.zip) | `supplement` is the directory containing `brainseq-ora/` and `data/`. | [Checksum file](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-manuscript-inputs.zip.sha256) |
| [Archived v0.4.3 software, Additional file 4](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-reproducibility.zip) | `release` is the extracted `genereticarta-0.4.3/` directory containing `scripts/` and `software/`. | [Checksum file](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-reproducibility.zip.sha256) |

The smaller GitHub inputs ZIP contains the same BrainSeq ORA inputs and frozen ReHeaT table used by the full manuscript workflow. You can also use the extracted published Additional file 3 directly. Run the following commands from this workflow’s directory.

```sh
release="/absolute/path/to/genereticarta-0.4.3"
supplement="/absolute/path/to/extracted-additional-file-3"
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install "$release/software/gene_reticarta-0.4.3-py3-none-any.whl" scipy==1.13.1
Rscript --vanilla reproduce.R "$release" "$supplement" reproduction-output
```

Choose a new output directory for each run. The script restores the archived CRAN lock into `reproduction-output/Rlib` and installs the archived R interface there. Restoring the lock requires network access to CRAN. By default, the BrainSeq membership reconstruction downloads the versioned Enrichr library and verifies the reconstructed TSV against the archived SHA-256. To use a previously downloaded copy of that library, pass its path as the fourth argument.

## Outputs and expected counts

| ORA run | Tests | BH FDR < 0.05 | Corrected links |
| --- | ---: | ---: | ---: |
| Caudate pooled | 3,228 | 13 | 10 |
| Caudate higher expression | 3,228 | 12 | 19 |
| Caudate lower expression | 3,228 | 0 | 0 |
| Integrated PC1468 enrichment | 7,115 | 50 | 561 |

Open `index.html` inside an ORA output folder or inside `caudate-published/` or `reheat-published/`. The script checks the archived wheel provenance and the R interface version, verifies the ORA counts and links, compares the PC1468 term table with the archived table, and verifies the frozen Caudate and ReHeaT viewer HTML before writing `reproduction-summary.tsv`. The separate STRING association panel is included in the frozen integrated viewer in Additional file 5.

### Open pooled Caudate ORA with elliptical pathway focus

For a standalone build from the public study table, follow the [Caudate ORA RStudio walkthrough](../caudate_ora_v043/README.md).

After the full run, use the archived gallery publisher with the same Python environment and R library:

```sh
output="$PWD/reproduction-output"
R_LIBS_USER="$output/Rlib" python "$release/scripts/publish_demo.py" \
  "$output/caudate-pooled" "$output/caudate-pooled-viewer"
```

Open `caudate-pooled-viewer/index.html` and select a connected pathway. The FDR-supported ORA view contains 13 GO Biological Process pathways and 10 links.

[GeneReticarta v0.4.3 source and release](https://github.com/lrbarrall/GeneReticarta/releases/tag/v0.4.3) · [Zenodo archive](https://doi.org/10.5281/zenodo.25169438)
