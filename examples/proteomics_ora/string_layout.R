# Lay out linked nominal-hit proteins. Isolates remain in the accompanying table.
args <- commandArgs(TRUE)
nodes <- read.delim(args[1], check.names = FALSE)
edges <- read.delim(args[2], check.names = FALSE)
linked <- unique(c(edges$protein_a, edges$protein_b))
vertices <- nodes[nodes$string_id %in% linked, ]
graph <- igraph::graph_from_data_frame(edges, directed = FALSE, vertices = vertices)
set.seed(149)
xy <- igraph::layout_with_fr(graph, weights = edges$combined_score, niter = 500)
write.table(data.frame(string_id = vertices$string_id, x = xy[, 1], y = xy[, 2]),
            args[3], sep = "\t", quote = FALSE, row.names = FALSE)
