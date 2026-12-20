# Viewer guide

Open the [corrected caudate example](https://lrbarrall.github.io/GeneReticarta/caudate/) or the [exploratory ReHeaT example](https://lrbarrall.github.io/GeneReticarta/reheat/#context). The **Pathway selection and counts** section reports exclusions before and after the display cap.

## Choose an evidence view

**FDR-supported results** shows pathways passing the adjusted significance threshold. **Exploratory context** shows terms selected using nominal evidence and the build's display rules. For example, the standard ORA corrected view includes isolated significant terms, while the public Caudate and ReHeaT GSEA networks display connected modules and apply a 100-pathway cap. The integrated PC1468 ORA exploratory view displays 133 pathways. Empty corrected views can occur when no terms pass FDR.

A display cap applies after enrichment testing and correction. In the combined [Caudate ORA RStudio example](../examples/caudate_ora_v043/README.md#build-the-combined-reactome-kegg-and-go-viewer), all 6,007 eligible pathways were tested. The two views show 86 unique pathways from a shared pool capped at 100, including 31 FDR-supported pathways and 82 exploratory pathways. Choose **Exploratory context** to find the two KEGG pathways. A pathway can appear in both views.

In signed GSEA viewers, **Other significant pathways** lists corrected terms outside the displayed modules, including isolated terms and small groups. The table can omit terms excluded by the network cap when they belong to larger modules in the full analysis.

Use the third view's search box to find a pathway or gene. Expand a Genes cell to see the complete list. Download table (TSV) exports all its rows with nominal P, adjusted P/q, hits, genes, native NES when available, and the exclusion reason. No exploratory-only terms appear in this view.

## Explore pathways and modules

In the GSEA overview, each pathway label sits immediately to the right of its marker. Each module heading is above its group. When you resize the panel, change **Label size**, or return from pathway or module focus, markers and pathway labels are laid out together within their modules.

Click on a pathway to explore its connections. Click a module heading to isolate its members and internal connections. Hover highlights a pathway, its direct neighbours and their connecting edges; hit targets and the camera stay fixed. Blank background, Escape or Return to modules restores the overview. Module colours identify membership; module-heading leader lines are omitted.

## Additional analyses in the public demos

Each populated demo view includes 500 seeded Louvain runs on its displayed network. Expand **Additional analyses** to show core labels, variable membership, cross-core bridges, or per-pathway coassignment. Display modules remain the original overlap groups. A stable core summarizes repeated clustering on the same graph. In ReHeaT, use **Exploratory context** because the corrected view has no pathways. The build manifest links checksummed analysis tables and settings.

## Look up the genes shared by two pathways

In the public demos, select a visible link to open **Shared genes** in the top-right corner and show both pathways, the similarity score and the complete list. You can also type into **First pathway** and **Second pathway**, choose both names from the suggestions, and select **Find shared genes**. This works with gene labels switched off and keeps the current map view. If the two displayed pathways have no link, the panel reports that outcome for the current view. It does not test for enrichment or recompute overlap below the display cutoff.

Open the **Shared genes** dropdown for manual lookup. It overlays the map without resizing it, and long lists scroll within the dropdown. Press Escape or click outside to close it. The pathway and module detail tables remain available. Standalone HTML retains the viewer it was built with. The public demos use the v0.4.3 build and demo publication step.

## Text, fit and zoom

The **Label size** slider increases text and repacks the overview to accommodate it. Its readout gives the fitted pathway-label font size in pixels. Auto-fit keeps the complete current view inside the viewing box, which limits the displayed font size on dense maps.

The **+** button enlarges the drawing and text together, switching to manual zoom without recalculating the fit away. Use Fit or select Auto-fit to return to the complete view. The layout adapts elliptical pathway rows to the panel proportions.

## Genes and optional analysis overlays

Use **Gene labels** or **G** to show complete shared-gene lists on the links in the current focus. The viewer creates those labels on demand. Search finds pathways or exact gene identifiers. Optional analysis overlays remain off until selected and provide short explanations. Stability frequencies describe the specified analysis rather than biological probabilities.

## Export and offline use

Download current view as PDF captures the current network view, including module, pathway and gene-focused interactions. The third evidence view exports a TSV table. Download the [v0.4.3 reproducibility ZIP](https://github.com/lrbarrall/GeneReticarta/releases/download/v0.4.3/genereticarta-0.4.3-reproducibility.zip), extract it, and open `index.html` inside the `caudate`, `reheat`, or `proteomics` folder under `genereticarta-0.4.3/docs/`. The gallery links above open the maintained versions. No login or internet connection is required for the self-contained files; external pathway-record links require internet access.

## Interpret the evidence

ORA displays selected-gene overlap; GSEA displays native signed NES and leading-edge overlap. NES is not pathway fold change or activation. Connections do not establish independent genetic effects. Display filtering does not change the underlying enrichment P values, correction family or source gene statistics. Library, cohort and selection differences prevent a power ranking from corrected-pathway counts.

See the [recipient benchmark](../evaluation/recipient_benchmark/README.md) for the matched comparison with Cytoscape. See the [reviewer checks](../evaluation/README.md) for the exercised browser states, remaining dense-label limitations and the distinction between the archived public engine and the atlas viewer.

## Build and cite

Use [Make your own map](MAKE_YOUR_OWN_MAP.md) to install the public engine and supply your own data. See [Notices](../NOTICE.md) for attribution and version reporting.

The HTML logo block shows **Designed by Lorna Barrall**, then **PI: Consuelo Walss-Bass** on the next line. These credits stay outside exported map graphics.
