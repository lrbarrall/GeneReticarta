# Click-to-panel timing profile

The earlier [matched browser benchmark](PANEL_COMPARISON.md) measured complete automation routes. This diagnostic decomposes timing after the edge is known and the answer surface is in view. It used the same 32 sampled links from corrected caudate GSEA, exploratory ReHeaT GSEA and pooled caudate ORA. Each route ran three times on one Apple M4 Mac with headless Chromium 151.0.7922.34, a 1440 × 1000 viewport and external HTTP requests blocked. Each run confirmed the exact returned genes.

The panel received a synthetic click on the target SVG edge. Cytoscape's full web export received an internal edge selection with its Edge tab open. We prepared the targets before starting the in-browser clock, then measured synchronous handler time, presence of the matching DOM text, and the first two animation-frame callbacks after that text became available. The callbacks are scheduling milestones. Physical paints and human reaction times were outside the measurement. The Node clock wrapped the browser call and includes target resolution and protocol overhead.

## Results

Times are median / 95th percentile in milliseconds, pooled over 96 observations per row.

| Browser call | Answer surface | Action returns | Correct text in DOM | First frame callback | Second frame callback | Automation round trip |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Locator evaluation | Shared-gene panel | 0.2 / 0.5 | 0.2 / 0.6 | 1.6 / 3.7 | 7.9 / 16.2 | 133.6 / 148.1 |
| Locator evaluation | Cytoscape Edge table | 0.5 / 0.9 | 268.9 / 279.9 | 277.8 / 280.6 | 292.9 / 295.7 | 299.6 / 301.4 |
| Direct evaluation | Shared-gene panel | 0.2 / 0.5 | 0.2 / 0.6 | 16.4 / 18.6 | 31.8 / 32.2 | 33.3 / 33.7 |
| Direct evaluation | Cytoscape Edge table | 0.5 / 0.9 | 273.6 / 285.0 | 281.7 / 285.9 | 297.1 / 298.6 | 299.7 / 301.1 |

The project panel's handler updated the exact gene list synchronously. Cytoscape's selection returned quickly, and the matching Edge table row appeared later. Resolving a locator inside the offline map iframe increased the project automation time. Direct frame evaluation reduced that overhead while leaving the panel's DOM-update time effectively unchanged. These measurements isolate the response after selection. The earlier route timings also include separate automation operations and remain the results for that protocol.

The next useful measurement is a visible pointer-to-answer task using the same clock in both viewers. The current profile gives little reason to optimize the panel's synchronous gene-list rendering. It does not measure which tool lets a new recipient find an obscured link or complete the task more quickly.


See the [batched head-to-head benchmark](PANEL_HEAD_TO_HEAD.md) for the follow-up timing with one direct browser call per dataset and matched response milestones.

## Reproduce

Prepare both artifact roots as described in the [matched comparison](PANEL_COMPARISON.md), then run:

```sh
node evaluation/recipient_benchmark/profile_panel.cjs /path/to/baseline /path/to/updated locator.json locator
node evaluation/recipient_benchmark/profile_panel.cjs /path/to/baseline /path/to/updated direct.json direct
```

[Timing samples](panel_click_samples.tsv)
