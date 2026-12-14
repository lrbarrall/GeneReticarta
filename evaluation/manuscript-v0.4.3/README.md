# Manuscript analysis with GeneReticarta v0.4.3

These records support *GeneReticarta: Interactive Gene Set Enrichment Maps*. The examples were rebuilt with the [v0.4.3 release](https://github.com/lrbarrall/GeneReticarta/releases/tag/v0.4.3) at revision `51577b950200833fb0c4666ed4b3bb9a29d2fa84` using Python 3.12, R 4.6.1 and the [pinned R packages](../../scripts/r-dependencies.lock.tsv). The published source and reproducibility archive are at [Zenodo](https://doi.org/10.5281/zenodo.25169438).

## Rebuilt examples

| Example | Result | Live viewer |
| --- | --- | --- |
| BrainSeq caudate GSEA | Corrected view has 31 pathways, 80 links and four groups. Exploratory view has 78 pathways, 200 links and 13 groups. | [Corrected](https://lrbarrall.github.io/GeneReticarta/caudate/) · [Exploratory](https://lrbarrall.github.io/GeneReticarta/caudate/#context) |
| ReHeaT GSEA | GO-only exploratory view has 96 pathways, 201 links and 16 groups. | [Exploratory](https://lrbarrall.github.io/GeneReticarta/reheat/#context) |
| BrainSeq caudate ORA | Pooled, higher-expression and lower-expression queries each used 3,228 tests and yielded 13, 12 and zero corrected pathways. The pooled corrected view has 10 links and two groups. | [Analysis summary](summary.json) |
| PC1468 proteomics ORA | Corrected view has 50 pathways from 7,115 tests and 561 links, including 369 cross-source links. The exploratory viewer has 133 pathways, 837 links and five connected display groups. The separate consensus analysis found 13 stable cores. | [Corrected](https://lrbarrall.github.io/GeneReticarta/proteomics/) · [Exploratory and STRING tab](https://lrbarrall.github.io/GeneReticarta/proteomics/#context) · [Methods](https://lrbarrall.github.io/GeneReticarta/proteomics/comparison.html) |

The GSEA importer used the frozen source statistics and leading-edge genes. GeneReticarta recalculated ORA from the frozen query, background and annotation memberships. The rebuilt maps reproduced the reference pathway statistics, links, exact shared genes and group assignments. The caudate and ReHeaT HTML match the archived v0.4.3 copies byte for byte. The rebuilt proteomics HTML differs from its archived viewer only in the embedded ORA engine version. Its STRING v12.5 association panel uses the same frozen network.

The browser suite passed locally in Chromium on Apple Silicon. The [earlier public browser matrix](https://github.com/lrbarrall/GeneReticarta/actions/runs/49180378836) covers the previously distributed viewer files. [Local browser log](browser-public-suite.log) · [Independent PC1468 ORA check](pc1468-check.json)

## Testing families and display sensitivity

The four [testing-family comparisons](testing-families.tsv) reproduce the manuscript results. Excluding zero-hit tests increased the corrected count from 13 to 16 for caudate ORA and from 50 to 59 for PC1468. Restricting caudate GSEA to the redistributed rows reduced the count among available terms from 45 to 44. ReHeaT had zero corrected pathways in both families. The distributed GSEA inputs omit some annotation collections under their source terms.

The [full-input ReHeaT sweep](reheat-full-display-sensitivity.tsv) and [component-quality results](component-quality.tsv) reproduce the reported threshold comparisons. At Jaccard 0.15, weighted Louvain identified 11 communities within the 256-pathway largest uncapped component. The graph separately contained 11 connected components. [Louvain evidence](reheat-louvain.tsv)

## Matched shared-gene timing

The local v0.4.3 replay returned the exact genes for all 32 sampled links. In a separate timed comparison with the same Cytoscape 3.10.5 and EnrichmentMap 3.5.0 browser export, both tools returned exact gene sets on all 160 measured selections per arm. On an Apple M4 Mac using Chromium, the median time from scripted selection to exact gene text in the DOM was **0.2 ms** for the GeneReticarta panel and **275.6 ms** for the Cytoscape Edge table. The answer surfaces were open before measurement. The scripts timed response after selection. [Run summary](head-to-head-summary.json) · [Per-selection results](head-to-head.json) · [Earlier protocol and measurements](../recipient_benchmark/PANEL_COMPARISON.md)
