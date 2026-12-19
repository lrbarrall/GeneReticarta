<img width="6000" height="2005" alt="GeneReticarta_Logo" src="https://github.com/user-attachments/assets/3d5aa25a-e8d6-4be2-aaf6-f2ca0eb99315" />

## GeneReticarta - interactive gene set enrichment maps

GeneReticarta builds interactive gene set enrichment maps. Build and share a pathway-overlap network as a single interactive HTML file. The ORA workflow starts from a selected gene list and an eligible background. The signed GSEA workflow starts from an existing results table and preserves the source probabilities, signed scores and leading-edge genes. The generated map opens in a browser offline and supports pathway and module focus, exact shared-gene labels, and current-view PDF export.

## Start here

- **Explore online.** Open the [example gallery](https://lrbarrall.github.io/GeneReticarta/) and follow the [viewer guide](docs/VIEWER_GUIDE.md). Viewing a map needs only a browser.
- **Explore offline.** Extract the [v0.4.3 offline examples ZIP](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-reproducibility.zip) and open `index.html` in one of the example folders under `genereticarta-0.4.3/docs/`.
- **Build a map.** Use [ORA for selected genes and a background](docs/MAKE_YOUR_OWN_MAP.md#1-obtain-the-build-software), or [signed GSEA for a precomputed results table](docs/MAKE_YOUR_OWN_MAP.md#worked-example-published-heart-failure-gsea).

- **Reproduce from R.** Rebuild the elliptical Caudate GSEA viewer in RStudio or run the full manuscript workflow using the [GeneReticarta v0.4.3 instructions](examples/r_reproduction_v043/README.md).

| Example | What it demonstrates |
| --- | --- |
| [BrainSeq caudate corrected GSEA](https://lrbarrall.github.io/GeneReticarta/caudate/) | GO and Reactome subset of the original 6,015-test family. The corrected network has 31 pathways and 80 links, with 14 separate rows. The exploratory network has 78 pathways and 200 links. |
| [ReHeaT exploratory GSEA](https://lrbarrall.github.io/GeneReticarta/reheat/) | GO subset of the original 5,998-test family. The exploratory network shows 96 pathways and 201 links. |
| [Mouse cardiac proteomics ORA](https://lrbarrall.github.io/GeneReticarta/proteomics/#context) | One map combines Reactome, WikiPathways, GO BP and CC, and STRING clusters, with a separate association tab in the viewer. [FDR-supported view](https://lrbarrall.github.io/GeneReticarta/proteomics/) · [Rebuild instructions](examples/proteomics_ora/README.md) |
| [Mouse Th1 top-100 ORA walkthrough](examples/gse14308_ora/README.md) | Rebuild a combined Reactome, KEGG, and GO map with elliptical pathway focus. |
| [Recipient benchmark](evaluation/recipient_benchmark/README.md) | Matched comparison with Cytoscape, frozen protocol and scale checks. |
| [Validation checks and threshold analysis](evaluation/README.md) · [Related tools](evaluation/related_tools.md) | Clean-install versions, unequal-P ORA cross-check and Jaccard sensitivity on frozen inputs. |


## Quick start for ORA


Clone or download this repository and open a terminal in its root directory. Use Python 3.12 and R 4.6.1 to match the release verification. From the repository root, run the following with a new output directory. The installer restores the exact R package versions in the release lock file. macOS arm64 and Ubuntu x86-64 are supported build platforms. For Windows, see [WSL build instructions and offline viewing](docs/WINDOWS.md).

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install ./software/engine
gene-reticarta --version
Rscript --vanilla scripts/install_r_dependencies.R .Rlib
gene-reticarta build --query examples/make_your_own_map/query.txt \
  --background examples/make_your_own_map/background.txt \
  --sets examples/make_your_own_map/sets.tsv --config examples/make_your_own_map/config.json \
  --r-library .Rlib --out example-output
```

SciPy is used only for the independent regression cross-check. The ORA builder uses R and its analysis packages. The signed GSEA builder uses Python once the input TSV is ready. The ReHeaT RDS converter needs base R. Each build writes an `index.html` you can open directly or upload to a static host. For the elliptical pathway focus used in the published ORA example, follow the [example viewer step](docs/MAKE_YOUR_OWN_MAP.md#4-build-the-public-example-viewer-for-ora). [Input formats and commands](docs/MAKE_YOUR_OWN_MAP.md) · [Viewer guide](docs/VIEWER_GUIDE.md)


## Python and R


The Python distribution and import are named `gene_reticarta`.

```python
import json
from pathlib import Path

from gene_reticarta import gene_reticarta

config = json.loads(Path("examples/make_your_own_map/config.json").read_text())
config.pop("apply_source_caps")  # The API uses source_caps=None to disable source budgets.

result = gene_reticarta(
    query="examples/make_your_own_map/query.txt",
    background="examples/make_your_own_map/background.txt",
    gene_sets="examples/make_your_own_map/sets.tsv",
    config=config,
    r_library=".Rlib",
    out="python-map",
)
print(result.html)
```

Install the R package with `R CMD INSTALL software/GeneReticarta` after installing
the Python package and restoring the R dependencies with the command above.

```r
GeneReticarta::gene_reticarta(
  query = "examples/make_your_own_map/query.txt",
  background = "examples/make_your_own_map/background.txt",
  gene_sets = "examples/make_your_own_map/sets.tsv",
  config = "examples/make_your_own_map/config.json",
  r_library = ".Rlib",
  out = "r-map"
)
```

Existing Python imports from `build_interactive_enrichment_map` and the
`build-interactive-enrichment-map` command are supported by the new distribution.


## Software and attribution


Lorna Barrall and Consuelo Walss-Bass maintain this standalone software repository. GeneReticarta **0.4.3** introduces the new package and command names. The engine includes the shared-gene panel, on-demand labels and exact indexed overlap calculation. The signed viewer code, examples and validation checks are versioned by this repository. The original schizophrenia atlas remains available as a separate research-results gallery. [Source atlas](https://lrbarrall.github.io/Schizophrenia-Interactive-Enrichment-Map/gallery.html) · [MIT license](LICENSE) · [Citation metadata](CITATION.cff) · [Unified v0.4.1 Zenodo archive](https://doi.org/10.5281/zenodo.25065676) · [Data and dependency notices](NOTICE.md)

The v0.4.3 GitHub release contains the Python wheel and a reproducibility archive with source, the R package, offline maps, and verification records. The v0.4.1 Zenodo archive preserves the earlier engine, signed GSEA viewer, offline examples and reference verification materials. The signed builder is in [scripts/gsea](scripts/gsea) and the R lock is in [scripts](scripts/r-dependencies.lock.tsv). The earlier [v0.4.0 code-only deposit](https://doi.org/10.5281/zenodo.25054114) stays available for citations to that version.


## Current browser verification


The [Current browser viewers workflow](https://github.com/lrbarrall/GeneReticarta/actions/workflows/verify-current-viewers.yml) opens the current GitHub Pages artifacts from local files. It checks the BrainSeq caudate, ReHeaT and integrated PC1468 maps, including their manifests, evidence tabs, pathway and module focus, shared genes and the PC1468 STRING downloads. The matrix uses Chrome, Edge and Playwright Firefox on Windows Server 2025, Chromium and WebKit on macOS, and Chromium and Playwright Firefox on Ubuntu. Chromium-based jobs also exercise PDF export. The historical Windows workflow continues to verify the archived v0.4.1 files.

The previously distributed examples passed seven browser and operating-system combinations. The rebuilt v0.4.3 maps passed the offline suite in local macOS Chromium. The v0.4.3 release suite rebuilt the examples and uploaded verification artifacts on Ubuntu 24.04 x86-64 and macOS 26 arm64. [Maintained viewer verification](https://github.com/lrbarrall/GeneReticarta/actions/runs/49926195034) · [Release verification](https://github.com/lrbarrall/GeneReticarta/actions/runs/49176037370)
