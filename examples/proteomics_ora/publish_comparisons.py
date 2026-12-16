"""Add the STRING network and complete reporting to one standalone PC1468 map."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil

from prepare_comparisons import digest, rows
from render_string import download_links


def crosscheck_go(raw):
    reference = {row['uid']:row for row in rows(raw/'combined-build/tables/all_terms.tsv')}
    report = {}
    for ontology in ('bp','cc'):
        external = list(rows(raw/f'clusterprofiler-{ontology}.tsv'))
        errors = [abs(float(row['pvalue'])-float(reference[row['ID']]['pvalue'])) for row in external]
        same_hits = all(set(row['geneID'].split('/'))==set(reference[row['ID']]['hits'].split(';'))
                        for row in external)
        if not same_hits or max(errors)>=1e-10:
            raise ValueError(f'clusterProfiler and the map disagree for GO {ontology.upper()}')
        report[ontology] = dict(clusterprofiler_rows=len(external), max_absolute_p_difference=max(errors),
                               matching_hit_sets=same_hits)
    return report


def add_associations(html, network, report):
    button = '<button type="button" id="view-string" aria-pressed="false" aria-controls="string-associations">STRING protein associations</button>'
    if html.count('<p id="view-status"') != 1:
        raise ValueError('Expected the evidence-view controls.')
    html = html.replace('<p id="view-status"',button+'<p id="view-status"',1)
    total = report['ora']
    description = (f'<details style="padding:8px 20px"><summary>Proteomics inputs and annotation sources</summary>'
                   f'<p>Common background: {total["background_genes"]:,} measured mouse genes. The '
                   f'{total["query_genes"]:,} query genes map from 410 nominal protein hits. Individual '
                   f'proteins with source q &lt; 0.05: zero. Pathway BH correction pools all '
                   f'{total["tested_pathways"]:,} eligible terms across Reactome, WikiPathways, '
                   'GO Biological Process and Cellular Component, and STRING local clusters.</p>'
                   '<p><a href="comparison.html">Methods, mapping counts and data licenses</a> · '
                   '<a href="comparison-provenance.json">Provenance</a></p></details>')
    html = html.replace('</nav><iframe','</nav>'+description+'<iframe',1)
    payload = re.search(r'<script id="data" type="application/json">(.*?)</script>', network, re.S)
    if payload is None or network.count('<p id="string-downloads">') != 1:
        raise ValueError('Expected a standalone STRING network with its embedded downloads.')
    downloads = download_links(json.loads(payload[1]))
    network = re.sub(r'<p id="string-downloads">.*?</p>', '', network, count=1)
    # Keep download activation in the top-level document, outside the sandboxed frame.
    panel = ('<section id="string-associations" hidden>'+downloads+'<iframe id="string-frame" '
             'title="STRING protein associations" sandbox="allow-scripts allow-downloads allow-same-origin"></iframe></section>')
    html = html.replace('</iframe></main>','</iframe>'+panel+'</main>',1)
    css = ('<style>#map-frame[hidden],#string-associations[hidden]{display:none}'
           '#string-downloads{margin:1rem 20px}'
           '#string-frame{min-height:970px;width:100%;border:0}</style>')
    html = html.replace('</head>',css+'</head>',1)
    data = json.dumps(network).replace('<','\\u003c')
    script = """<script id="string-data" type="application/json">__NETWORK__</script>
<script>
(()=>{
  const control=document.getElementById('view-string'), panel=document.getElementById('string-associations');
  const stringFrame=document.getElementById('string-frame'), map=document.getElementById('map-frame');
  const tabs=['view-fdr','view-context'].map(id=>document.getElementById(id));
  control.addEventListener('click',()=>{
    if(!stringFrame.hasAttribute('srcdoc'))stringFrame.srcdoc=JSON.parse(document.getElementById('string-data').textContent);
    panel.hidden=false;map.hidden=true;control.setAttribute('aria-pressed','true');
    for(const tab of tabs)tab.setAttribute('aria-pressed','false');
    document.getElementById('view-status').textContent='STRING v12.5 protein associations among mapped nominal hits.';
  });
  for(const tab of tabs)tab.addEventListener('click',()=>{
    map.hidden=false;panel.hidden=true;control.setAttribute('aria-pressed','false');
  });
})();
</script>"""
    return html.replace('</body>',script.replace('__NETWORK__',data)+'</body>',1)


def write_reports(destination, report):
    table_rows = ''.join(f'<tr><th scope="row">{source}</th><td>{counts["tested"]:,}</td>'
                         f'<td>{counts["bh_supported"]:,}</td></tr>'
                         for source,counts in report['testing_by_library'].items())
    html = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PC1468 integrated proteomics map methods</title>
<style>
body{max-width:65rem;margin:2rem auto;padding:0 1rem;color:#142c3a;font:1rem/1.55 system-ui}
a{color:#006481}th,td{padding:.45em .65em;border-bottom:1px solid #ccd8dd;text-align:left}
table{border-collapse:collapse}caption{caption-side:top;text-align:left;font-weight:600}
</style><p><a href="./#context">Open the integrated interactive map</a></p>
<h1>PC1468 integrated proteomics map methods</h1>
<p>All four annotation collections use one background of __BG__ mouse Entrez genes projected from 7,302 quantified
protein accessions. The 410 nominal protein hits map to __QUERY__ unique query genes. The source study found zero
FDR-supported individual proteins. These pathway results are conditional on the exploratory query.</p>
<table><caption>Term counts under one pooled BH correction</caption>
<thead><tr><th>Collection</th><th>Tested</th><th>BH q &lt; 0.05</th></tr></thead>
<tbody>__ROWS__</tbody></table>
<p>Entrez mapping excludes accessions with ambiguous gene mappings and deduplicates genes. STRING cluster membership
is projected through matched UniProt accessions. Ambiguous STRING-to-Entrez mappings are excluded. The map uses a
one-sided hypergeometric test for sets with 10–500 measured genes. BH includes zero-hit terms across the combined
testing family. Links require at least two shared query genes and Jaccard ≥ 0.15, including between collections.</p>
<p>clusterProfiler agreed on nominal P values and hit sets for __GO_CHECKS__ terms across its separate GO BP and CC
runs. The integrated map recalculates BH across all collections. The STRING protein-association tab retains native
STRING protein identifiers and shows associations scoring at least 0.70 among the nominal query accessions mapped
to STRING. The graph concerns database associations, so it is presented separately within the same HTML.</p>
<p>Annotation sources include <a href="https://doi.org/10.5281/zenodo.24067822">Reactome v98</a> (CC0),
<a href="https://data.wikipathways.org/">mouse WikiPathways, 11 December 2026</a> (CC0),
<a href="https://geneontology.org/page/use-and-license">Gene Ontology Consortium data</a> (CC BY 4.0, mouse OrgDb
3.22.0 with GO source dated 22 July 2025, GO.db 3.23.1 labels), and
<a href="https://string-db.org/cgi/access.pl">STRING v12.5</a> (CC BY 4.0, mouse taxon 10090). These data were
projected onto the measured background. See the provenance for source checksums and mapping details.</p>
<p><a href="comparison-provenance.json">Mapping, source versions and checks</a> ·
<a href="all-terms.tsv">Full combined term results</a> · <a href="provenance.json">Build manifest</a></p></html>"""
    replacements = {'ROWS':table_rows,'BG':f'{report["ora"]["background_genes"]:,}',
                    'QUERY':f'{report["ora"]["query_genes"]:,}',
                    'GO_CHECKS':f'{sum(r["clusterprofiler_rows"] for r in report["clusterprofiler_crosscheck"].values()):,}'}
    for marker,value in replacements.items():
        html = html.replace('__'+marker+'__',value)
    (destination/'comparison.html').write_text(html)
    (destination/'comparison-provenance.json').write_text(json.dumps(report,indent=2)+'\n')


def publish(raw, destination):
    prepared = raw/'combined-inputs'
    report = json.loads((prepared/'comparison-provenance.json').read_text())
    report['clusterprofiler_crosscheck'] = crosscheck_go(raw)
    report['ora'] = json.loads((raw/'combined-validation.json').read_text())
    terms = raw/'combined-build/tables/all_terms.tsv'
    counts = Counter()
    significant = Counter()
    for row in rows(terms):
        source = row['source']
        counts[source] += 1
        significant[source] += float(row['q_global']) < 0.05
    report['testing_by_library'] = {source:dict(tested=counts[source],bh_supported=significant[source])
                                   for source in sorted(counts)}
    report['annotation_sources'] = {
        'Reactome':{'version':'98','license':'CC0-1.0','record':'https://doi.org/10.5281/zenodo.24067822'},
        'WikiPathways':{'version':'2026-12-11','license':'CC0-1.0','record':'https://data.wikipathways.org/'},
        'GO':{'version':'org.Mm.eg.db 3.22.0; GO.db 3.23.1','license':'CC-BY-4.0',
              'record':'https://geneontology.org/page/use-and-license'},
        'STRING':{'version':'12.5','license':'CC-BY-4.0','taxon':10090,'record':'https://string-db.org/cgi/access.pl'},
    }
    shutil.copytree(raw/'combined-site',destination)
    shutil.copyfile(terms,destination/'all-terms.tsv')
    write_reports(destination,report)
    page = destination/'index.html'
    page.write_text(add_associations(page.read_text(), (prepared/'string-network.html').read_text(), report))
    manifest_file = destination/'provenance.json'
    manifest = json.loads(manifest_file.read_text())
    manifest['annotation_sources'] = report['annotation_sources']
    for name in ('index.html','all-terms.tsv','comparison.html','comparison-provenance.json'):
        manifest['outputs'][name] = digest(destination/name)
    manifest_file.write_text(json.dumps(manifest,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw',type=Path)
    parser.add_argument('destination',type=Path)
    args = parser.parse_args()
    publish(args.raw,args.destination)
