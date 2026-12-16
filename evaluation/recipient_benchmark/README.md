# Recipient benchmark

GeneReticarta and the Cytoscape EnrichmentMap browser export returned the exact shared genes on all 32 sampled links across three published enrichment views. The tasks were scripted.

- [Frozen recipient protocol](https://github.com/lrbarrall/GeneReticarta/blob/recipient-benchmark-protocol-v1/evaluation/recipient_benchmark/PROTOCOL.md) and [execution record](EXECUTION.md). The protocol records the sampling, scoring and commands for the matched comparison.
- [Scale protocol](scale/PROTOCOL.md) and [GitHub Actions workflow](../../.github/workflows/recipient-scale.yml). The scale directory also contains the build and browser scripts used by CI.
- [Sender-side protocol](SENDER_PROTOCOL.md). This separate pilot measures the work required to prepare and deliver a map.

The timing methods, raw measurements and scripts for the shared-gene panel are in the manuscript supplement, **Additional file 3**, under `comparison/shared-gene-panel/`.
