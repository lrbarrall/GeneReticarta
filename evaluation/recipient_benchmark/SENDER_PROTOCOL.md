# Sender-side comparison protocol for v0.4.2

## Question and starting point

Measure the work an analyst must do to deliver an independently checkable offline map after enrichment results already exist. Use the same frozen caudate GSEA, ReHeaT GO GSEA and pooled caudate ORA inputs. Publish hashes, versions and success criteria before timing. The pre-run version should identify the exact project release, Cytoscape and EnrichmentMap versions, and installed dependencies. Include a separate matched graph arm with the same displayed pathways, memberships and Jaccard cutoffs. This controls graph size and reserves input translation for the end-to-end arm.

## Workflows

1. **Project.** Starting from the common inputs, perform any required format conversion, run the documented command and deliver the HTML and companion manifest. Test the installed CLI with an empty output directory.
2. **Cytoscape.** Starting from the same inputs, produce Generic enrichment files and gene sets if required. Use the documented EnrichmentMap desktop workflow and full web application export. Test a repeatable command-file or CyREST route where supported, keeping application launch and conversion costs visible. Retain the Cytoscape session and measure it as an optional provenance artifact.
3. **From an ORA query.** Compare project end-to-end ORA separately. For the EnrichmentMap route specify the upstream ORA engine and use the same tested family, background, set-size limits and multiple-testing adjustment. Confirm p and q parity before comparing time.

## Timing and checks

Use one Mac and one Ubuntu machine with matched input copies. Randomize workflow order within machine and dataset. Separate one-time setup (software, dependencies and download) from repeated delivery. Measure conversion time, graph construction and layout, export, and elapsed time to a self-contained handoff. Repeat each successful condition five times from clean output directories. Report median, range, peak resident memory, files and uncompressed and ZIP bytes. Record the actual clicks, commands and scripts used. Preserve failures and useful diagnostics.

A handoff succeeds if an unauthenticated browser can open it offline, recover all sampled genes and expose the intended evidence fields from the delivered artifacts. Score the stock and augmented handoffs for both tools. Define the recipe fields in advance (similarity cutoff, original correction family and builder version). For integrity, give the automation known-good files, a one-byte edit and a genuine alternative-threshold rebuild with a valid manifest. Record exact genes and let independently prepared answer sets determine correctness. Trial timings from the developers measure scripts. Any independent participant study requires institutional review before recruitment.

Freeze this protocol under the v0.4.2 tag before collecting sender timings. Any hardware or workflow deviations must be logged with the results.
