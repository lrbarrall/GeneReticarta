"""Prepare matched WikiPathways, GO and STRING comparisons from downloaded data."""
import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path


def read_ids(path):
    return set(path.read_text().splitlines())


def rows(path):
    with path.open(newline='') as stream:
        yield from csv.DictReader(stream, delimiter='\t')


def write_rows(path, fields, records):
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(records)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_inputs(out, name, terms, background, query):
    folder = out/name
    folder.mkdir()
    for filename, values in [('background.txt', background), ('query.txt', query)]:
        (folder/filename).write_text(''.join(value+'\n' for value in sorted(values)))
    write_rows(folder/'sets.tsv', ('uid', 'source', 'term_id', 'term', 'source_url', 'genes'),
               [(uid, source, uid, title, url, ';'.join(sorted(genes & background)))
                for (uid, source, title, url), genes in sorted(terms.items()) if genes & background])
    covered = set().union(*(genes for genes in terms.values()))
    return dict(background=len(background), query=len(query), annotated_background=len(background & covered),
                annotated_query=len(query & covered))


def prepare_annotations(raw, out):
    background = read_ids(raw/'gene-background.txt')
    query = read_ids(raw/'gene-query.txt')
    wp = {}
    with (raw/'wp.gmt').open() as stream:
        for line in stream:
            label, url, *members = line.rstrip('\n').split('\t')
            title, version, uid, species = label.rsplit('%', 3)
            if species != 'Mus musculus' or version != 'WikiPathways_20261211':
                raise ValueError('Unexpected WikiPathways release or species.')
            wp[(uid, 'WikiPathways', title, url)] = set(members)
    go = defaultdict(set)
    for row in rows(raw/'go-members.tsv'):
        uid = row['GOALL']
        go[(uid, 'GO '+row['ONTOLOGYALL'], row['TERM'],
            'https://amigo.geneontology.org/amigo/term/'+uid)].add(row['ENTREZID'])
    return {name:write_inputs(out, name, terms, background, query)
            for name, terms in [('wikipathways', wp), ('go', go)]}


def prepare_string(raw, fixture, out):
    original_bg, original_query = (read_ids(fixture/name) for name in ('background.txt','query.txt'))
    matches = defaultdict(set)
    with gzip.open(raw/'aliases.gz', 'rt') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            if row['alias'] in original_bg and 'UniProt_AC' in row['source'].split():
                matches[row['alias']].add(row['#string_protein_id'])
    mapping = {protein:next(iter(ids)) for protein, ids in matches.items() if len(ids)==1}
    write_rows(out/'string-accession-map.tsv', ('uniprot','string_id'), sorted(mapping.items()))
    bg = set(mapping.values())
    query = {mapping[p] for p in original_query & mapping.keys()}
    terms = defaultdict(set)
    with gzip.open(raw/'terms.gz', 'rt') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            if row['category']=='Local Network Cluster (STRING)':
                uid = row['term']
                terms[(uid, 'STRING clusters', row['description'], 'https://string-db.org/')].add(row['#string_protein_id'])
    report = write_inputs(out,'string',terms,bg,query)
    report.update(unique_accessions=len(mapping), query_accessions_mapped=len(original_query & mapping.keys()),
                  ambiguous_accessions=sum(len(ids)>1 for ids in matches.values()),
                  edge_confidence_min=0.7, species_taxid=10090)
    aliases = defaultdict(list)
    for p in sorted(mapping.keys() & original_query):
        aliases[mapping[p]].append(p)
    edges = {}
    with gzip.open(raw/'links.gz','rt') as stream:
        next(stream)
        for line in stream:
            a,b,score=line.split()
            if a in query and b in query and a!=b and int(score)>=700:
                pair=tuple(sorted((a,b)))
                edges[pair]=max(edges.get(pair,0),int(score))
    report['association_links']=len(edges)
    report['proteins_with_links']=len(set().union(*edges))
    report['isolates']=len(query)-report['proteins_with_links']
    write_rows(out/'string-nodes.tsv', ('string_id','query_accessions'),
               [(uid,';'.join(aliases[uid])) for uid in sorted(query)])
    write_rows(out/'string-edges.tsv', ('protein_a','protein_b','combined_score'),
               [(*pair, score/1000) for pair,score in sorted(edges.items())])
    return report


def combine_collections(raw, fixture, out):
    accession_to_gene = {row['UNIPROT']:row['ENTREZID'] for row in rows(raw/'uniprot-entrez.tsv')}
    string_to_genes = defaultdict(set)
    for row in rows(out/'string-accession-map.tsv'):
        gene = accession_to_gene.get(row['uniprot'])
        if gene:
            string_to_genes[row['string_id']].add(gene)
    string_to_gene = {uid:next(iter(genes)) for uid,genes in string_to_genes.items() if len(genes)==1}
    background,query = (read_ids(raw/name) for name in ('gene-background.txt','gene-query.txt'))
    terms = {}
    for folder,mapping in [(fixture,accession_to_gene),(out/'wikipathways',None),(out/'go',None),
                           (out/'string',string_to_gene)]:
        for row in rows(folder/'sets.tsv'):
            key = (row['uid'],row['source'],row['term'],row['source_url'])
            members = set(row['genes'].split(';'))
            if mapping is not None:
                members = {mapping[member] for member in members if member in mapping}
            terms[key] = members
    report = write_inputs(out,'combined',terms,background,query)
    report['ambiguous_string_to_gene_ids_excluded'] = sum(len(genes)>1 for genes in string_to_genes.values())
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path)
    parser.add_argument('fixture', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    report = prepare_annotations(args.raw,args.out)
    report['string'] = prepare_string(args.raw,args.fixture,args.out)
    report['combined'] = combine_collections(args.raw,args.fixture,args.out)
    report['mapping'] = json.loads((args.raw/'go-provenance.json').read_text())
    report['source_sha256'] = {name:digest(args.raw/name) for name in ('wp.gmt','aliases.gz','links.gz','terms.gz','go-members.tsv')}
    (args.out/'comparison-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
