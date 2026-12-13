\name{gene_reticarta}
\alias{gene_reticarta}
\title{Build an Interactive Gene Set Enrichment Map}
\usage{
gene_reticarta(query, background, gene_sets, out,
                study = "Gene-list enrichment map", config = NULL,
                r_library = NULL, executable = "gene-reticarta")
}
\arguments{
  \item{query}{Path to a text file of query gene identifiers, one per line.}
  \item{background}{Path to a text file of eligible gene identifiers, one per line.}
  \item{gene_sets}{Path to a gene membership TSV in GeneReticarta format.}
  \item{out}{Path to a new output directory.}
  \item{study}{Title displayed in the viewer.}
  \item{config}{Optional path to a JSON file of build settings.}
  \item{r_library}{Optional path to the restored R package library.}
  \item{executable}{Name or path of the installed GeneReticarta executable.}
}
\description{
Runs the GeneReticarta command-line ORA workflow for the supplied files.
The Python package and the engine's R dependencies must be installed.
}
\value{
Invisibly returns a list with the paths to the output directory, HTML map,
and build provenance.
}
