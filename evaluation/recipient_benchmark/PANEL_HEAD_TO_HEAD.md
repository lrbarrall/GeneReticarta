# Batched head-to-head shared-gene timing

This experiment measures response after the target edge is known. The panel receives a synthetic SVG click. Cytoscape 3.10.5 with EnrichmentMap 3.5.0 receives an internal edge selection in its full browser export with the Edge tab open. Both expose the same exact gene lists in their rendered DOM. The timing excludes pathway search, mouse targeting, opening the map and preparing the answer surface.

We built an edge index once per browser context and ran the dataset's sampled pairs with a single direct browser call. One warm-up selection was excluded from the timings. The in-browser clock starts at selection and records when the matching text is available, then records the first and second animation-frame callbacks. These callbacks measure scheduling milestones. The test does not observe physical display paint. Batch time covers the warm-up, setup and browser transport in aggregate. It is not reported as a per-pair response time.

We used the same 32 link tasks and three matched networks from the [original protocol](PROTOCOL.md). Each arm ran five times per dataset in fresh 1440 × 1000 contexts, with tool order alternated and external requests blocked. Environment was Chromium 151.0.7922.34 on an Apple M4 Mac. Each arm returned all 160 exact lists in the measured runs.

## Results

Milliseconds, median / 95th percentile. The pooled row combines the observed pairs across datasets.

| Dataset | Answer surface | Observations | Correct text in DOM | First frame callback | Second frame callback |
| --- | --- | ---: | ---: | ---: | ---: |
| Caudate GSEA | Shared-gene panel | 60 | 0.2 / 0.3 | 17.5 / 18.1 | 33.3 / 34.0 |
| Caudate GSEA | Cytoscape Edge table | 60 | 279.7 / 285.3 | 284.1 / 287.6 | 299.9 / 301.0 |
| ReHeaT GSEA | Shared-gene panel | 60 | 0.2 / 0.3 | 19.2 / 20.5 | 33.3 / 33.6 |
| ReHeaT GSEA | Cytoscape Edge table | 60 | 276.2 / 287.8 | 284.8 / 288.6 | 299.8 / 300.9 |
| Caudate ORA | Shared-gene panel | 40 | 0.2 / 0.3 | 16.5 / 16.7 | 33.3 / 33.8 |
| Caudate ORA | Cytoscape Edge table | 40 | 279.2 / 283.9 | 283.8 / 285.4 | 299.7 / 300.6 |
| All three datasets | Shared-gene panel | 160 | 0.2 / 0.3 | 17.6 / 19.5 | 33.3 / 34.0 |
| All three datasets | Cytoscape Edge table | 160 | 279.2 / 287.4 | 284.2 / 288.3 | 299.8 / 301.0 |

Use the exact-text milestone to compare response after selection. The earlier [recipient workflow benchmark](PANEL_COMPARISON.md) includes separate automation operations and is a different measurement. The [timing profile](PANEL_CLICK_PROFILE.md) describes the test that motivated batching. No viewer, archive or manuscript files changed for this timing run.

## Reproduce

Prepare the original and development artifact roots as described in the [matched comparison](PANEL_COMPARISON.md). Use Playwright 1.62.1 with its pinned Chromium build.

```sh
node evaluation/recipient_benchmark/profile_panel.cjs /path/to/baseline /path/to/updated head-to-head.json batch
```

[Raw per-pair and batch timings](panel_head_to_head_results.json)
