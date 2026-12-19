#!/usr/bin/env Rscript

# BrainSeq caudate signed GSEA viewer, GeneReticarta v0.4.3.
# In RStudio, source this file and call reproduce_caudate() with the bundle path.
# The starting point is the public pathway results table, including original
# scores, P values, adjusted P values, and leading edges where available.

reproduce_caudate <- function(bundle_dir, output_dir = "caudate-reproduction",
                              release_dir = NULL, r_library = NULL,
                              python = Sys.which("python3.12")) {
  # 1. Locate the public inputs and create an empty output directory.
  # Keep the inputs, generated network, and final viewer separately inspectable.
  bundle_dir <- normalizePath(bundle_dir, mustWork = TRUE)
  data_dir <- file.path(bundle_dir, "data")
  if (!dir.exists(data_dir)) data_dir <- file.path(bundle_dir, "..", "caudate")
  results_file <- file.path(data_dir, "gsea_results.tsv")
  source_file <- file.path(data_dir, "source.json")
  if (!all(file.exists(c(results_file, source_file)))) {
    stop("Keep the bundled data/ directory beside reproduce_caudate.R.")
  }
  if (getRversion() != "4.6.1") stop("Use R 4.6.1 to reproduce the archived environment.")
  if (!nzchar(python)) stop("Install Python 3.12 or supply its executable path.")
  python <- normalizePath(python, mustWork = TRUE)
  py_version <- system2(python, "--version", stdout = TRUE)
  if (!grepl("^Python 3\\.12\\.", py_version[1])) stop("Use Python 3.12.")
  if (!is.null(release_dir)) release_dir <- normalizePath(release_dir, mustWork = TRUE)
  if (!is.null(r_library)) r_library <- normalizePath(r_library, mustWork = TRUE)
  if (file.exists(output_dir) || !dir.create(output_dir, recursive = TRUE)) {
    stop("Choose a new output directory.")
  }
  output_dir <- normalizePath(output_dir)

  run <- function(command, arguments, env = character()) {
    status <- system2(command, shQuote(arguments), env = env)
    if (status != 0L) stop(basename(command), " failed with status ", status)
  }
  sha256 <- function(path) {
    system2(python, shQuote(c("-c",
      "from hashlib import sha256; from pathlib import Path; import sys; print(sha256(Path(sys.argv[1]).read_bytes()).hexdigest())",
      path)), stdout = TRUE)
  }
  rscript <- file.path(R.home("bin"), "Rscript")

  # 2. Obtain the exact source used for the manuscript release.
  # Supply an extracted Additional file 4 directory to skip the source download.
  revision <- "51577b950200833fb0c4666ed4b3bb9a29d2fa84"
  if (is.null(release_dir)) {
    archive <- file.path(output_dir, "source.tar.gz")
    source_url <- paste0("https://codeload.github.com/lrbarrall/GeneReticarta/tar.gz/", revision)
    download.file(source_url, archive, mode = "wb")
    untar(archive, exdir = output_dir)
    release_dir <- file.path(output_dir, paste0("GeneReticarta-", revision))
  }
  wheel <- file.path(release_dir, "software", "gene_reticarta-0.4.3-py3-none-any.whl")
  builder <- file.path(release_dir, "scripts", "gsea", "build_map.py")
  publisher <- file.path(release_dir, "scripts", "publish_demo.py")
  lock_file <- file.path(release_dir, "scripts", "r-dependencies.lock.tsv")
  if (!all(file.exists(c(wheel, builder, publisher, lock_file)))) {
    stop("Point release_dir to the root of the extracted GeneReticarta v0.4.3 release.")
  }
  if (!identical(sha256(wheel), "cb59690268040b2541cb4365bea8d99bff04abbb70b5dafb6a2300c378d01afb")) {
    stop("The wheel checksum differs from the archived GeneReticarta v0.4.3 wheel.")
  }

  # 3. Install the archived Python wheel and restore the exact R package versions.
  # Python renders the viewer. R and igraph compute repeated clustering for the demo.
  venv <- file.path(output_dir, "python-env")
  run(python, c("-m", "venv", venv))
  venv_python <- file.path(venv, "bin", "python")
  run(venv_python, c("-m", "pip", "install", "--no-index", "--no-deps", wheel))
  if (is.null(r_library)) {
    r_library <- file.path(output_dir, "Rlib")
    run(rscript, c("--vanilla", file.path(release_dir, "scripts", "install_r_dependencies.R"),
                   r_library))
  }
  lock <- read.delim(lock_file, colClasses = "character")
  installed <- installed.packages(lib.loc = r_library)
  found <- installed[match(lock$Package, installed[, "Package"]), "Version"]
  if (!identical(unname(found), lock$Version)) stop("R library versions differ from the release lock.")
  old_libs <- .libPaths()
  on.exit(.libPaths(old_libs), add = TRUE)
  .libPaths(c(r_library, old_libs))
  r_env <- paste0("R_LIBS_USER=", shQuote(r_library))

  # 4. Validate the input and retain its original testing family.
  # The public subset has 5,707 GO/Reactome rows. Its adjusted P values were
  # calculated over all 6,015 original tests, including rows outside this subset.
  source <- jsonlite::fromJSON(source_file)
  stopifnot(identical(sha256(results_file), source$fixture_sha256), source$analysis_family == 6015L)
  terms <- read.delim(results_file, quote = "", check.names = FALSE)
  stopifnot(nrow(terms) == 5707L, !anyDuplicated(terms$uid),
            sum(terms$adjusted_pvalue < 0.05, na.rm = TRUE) == 45L)

  # 5. Build the signed GSEA network from the supplied leading-edge genes.
  # NES retains its original sign. Matches between pathways are based on shared
  # leading-edge genes. The builder applies display pruning without recalculating FDR.
  build_dir <- file.path(output_dir, "caudate-build")
  run(venv_python, c(builder, "--results", results_file, "--out", build_dir,
    "--study", "BrainSeq caudate | GO and Reactome GSEA",
    "--reference", paste0("https://doi.org/", source$doi),
    "--positive", "higher in schizophrenia", "--negative", "lower in schizophrenia",
    "--input-note", "GO and Reactome rows are shown. Adjusted P values use the original 6,015-test family."))

  # 6. Apply the archived gallery publisher.
  # This adds the saved clustering analyses for each displayed graph and produces
  # the self-contained viewer with elliptical pathway focus and shared-gene controls.
  viewer_dir <- file.path(output_dir, "caudate-viewer")
  run(venv_python, c(publisher, build_dir, viewer_dir), env = r_env)

  # 7. Verify representative scientific and display outputs.
  # The corrected view plus the separate table should account for all 45
  # significant pathways in the public subset.
  graph <- jsonlite::fromJSON(file.path(viewer_dir, "map_data.json"), simplifyVector = FALSE)
  summary <- data.frame(
    view = c("FDR-supported", "Exploratory", "Other significant"),
    pathways = c(length(graph$views$fdr$nodes), length(graph$views$context$nodes),
                 length(graph$other_significant)),
    links = c(length(graph$views$fdr$edges), length(graph$views$context$edges), NA_integer_)
  )
  stopifnot(identical(summary$pathways, c(31L, 78L, 14L)),
            identical(summary$links, c(80L, 200L, NA_integer_)))
  html <- file.path(viewer_dir, "index.html")
  if (!identical(sha256(html), "ed0f053415ac3d83b9ebd9e0fc428f22ae2fc57dc80ea4bd3a0899518d85dfb6") ||
      !identical(sha256(file.path(viewer_dir, "map_data.json")), "d890de98ae5eb5954ed421b80e9fcdb46c7559479d2385a4a39e8f8c8f20b404")) {
    stop("The rebuilt HTML or network data differs from the archived Caudate viewer.")
  }
  write.table(summary, file.path(output_dir, "verification.tsv"),
              sep = "\t", row.names = FALSE, quote = FALSE)
  message("GeneReticarta v0.4.3 Caudate viewer and network data match the archive byte for byte.")
  print(summary, row.names = FALSE)
  message("Open: ", html)
  invisible(html)
}

if (sys.nframe() == 0L) {
  # 8. Command-line wrapper. Source the file interactively to use the function instead.
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) > 3L) stop("Usage: Rscript reproduce_caudate.R [NEW_OUTPUT] [RELEASE_DIR] [R_LIBRARY]")
  script <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)[1])
  script <- gsub("~+~", " ", script, fixed = TRUE)
  reproduce_caudate(dirname(normalizePath(script, mustWork = TRUE)),
    output_dir = if (length(args)) args[1] else "caudate-reproduction",
    release_dir = if (length(args) >= 2L) args[2],
    r_library = if (length(args) >= 3L) args[3])
}
