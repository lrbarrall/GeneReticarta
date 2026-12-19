#!/usr/bin/env Rscript
args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3L || length(args) > 4L) {
  stop("Usage: Rscript reproduce.R RELEASE_DIR SUPPLEMENT_DIR NEW_OUTPUT_DIR [ENRICHR_GMT]")
}
if (getRversion() != "4.6.1") stop("Use R 4.6.1 for this reproduction.")

release <- normalizePath(args[1], mustWork = TRUE)
supplement <- normalizePath(args[2], mustWork = TRUE)
enrichr_gmt <- if (length(args) == 4L) normalizePath(args[4], mustWork = TRUE)
output <- args[3]
if (file.exists(output) || !dir.create(output, recursive = TRUE)) {
  stop("Provide a new output directory.")
}
output <- normalizePath(output)
rlib <- file.path(output, "Rlib")
rscript <- file.path(R.home("bin"), "Rscript")
r <- file.path(R.home("bin"), "R")
python <- Sys.which("python")
cli <- Sys.which("gene-reticarta")
if (!nzchar(python) || !nzchar(cli)) {
  stop("Activate the Python 3.12 environment with the archived v0.4.3 wheel installed.")
}
run <- function(command, arguments, stdout = "") {
  status <- system2(command, shQuote(arguments), stdout = stdout)
  if (status != 0L) stop(basename(command), " failed with exit status ", status)
}
check_wheel <- paste(
  "from importlib.metadata import distribution; import json;",
  "dist = distribution('gene-reticarta');",
  "archive = json.loads(dist.read_text('direct_url.json') or '{}').get('archive_info', {});",
  "print(dist.version, archive.get('hashes', {}).get('sha256', ''))"
)
installed_wheel <- system2(python, shQuote(c("-c", check_wheel)), stdout = TRUE)
if (!identical(installed_wheel, "0.4.3 cb59690268040b2541cb4365bea8d99bff04abbb70b5dafb6a2300c378d01afb") ||
    !identical(system2(cli, "--version", stdout = TRUE), "0.4.3") ||
    dirname(cli) != dirname(python)) {
  stop("Activate a Python environment installed from the archived GeneReticarta v0.4.3 wheel.")
}
setwd(release)

run(rscript, c("--vanilla", "scripts/install_r_dependencies.R", rlib))
Sys.setenv(R_LIBS_USER = rlib)
.libPaths(c(rlib, .libPaths()))
run(r, c("CMD", "INSTALL", "-l", rlib, "software/GeneReticarta"))
stopifnot(as.character(packageVersion("GeneReticarta", lib.loc = rlib)) == "0.4.3")

reheat <- file.path(supplement, "data", "reheat.tsv")
run("bash", c("scripts/check_examples.sh", file.path(output, "release-checks"), rlib, reheat))
brainseq <- file.path(supplement, "brainseq-ora")
sets <- file.path(output, "brainseq-sets.tsv")
run(python, c(file.path(brainseq, "reconstruct_sets.py"),
              if (!is.null(enrichr_gmt)) c("--gmt", enrichr_gmt),
              "--output", sets))

pc <- file.path(release, "archive-evidence", "pc1468-and-testing-family", "reproduction", "inputs")
brain_inputs <- file.path(brainseq, "inputs")
run_ora <- function(label, inputs, query, memberships, expected_tests, expected_corrected, expected_edges, validator) {
  folder <- file.path(output, label)
  result <- GeneReticarta::gene_reticarta(
    query = file.path(inputs, query), background = file.path(inputs, "background.txt"),
    gene_sets = memberships, config = file.path(inputs, "config.json"),
    r_library = rlib, executable = cli, out = folder, study = label
  )
  verification <- file.path(output, paste0(label, "-independent.json"))
  run(python, c(validator, result$directory,
                if (label == "pc1468") "--all-sources"), stdout = verification)
  stats <- jsonlite::fromJSON(verification)
  stopifnot(stats$tested_pathways == expected_tests,
            stats$corrected_pathways == expected_corrected,
            stats$corrected_edges == expected_edges)
  data.frame(run = label, tests = stats$tested_pathways,
             corrected = stats$corrected_pathways, corrected_edges = stats$corrected_edges)
}
check_brain <- file.path(brainseq, "check_real_ora.py")
results <- rbind(
  run_ora("caudate-pooled", brain_inputs, "query.txt", sets, 3228, 13, 10, check_brain),
  run_ora("caudate-higher", brain_inputs, "higher.txt", sets, 3228, 12, 19, check_brain),
  run_ora("caudate-lower", brain_inputs, "lower.txt", sets, 3228, 0, 0, check_brain),
  run_ora("pc1468", pc, "query.txt", file.path(pc, "sets.tsv"), 7115, 50, 561,
          "scripts/check_real_ora.py")
)

pc_table <- file.path(output, "pc1468", "tables", "all_terms.tsv")
archived_table <- "docs/proteomics/all-terms.tsv"
stopifnot(identical(
  readBin(pc_table, "raw", file.info(pc_table)$size),
  readBin(archived_table, "raw", file.info(archived_table)$size)
))
for (demo in c("caudate", "reheat")) {
  published <- file.path(output, paste0(demo, "-published"))
  run(python, c("scripts/publish_demo.py", file.path(output, "release-checks", demo), published))
  actual <- file.path(published, "index.html")
  expected <- file.path("docs", demo, "index.html")
  stopifnot(identical(
    readBin(actual, "raw", file.info(actual)$size),
    readBin(expected, "raw", file.info(expected)$size)
  ))
}
write.table(results, file.path(output, "reproduction-summary.tsv"),
            sep = "\t", row.names = FALSE, quote = FALSE)
print(results)
cat("GeneReticarta v0.4.3 reproduction passed. Results:", output, "\n")
