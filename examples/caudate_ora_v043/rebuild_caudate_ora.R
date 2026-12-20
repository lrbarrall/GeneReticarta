# BrainSeq Caudate ORA with GeneReticarta v0.4.3
# Start with published differential-expression results. Substitute your own
# gene-level results and annotation files to use the same workflow on new data.

run_caudate_ora <- function(bundle, output, r_library,
                            executable = Sys.which("gene-reticarta"),
                            python = Sys.which("python"),
                            source_file = NULL, enrichr_gmt = NULL) {
  bundle <- normalizePath(bundle, mustWork = TRUE)
  r_library <- normalizePath(r_library, mustWork = TRUE)
  stopifnot(nzchar(executable), nzchar(python))
  if (!identical(system2(executable, "--version", stdout = TRUE), "0.4.3")) {
    stop("Activate the environment with the archived GeneReticarta v0.4.3 wheel.")
  }
  loadNamespace("GeneReticarta", lib.loc = r_library)
  stopifnot(as.character(packageVersion("GeneReticarta", lib.loc = r_library)) == "0.4.3")
  if (file.exists(output) || !dir.create(output, recursive = TRUE)) {
    stop("Choose a new output folder.")
  }
  output <- normalizePath(output)
  inputs <- file.path(output, "prepared-inputs")
  dir.create(inputs)

  # 1. Obtain Benjamin et al. (2022), Supplementary Data 8.
  # A local copy of that same .tsv.gz can be supplied to skip the download.
  if (is.null(source_file)) {
    source_file <- file.path(inputs, "caudate_DE_all_features.tsv.gz")
    download.file(
      "https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-022-01182-7/MediaObjects/41593_2022_1182_MOESM10_ESM.gz",
      source_file, mode = "wb"
    )
  }
  de <- read.delim(gzfile(source_file), quote = "", check.names = FALSE)

  # 2. Keep gene-level features and map Ensembl IDs to frozen coding symbols.
  # Keep finite statistics. The gene symbols must match the pathway namespace.
  genes <- de[de$Type == "Gene", ]
  coding <- read.delim(file.path(bundle, "data", "frozen_coding_identifiers.tsv"))
  genes$gene <- coding$symbol[match(sub("\\..*$", "", genes$ensemblID), coding$ensembl_id)]
  keep <- !is.na(genes$gene) & nzchar(genes$gene) & is.finite(genes$logFC) &
    is.finite(genes$P.Value) & is.finite(genes$adj.P.Val)
  genes <- genes[keep, ]
  stopifnot(!anyDuplicated(genes$gene))

  # 3. Define the background and query before testing pathway enrichment.
  # Use all eligible genes as background. Select genes passing the study's
  # reported gene-level FDR < 0.05 in either direction for the pooled query.
  background <- sort(genes$gene, method = "radix")
  query <- sort(genes$gene[genes$adj.P.Val < 0.05], method = "radix")
  stopifnot(length(background) == 15383L, length(query) == 2348L)
  query_file <- file.path(inputs, "query.txt")
  background_file <- file.path(inputs, "background.txt")
  writeLines(query, query_file)
  writeLines(background, background_file)

  # 4. Prepare the frozen human GO Biological Process membership table.
  # The bundled helper restores the archived Enrichr memberships and checks
  # their SHA-256. A local copy of the downloaded GMT is optional.
  sets_file <- file.path(inputs, "sets.tsv")
  status <- system2(python, shQuote(c(
    file.path(bundle, "data", "reconstruct_sets.py"),
    if (!is.null(enrichr_gmt)) c("--gmt", enrichr_gmt),
    "--output", sets_file
  )))
  stopifnot(status == 0L)

  # 5. Run GeneReticarta using the three prepared inputs.
  # GeneReticarta tests enrichment, corrects across all size-eligible pathways,
  # and builds a pathway-overlap map from the shared query genes.
  result <- GeneReticarta::gene_reticarta(
    query = query_file,
    background = background_file,
    gene_sets = sets_file,
    config = file.path(bundle, "data", "config.json"),
    r_library = r_library,
    executable = executable,
    study = "BrainSeq caudate | pooled GO Biological Process ORA",
    out = file.path(output, "map")
  )

  # 6. Verify the study example.
  terms <- read.delim(file.path(result$directory, "tables", "all_terms.tsv"))
  stopifnot(nrow(terms) == 3228L, sum(terms$q_global < 0.05) == 13L)
  message("Verified 3,228 tests and 13 pathways with pooled BH FDR < 0.05.")
  message("Open: ", result$html)
  invisible(result)
}

# Apply the gallery layout from the same archived release, then open the map.
publish_caudate_ora <- function(result, release_dir, r_library,
                                python = Sys.which("python")) {
  publisher <- file.path(normalizePath(release_dir), "scripts", "publish_demo.py")
  gallery <- file.path(dirname(result$directory), "elliptical-viewer")
  stopifnot(file.exists(publisher), nzchar(python))
  status <- system2(python, shQuote(c(publisher, result$directory, gallery)),
                    env = paste0("R_LIBS_USER=", shQuote(normalizePath(r_library))))
  stopifnot(status == 0L)
  html <- file.path(gallery, "index.html")
  stopifnot(file.exists(html))
  invisible(html)
}
