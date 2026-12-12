# Export the mouse annotation used for the matched GO and WikiPathways comparisons.
suppressPackageStartupMessages({
  library(AnnotationDbi)
  library(org.Mm.eg.db)
  library(GO.db)
  library(clusterProfiler)
})
args <- commandArgs(TRUE)
fixture <- args[1]
out <- args[2]
background <- readLines(file.path(fixture, "background.txt"))
query <- readLines(file.path(fixture, "query.txt"))
db <- org.Mm.eg.db
mapped <- unique(na.omit(AnnotationDbi::select(db, intersect(background, AnnotationDbi::keys(db, "UNIPROT")),
                                "ENTREZID", keytype = "UNIPROT")))
mapping_counts <- table(mapped$UNIPROT)
mapped <- mapped[mapped$UNIPROT %in% names(mapping_counts[mapping_counts == 1]), ]
gene_background <- sort(unique(mapped$ENTREZID))
gene_query <- sort(unique(mapped$ENTREZID[mapped$UNIPROT %in% query]))
writeLines(gene_background, file.path(out, "gene-background.txt"))
writeLines(gene_query, file.path(out, "gene-query.txt"))
write.table(mapped, file.path(out, "uniprot-entrez.tsv"), sep = "\t", row.names = FALSE, quote = FALSE)

annotation <- unique(na.omit(AnnotationDbi::select(db, gene_background, c("GOALL", "ONTOLOGYALL"), keytype = "ENTREZID")))
annotation <- annotation[annotation$ONTOLOGYALL %in% c("BP", "CC"), ]
terms <- Term(GOTERM)
annotation$TERM <- unname(terms[annotation$GOALL])
annotation <- annotation[!is.na(annotation$TERM), c("GOALL", "ONTOLOGYALL", "TERM", "ENTREZID")]
write.table(annotation, file.path(out, "go-members.tsv"), sep = "\t", row.names = FALSE, quote = FALSE)

options(enrichment_force_universe = TRUE)
for (ontology in c("BP", "CC")) {
  result <- enrichGO(gene_query, OrgDb = db, keyType = "ENTREZID", ont = ontology,
                     universe = gene_background, pAdjustMethod = "BH",
                     pvalueCutoff = 1, qvalueCutoff = 1, minGSSize = 10, maxGSSize = 500)
  # Preserve the raw result slot so q-value display filters cannot drop tested rows.
  write.table(result@result, file.path(out, paste0("clusterprofiler-", tolower(ontology), ".tsv")),
              sep = "\t", row.names = FALSE, quote = FALSE)
}
versions <- vapply(c("org.Mm.eg.db", "GO.db", "clusterProfiler", "AnnotationDbi"),
                   function(p) as.character(packageVersion(p)), character(1))
jsonlite::write_json(list(packages = as.list(versions), orgdb = AnnotationDbi::metadata(db),
                          go_db = AnnotationDbi::metadata(GO.db), unique_accessions = nrow(mapped),
                          excluded_ambiguous_accessions = sum(mapping_counts > 1),
                          mapped_query_accessions = sum(mapped$UNIPROT %in% query),
                          background_genes = length(gene_background), query_genes = length(gene_query)),
                     file.path(out, "go-provenance.json"), auto_unbox = TRUE, pretty = TRUE)
