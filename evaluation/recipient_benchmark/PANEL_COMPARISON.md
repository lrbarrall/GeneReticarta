# Shared-gene panel and matched browser comparison

The [v0.4.3 manuscript analysis](../manuscript-v0.4.3/README.md#matched-shared-gene-timing) reports the repeat on the archived release. The development-build experiment is recorded below.

The development viewer adds direct access to an edge's exact gene list. Select a link or look up two pathways in the side panel. The graph stays in its current view. The existing pathway and module tables still provide neighboring and internal link evidence. Optional on-map gene labels are created only for visible interaction states after the recipient enables them.

## Matched study maps

We used the frozen [recipient protocol](PROTOCOL.md) inputs and sample, with three browser contexts per tool and dataset. The comparison exercised corrected caudate GSEA (31 pathways/80 links), exploratory ReHeaT GO GSEA (96/201), and corrected pooled caudate ORA (13/10). The published v0.4.1 HTML files were the baseline arm. The updated arm used the same input results and display settings, built with the development source. The comparator remained the native full web application export from Cytoscape 3.10.5 and EnrichmentMap 3.5.0. The original manifests, reference sets and exports are described in [the original protocol](PROTOCOL.md) and [the execution record](EXECUTION.md).

We verified that rebuilt project pathway and edge records matched the originals in both evidence views for all three datasets. The browser comparator was required to expose the same edges by stable endpoint IDs. We checked all 32 sampled pairs, and every edge in the three selected modules (21, 48 and 5 respectively), against independently prepared reference lists. Exact set equality was required in every repetition.

## Timing and scope

- Started each arm in a fresh 1440 × 1000 headless Chromium context, with external requests blocked. Rotated arm order across repeats on one Apple Silicon machine.
- Timed local navigation until the graph was present and two animation frames had passed. The Cytoscape timing includes choosing one of the three networks from its bundle. We then timed opening its Edge tab separately as one-time setup.
- For pair lookup, the released viewer received Reset and a pathway click, and the script read the matching detail row. The updated viewer received a targeted edge click and the script read the side panel. Cytoscape received a programmatic edge selection and the script waited for the corresponding Edge table row. Each route waited two animation frames before reading.
- Separately checked the updated two-pathway lookup using both pathway names in reverse order. Lookup submission time starts after field entry. It includes clicking the button and observing the result. These scripts know the target pathway and edge IDs in advance. Time for a person to find the controls, locate a link or read the answer is outside these measurements.
- For module lookup, the project viewers received a module click. Cytoscape received batch selection for the same reference edges and returned the corresponding Edge table rows. The updated viewer also verified every optional SVG gene label in the selected module after enabling labels.

## Results

The run used Chromium 151.0.7922.34 on an Apple M4 Mac. All three arms opened offline without external requests.
Each arm recovered 32 of 32 pair answers and 74 of 74 module link lists per repetition. The updated pair lookup also recovered all 32 lists from the two pathway names. All updated maps started with zero SVG gene labels. Enabling labels in the selected modules produced exactly the 21, 48 and 5 expected full gene lists. Turning labels off removed those SVG elements.

Times are in milliseconds. Render and module times are medians of three observations per dataset and arm. Pair times are medians over all sampled pair observations across the three repetitions.

| Dataset | Arm | Render | Pair to answer | Module to evidence |
| --- | --- | ---: | ---: | ---: |
| Caudate corrected GSEA | Released viewer | 543 | 598 | 469 |
| Caudate corrected GSEA | Shared-gene panel | 444 | 379 | 411 |
| Caudate corrected GSEA | Cytoscape web export | 230 | 300 | 299 |
| ReHeaT exploratory GSEA | Released viewer | 634 | 681 | 534 |
| ReHeaT exploratory GSEA | Shared-gene panel | 529 | 402 | 454 |
| ReHeaT exploratory GSEA | Cytoscape web export | 260 | 300 | 316 |
| Caudate pooled ORA | Released viewer | 511 | 500 | 380 |
| Caudate pooled ORA | Shared-gene panel | 506 | 353 | 379 |
| Caudate pooled ORA | Cytoscape web export | 236 | 299 | 300 |

Median Cytoscape Edge-tab setup added 94, 88, 98 ms by dataset in the order shown. Median panel search submission took 753, 801, 722 ms after both pathway names were entered.

The updated viewer delivered three uncompressed HTML files totaling 9,017,355 bytes, with optional companion manifests. The intact Cytoscape bundle contained 23 viewing files totaling 2,450,902 bytes. Neither workflow needed an additional install for recipients with a browser. The Cytoscape ZIP required extraction.

Cytoscape had the lowest median render, pair retrieval and module retrieval times on all three datasets. The panel reduced median pair retrieval time by 29–41% relative to the released project viewer. A separate pointer check confirmed that clicking a visible link displayed its gene list in the viewport on each updated map. The updated path uses one targeted link selection and reads the result beside the map. The original timed route used Reset and pathway selection. These routes start with the target known, and the benchmark does not treat a programmatic selection as a manual click or estimate how long a person takes to locate a pathway.

[Per-repetition and per-pair measurements](panel_comparison_results.json)


See the [click-to-panel timing profile](PANEL_CLICK_PROFILE.md) for the in-browser handler, DOM and automation timings measured after edge selection.

## Build profile

A cProfile diagnostic used the same 500-pathway, 2,250-link synthetic GSEA input before and after the source changes. The exploratory display cap was raised for that diagnostic only. Entries are cumulative profiler time in seconds. Label placement is part of the viewer build. Serialization includes JSON written and embedded by both the generic and signed GSEA builders.

| Profile stage | v0.4.1 | Development source |
| --- | ---: | ---: |
| Full GSEA builder | 28.95 | 12.22 |
| Overlap edge calculation | 0.157 | 0.040 |
| Label placement | 23.42 | 8.80 |
| Module geometry | 0.449 | 0.438 |
| JSON serialization | 1.357 | 1.354 |
| Static SVG writing | 0.042 | 0.044 |

The profile identified label placement as the dominant build cost. The layout loop now uses numeric arrays and skips vertical overlap checks for horizontally separated boxes. The overlap builder uses a gene-to-pathway index, with Jaccard computed from set sizes and the intersection count. Tests against the original implementation matched ordered edge records exactly for 18 sparse and dense cases, spanning both Jaccard and overlap coefficients. A separate 400-pathway spot check took 42 to 5 ms on sparse input and 170 to 99 ms on dense input. The dense check retained 28,811 edges.

A separate single browser trace on the 500-pathway fixture recorded fewer initially created SVG gene labels (2,250 to zero). Diagnostic trace event totals for HTML parsing, layout and paint were approximately 1.44 to 0.48 s, 10.81 to 0.54 s, and 0.35 to 0.11 s, respectively. These cumulative trace totals can overlap, span opening and focus, and carry tracing overhead. Use the matched study-map measurements for the comparison with Cytoscape.

## Reproduce the comparison

Recreate the baseline artifacts, native full web application bundle and frozen `tasks.json` using the original protocol. Rebuild the three project HTML files with the development source and identical input tables. Put each updated `index.html` in the matching dataset directory. The script expects `caudate`, `reheat` and `ora` in both project roots and the Cytoscape export in `cy-web/web_session` in the baseline root.

```sh
npm install --no-package-lock --no-save playwright@1.62.1
npx playwright install chromium
node evaluation/recipient_benchmark/compare_panel.cjs /path/to/baseline /path/to/updated comparison.json
```

The archived release, released wheel and prior benchmark records retain their original behavior and measurements. The development results apply to the three tested exports and the documented script routes.
