<img width="6000" height="2005" alt="GeneReticarta_Logo" src="https://github.com/user-attachments/assets/3d5aa25a-e8d6-4be2-aaf6-f2ca0eb99315" />

## GeneReticarta - interactive gene set enrichment maps

GeneReticarta builds interactive gene set enrichment maps. Build and share a pathway-overlap network as a single interactive HTML file. The ORA workflow starts from a selected gene list and an eligible background. The signed GSEA workflow starts from an existing results table and preserves the source probabilities, signed scores and leading-edge genes. The generated map opens in a browser offline and supports pathway and module focus, exact shared-gene labels, and current-view PDF export.

## Start here

| I want to… | Start with |
| --- | --- |
| Open an interactive map | [Example gallery](https://lrbarrall.github.io/GeneReticarta/) · [Viewer controls](docs/VIEWER_GUIDE.md) |
| Build a map from my data | [First ORA map in R or the terminal](docs/MAKE_YOUR_OWN_MAP.md#3-build-and-inspect-the-example) · [Import a signed GSEA results table](docs/MAKE_YOUR_OWN_MAP.md#worked-example-published-heart-failure-gsea) |
| Reproduce an example | [Caudate ORA in RStudio with Reactome, KEGG and GO](examples/caudate_ora_v043/README.md#build-the-combined-reactome-kegg-and-go-viewer) · [Archived Caudate GSEA and full manuscript workflow](examples/r_reproduction_v043/README.md) |

### Examples

| Example | Open or rebuild |
| --- | --- |
| Human BrainSeq caudate ORA | [Open map](https://lrbarrall.github.io/GeneReticarta/caudate-ora/#context) · [RStudio walkthrough](examples/caudate_ora_v043/README.md#build-the-combined-reactome-kegg-and-go-viewer) |
| Human BrainSeq caudate signed GSEA | [Open map](https://lrbarrall.github.io/GeneReticarta/caudate/) · [Rebuild the archived viewer](examples/r_reproduction_v043/README.md#rebuild-just-the-elliptical-caudate-map) |
| Human ReHeaT heart failure signed GSEA | [Open exploratory map](https://lrbarrall.github.io/GeneReticarta/reheat/#context) · [Rebuild](docs/MAKE_YOUR_OWN_MAP.md#worked-example-published-heart-failure-gsea) |
| Mouse cardiac proteomics ORA | [Open map with STRING associations](https://lrbarrall.github.io/GeneReticarta/proteomics/#context) · [Rebuild](examples/proteomics_ora/README.md) |
| Mouse Th1 ORA | [Open map](https://lrbarrall.github.io/GeneReticarta/mouse-th1-ora/) · [Rebuild the capped Reactome, KEGG and GO viewer](examples/gse14308_ora/README.md) |

View the examples without installing software. For offline copies of the archived Caudate GSEA, ReHeaT, and cardiac proteomics examples, extract the [v0.4.3 reproducibility ZIP](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-reproducibility.zip) and open an example under `genereticarta-0.4.3/docs/`.

## Build your first map

Follow the [v0.4.3 setup](docs/MAKE_YOUR_OWN_MAP.md#1-obtain-the-build-software), then run the [explicit GeneReticarta R command](docs/MAKE_YOUR_OWN_MAP.md#r-or-rstudio) on the bundled inputs. The first run writes `example-output/index.html` and tests 12 pathways, with 9 FDR-supported pathways and 9 links. [Terminal version](docs/MAKE_YOUR_OWN_MAP.md#terminal) · [Windows and WSL](docs/WINDOWS.md)

For development, [install the engine from a source checkout](software/engine/README.md). The [validation guide](evaluation/README.md) covers benchmark methods, browser checks and historical releases.

## Software and attribution


Lorna Barrall and Consuelo Walss-Bass maintain this standalone software repository. GeneReticarta **0.4.3** introduces the new package and command names. The engine includes the shared-gene panel, on-demand labels and exact indexed overlap calculation. The signed viewer code, examples and validation checks are versioned by this repository. The original schizophrenia atlas remains available as a separate research-results gallery. [Source atlas](https://lrbarrall.github.io/Schizophrenia-Interactive-Enrichment-Map/gallery.html) · [MIT license](LICENSE) · [Citation metadata](CITATION.cff) · [Unified v0.4.1 Zenodo archive](https://doi.org/10.5281/zenodo.25065676) · [Data and dependency notices](NOTICE.md)

The v0.4.3 GitHub release contains the Python wheel and a reproducibility archive with source, the R package, offline maps, and verification records. The v0.4.1 Zenodo archive preserves the earlier engine, signed GSEA viewer, offline examples and reference verification materials. The signed builder is in [scripts/gsea](scripts/gsea) and the R lock is in [scripts](scripts/r-dependencies.lock.tsv). The earlier [v0.4.0 code-only deposit](https://doi.org/10.5281/zenodo.25054114) stays available for citations to that version.


## Current browser verification


The [Current browser viewers workflow](https://github.com/lrbarrall/GeneReticarta/actions/workflows/verify-current-viewers.yml) opens the current GitHub Pages artifacts from local files. It checks the BrainSeq caudate, ReHeaT and integrated PC1468 maps, including their manifests, evidence tabs, pathway and module focus, shared genes and the PC1468 STRING downloads. The matrix uses Chrome, Edge and Playwright Firefox on Windows Server 2025, Chromium and WebKit on macOS, and Chromium and Playwright Firefox on Ubuntu. Chromium-based jobs also exercise PDF export. The historical Windows workflow continues to verify the archived v0.4.1 files.

The previously distributed examples passed seven browser and operating-system combinations. The rebuilt v0.4.3 maps passed the offline suite in local macOS Chromium. The v0.4.3 release suite rebuilt the examples and uploaded verification artifacts on Ubuntu 24.04 x86-64 and macOS 26 arm64. [Maintained viewer verification](https://github.com/lrbarrall/GeneReticarta/actions/runs/49926195034) · [Release verification](https://github.com/lrbarrall/GeneReticarta/actions/runs/49176037370)
