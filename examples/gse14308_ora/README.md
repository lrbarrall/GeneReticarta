# Mouse Th1 versus naïve T-cell enrichment map

This example builds a single over-representation analysis (ORA) map from mouse Reactome, KEGG, and GO Biological Process, Cellular Component, and Molecular Function. Follow the [build setup](../../docs/MAKE_YOUR_OWN_MAP.md#1-obtain-the-build-software), activate the Python environment, and run the commands below from the repository root.

## Download the public inputs

The ranked file and Reactome annotations come from the [fgsea snapshot](https://github.com/alserglab/fgsea/tree/6c18605014b18e3504ea3a56f29d7765befefb52/inst/extdata). The ranks are moderated t statistics for the Th1-minus-naïve contrast in [GSE14308](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE14308). KEGG supplies mouse pathway names and Entrez memberships. Bioconductor supplies mouse GO memberships with ancestor terms, and the GO ontology supplies term labels.

```sh
mkdir -p gse14308-downloads
fgsea=https://raw.githubusercontent.com/alserglab/fgsea/6c18605014b18e3504ea3a56f29d7765befefb52/inst/extdata
curl -fsSL "$fgsea/naive.vs.th1.rnk" -o gse14308-downloads/naive.vs.th1.rnk
curl -fsSL "$fgsea/mouse.reactome.gmt" -o gse14308-downloads/mouse.reactome.gmt
curl -fsSL https://rest.kegg.jp/list/pathway/mmu -o gse14308-downloads/kegg-names.tsv
curl -fsSL https://rest.kegg.jp/link/pathway/mmu -o gse14308-downloads/kegg-links.tsv
curl -fsSL https://bioconductor.org/packages/3.24/data/annotation/src/contrib/org.Mm.eg.db_3.24.6.tar.gz -o gse14308-downloads/org.Mm.eg.db.tar.gz
curl -fsSL https://current.geneontology.org/ontology/go-basic.obo -o gse14308-downloads/go-basic.obo
```

The live KEGG endpoints and GO ontology URL can change. Compare the downloaded files with the reference run below and retain your downloads with your analysis. Changes in annotation membership can change the number of tests, adjusted P values, and network. Changes in ontology labels can change displayed text.

| File | SHA-256 from the reference run |
| --- | --- |
| naive.vs.th1.rnk | `ee2a83ec828c3e62b4b1411494588fb3d256aef67edb955ce63b1581362bd984` |
| mouse.reactome.gmt | `fbbed445f047a29482ab64a3de5296a978dacfc24a817bfeb3a27ec1015a39f0` |
| kegg-names.tsv | `41e385f1658be658f4f9205f816e03a105380dc7303356dfe39b754b9c2bec54` |
| kegg-links.tsv | `1cb1a2ade0d4132a861213463c93bca102ae66534cb562db64c8ac42c9d132c5` |
| org.Mm.eg.db.tar.gz | `99f27d980954a0930881432826c703e00e4253deb19e5ad6852c0bf8c2dca195` |
| go-basic.obo (2026-07-26) | `b08d45b268b8c24ccb2513dbbbc7d4df9f6521c099b413f79eb31e06e0fa3bcc` |

## Build and open the example viewer

The preparation script uses the 300 highest positive t statistics as the query and all 12,000 ranked Entrez IDs as the background. It writes a single pathway TSV, intersecting KEGG and GO memberships with the background. The build uses pooled Benjamini–Hochberg correction across all size-eligible terms from the five collections.

```sh
python examples/gse14308_ora/prepare.py gse14308-downloads gse14308-inputs
gene-reticarta build \
  --query gse14308-inputs/query.txt \
  --background gse14308-inputs/background.txt \
  --sets gse14308-inputs/sets.tsv \
  --config examples/make_your_own_map/config.json \
  --r-library .Rlib \
  --study 'GSE14308 | Mouse Th1 vs naïve CD4 T cells | Reactome, KEGG and GO ORA' \
  --reference 'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE14308' \
  --out gse14308-analysis
PYTHONPATH="$PWD/software/engine" R_LIBS_USER="$PWD/.Rlib" \
  python scripts/publish_demo.py gse14308-analysis gse14308-viewer --max-pathways 100
```

Use new directories for each run. Substitute your R library path in both commands if it differs from `.Rlib`. The last command uses the checkout’s viewer code and limits the display to a shared pool of 100 pathways across all collections. It ranks by pooled BH adjusted P, then nominal P, then pathway ID. Each view applies its evidence criteria within that pool. The publisher reruns clustering on each displayed graph. Open **`gse14308-viewer/index.html`**, select a pathway with direct links, and enable pathway spreading. The selected pathway sits at the center, direct neighbors are arranged on a responsive ellipse, and their labels sit outside the ring. Use **Fit** to fit the selection to the panel. Keep `gse14308-analysis/tables/all_terms.tsv` for the full results.

The reference run tested 7,776 terms and found 494 at pooled BH FDR < 0.05. The corrected view shows the 100 highest-ranked pathways from those 494. The full results table retains every test.
