"""Package a v0.4.2 demo with saved clustering analysis for each displayed view."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from build_interactive_enrichment_map import __version__, membership
from build_interactive_enrichment_map.evidence import build_evidence_viewer, edges_for, write
from gsea.viewer.demo_viewer import customize_demo


SLOT = re.compile(r'(<script id="enrichment-views" type="application/json">)(.*?)(</script>)', re.S)
FOCUS_CSS = """<style id="demo-focus">
.focus-layout :is(.node-marker,.label-group[data-id],.label-link):not(.is-expanded),
.module-selection :is(.node-marker,.label-group[data-id],.label-link):not(.is-module-member),
.module-selection :is(.module-label,.module-hull,.module-link):not(.is-selected),
.module-selection .edge:not(.is-related) {visibility:hidden;pointer-events:none}
</style>"""
RUNS = 500
SEED = 149
CUTOFF = 0.8
CORE_MIN = 3


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(view, config, output):
    # Community analysis uses the exact retained nodes and qualifying Jaccard
    # links of this view. Check the reconstructed graph before running R.
    nodes = view['nodes']
    if not nodes:
        view['meta']['membership'] = None
        return {'runs': 0, 'reason': 'No pathways in this view'}
    config = {**config, 'stability_runs': RUNS, 'seed': SEED,
              'consensus_cutoff': CUTOFF, 'min_module_terms': CORE_MIN}
    if config.get('similarity_metric', 'jaccard') != 'jaccard':
        raise ValueError('The published clustering analysis requires Jaccard links.')
    by_id = {n['id']: n['uid'] for n in nodes}
    rows = [dict(uid=n['uid'], hits=n['core_genes'], source=n['source_detail'],
                 term=n['description'], pvalue=n['pvalue'], q_global=n['qvalue']) for n in nodes]
    edges = edges_for(rows, config)

    def edge_key(a,b,genes):
        return (tuple(sorted((a,b))), tuple(sorted(filter(None, genes.split(';')))))

    if {edge_key(e['from'],e['to'],e['shared_genes']) for e in edges} != {
        edge_key(by_id[e['source']],by_id[e['target']],e['shared_gene_symbols']) for e in view['edges']
    }:
        raise ValueError('The reconstructed clustering graph differs from the displayed graph.')

    output.mkdir(parents=True)
    with TemporaryDirectory(prefix='demo-consensus-') as folder:
        tables = Path(folder)
        write(tables/'all_terms.tsv', rows, list(rows[0]))
        write(tables/'module_audit.tsv', rows, ['uid','source'])
        settings_file = tables/'config.json'
        settings_file.write_text(json.dumps(config))
        community = tables/'community'
        subprocess.run(['Rscript','--vanilla',str(Path(membership.__file__).with_name('community.R')),
                        str(tables),str(community),str(settings_file)], check=True)
        records, settings, matrix = membership.membership_evidence(tables, rows, edges, config)
        if not all(r['assessed'] for r in records.values()):
            raise ValueError('The clustering run did not assess every displayed pathway.')
        settings['scope'] = 'Fixed displayed graph for this evidence view'
        for name in ('protocol.json','coassignment.tsv','consensus_cores.tsv','consensus_terms.tsv','runs.tsv'):
            shutil.copyfile(community/name, output/name)
        for record in records.values():
            record['scope'] = settings['scope']
        membership.export_membership(output, records)

    view['meta']['membership'] = settings
    for node in nodes:
        record = records[node['uid']]
        node.update(membership=record, stable_core=record['core'],
                    boundary_status=record['state'].replace('_',' '),
                    retention_frequency=record['retention_frequency'],
                    within_core_coassignment=record['within_mean'],
                    best_core_coassignment=max((p['mean'] for p in record['profile']
                                                 if p['mean'] is not None), default=None))
    for edge in view['edges']:
        edge['coassignment'] = matrix[by_id[edge['source']]][by_id[edge['target']]]
    return {**settings, 'terms_assessed':len(nodes), 'links':len(edges)}


def publish(source, output, *, max_pathways=None):
    manifest = json.loads((source/'provenance.json').read_text())
    version = manifest.get('engine_version', manifest.get('version'))
    if version != __version__:
        raise ValueError('Use the engine version that built the input demo.')
    artifacts = source
    if max_pathways is not None:
        if 'display_config' in manifest:
            raise ValueError('The pathway limit requires an ORA analysis directory.')
        with TemporaryDirectory(prefix='demo-pathway-limit-') as folder:
            artifacts = Path(folder)
            metadata = {key: manifest.get(key, '') for key in ('study', 'reference')}
            build_evidence_viewer(source/'tables', artifacts, metadata, manifest['config'],
                                  max_pathways=max_pathways)
            return package_demo(artifacts, output, manifest, max_pathways=max_pathways)
    return package_demo(artifacts, output, manifest)


def package_demo(artifacts, output, manifest, *, max_pathways=None):
    version = manifest.get('engine_version', manifest.get('version'))
    page = (artifacts/'index.html').read_text()
    slot = SLOT.search(page)
    if not slot or 'id="demo-focus"' in page:
        raise ValueError('Supply a viewer before demo processing.')
    bundle = json.loads(slot[2])
    metadata = json.loads((artifacts/'map_data.json').read_text())
    output.mkdir()
    summaries = {}
    for key, view in bundle['views'].items():
        config = (manifest.get('corrected_display_config') if key == 'fdr' else None)
        config = config or manifest.get('display_config') or manifest['config']
        summaries[key] = analyze(view, config, output/'analyses'/key)
        if max_pathways is None and 'display_config' not in manifest and key == 'context':
            view['meta']['filters'] = ('Nominal evidence for context. Hollow markers indicate pathways '
                                      'without corrected support. Additional analyses summarize stability '
                                      'on the displayed graph.')
            view['meta']['moduleMeaning'] = 'Connected display groups'
    template = bundle['template']
    template = template.replace('</head>', FOCUS_CSS+'</head>',1)
    template = template.replace('full exploratory context graph','displayed graph for this evidence view')
    # A stable core can be a subset of a display module.
    template = template.replace(
        "const target=data.meta.view==='context'?data.nodes.find(n=>n.membership?.core===p.core&&n.module!=='0'):null;",
        "const target=null;")
    bundle['template'] = customize_demo(template)
    encoded = json.dumps(bundle, separators=(',',':')).replace('<','\\u003c')
    (output/'index.html').write_text(page[:slot.start(2)]+encoded+page[slot.end(2):])
    metadata.update(bundle['views'][bundle['default_view']], views=bundle['views'])
    (output/'map_data.json').write_text(json.dumps(metadata,indent=2)+'\n')
    for name in ('map.svg','context.svg'):
        shutil.copyfile(artifacts/name,output/name)
    if 'display_config' not in manifest:
        manifest['inputs_note'] = 'Digests refer to canonical inputs after engine normalization.'
    manifest['engine_version'] = version
    manifest['build_channel'] = 'release'
    manifest['release_tag'] = 'v'+version
    manifest['demo_processing'] = {'script':'scripts/publish_demo.py', 'membership':summaries}
    if max_pathways is not None:
        manifest['demo_processing']['max_pathways'] = max_pathways
        manifest['demo_processing']['pathway_rank'] = ['q_global', 'pvalue', 'uid']
    manifest['outputs'] = {p.relative_to(output).as_posix():digest(p) for p in sorted(output.rglob('*')) if p.is_file()}
    (output/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Freshly built map directory')
    parser.add_argument('output', type=Path, help='New directory for the public demo')
    parser.add_argument('--max-pathways', type=int,
                        help='Limit both ORA views to a shared pool ranked by adjusted P, nominal P and ID')
    args = parser.parse_args()
    if args.max_pathways is not None and args.max_pathways < 1:
        parser.error('--max-pathways must be positive')
    publish(args.source, args.output, max_pathways=args.max_pathways)
