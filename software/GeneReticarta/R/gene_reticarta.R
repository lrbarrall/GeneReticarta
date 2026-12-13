gene_reticarta <- function(query, background, gene_sets, out,
                            study = "Gene-list enrichment map",
                            config = NULL, r_library = NULL,
                            executable = "gene-reticarta") {
    command <- Sys.which(executable)
    if (!nzchar(command)) {
        stop("Install the GeneReticarta Python package and make gene-reticarta available on PATH.", call. = FALSE)
    }

    args <- c(
        "build",
        paste0("--query=", query),
        paste0("--background=", background),
        paste0("--sets=", gene_sets),
        paste0("--out=", out),
        paste0("--study=", study)
    )
    if (!is.null(config)) {
        args <- c(args, paste0("--config=", config))
    }
    if (!is.null(r_library)) {
        args <- c(args, paste0("--r-library=", r_library))
    }

    status <- system2(command, shQuote(args))
    if (status != 0L) {
        stop("GeneReticarta exited with status ", status, ".", call. = FALSE)
    }
    directory <- normalizePath(out, mustWork = TRUE)
    invisible(list(
        directory = directory,
        html = file.path(directory, "index.html"),
        provenance = file.path(directory, "provenance.json")
    ))
}
