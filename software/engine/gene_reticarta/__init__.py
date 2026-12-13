"""Build standalone gene set enrichment maps with GeneReticarta."""

from build_interactive_enrichment_map import MapResult, __version__, import_results
from build_interactive_enrichment_map.api import build_map as gene_reticarta

__all__ = ["MapResult", "gene_reticarta", "import_results", "__version__"]
