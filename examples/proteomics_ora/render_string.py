"""Write a standalone SVG-based browser view of the STRING query network."""
import argparse
from base64 import b64encode
import csv
from io import StringIO
import json
from pathlib import Path
from prepare_comparisons import rows


def download_links(data):
    def link(identifier, filename, label, header, values):
        table = StringIO()
        writer = csv.writer(table, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(values)
        encoded = b64encode(table.getvalue().encode("utf-8")).decode("ascii")
        return (f'<a id="{identifier}" download="{filename}" '
                f'href="data:text/tab-separated-values;charset=utf-8;base64,{encoded}">{label}</a>')

    proteins = link("nodes-download", "string-nodes.tsv", "Protein identifiers",
                    ("string_id", "query_accessions"),
                    ((uid, node["query_accessions"]) for uid, node in data["nodes"].items()))
    columns = ("protein_a", "protein_b", "combined_score")
    scores = link("edges-download", "string-edges.tsv", "Association scores", columns,
                  ([edge[column] for column in columns] for edge in data["edges"]))
    return f'<p id="string-downloads">{proteins} · {scores}</p>'



def render(raw, output):
    nodes = {n['string_id']:n for n in rows(raw/'string-nodes.tsv')}
    edges = list(rows(raw/'string-edges.tsv'))
    layout = {r['string_id']:(float(r['x']),float(r['y'])) for r in rows(raw/'string-layout.tsv')}
    report = json.loads((raw/'comparison-provenance.json').read_text())['string']
    min_x,min_y = (min(p[i] for p in layout.values()) for i in range(2))
    max_x,max_y = (max(p[i] for p in layout.values()) for i in range(2))
    width,height = 1100,700
    scale = min((width-60)/(max_x-min_x),(height-60)/(max_y-min_y))
    coordinates = {uid:(round(30+(x-min_x)*scale,2),round(30+(y-min_y)*scale,2))
                   for uid,(x,y) in layout.items()}
    assert set().union(*(set((r['protein_a'],r['protein_b'])) for r in edges)) == set(coordinates)
    payload = dict(nodes=nodes, edges=edges, coordinates=coordinates)
    data = json.dumps(payload,separators=(',',':')).replace('<','\\u003c')
    page = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PC1468 STRING protein associations</title>
<style>
body{margin:0 auto;max-width:72rem;padding:1.1rem;font:1rem/1.5 system-ui;color:#142c3a;background:#fafcfd}
a{color:#006481}h1{margin:.4em 0}input,button{font:inherit}input{padding:.35rem}
#status{min-height:1.5rem;font-weight:600}svg{width:100%;border:1px solid #c7d6dd;background:white;border-radius:6px}
.edge{stroke:#617d8d;stroke-width:1;opacity:.35}circle{fill:#0b7892;stroke:white;stroke-width:.8;cursor:pointer}
.dim{opacity:.08}.active{fill:#c05110;opacity:1}.active-edge{stroke:#a94209;stroke-width:2;opacity:.86}
</style>
<h1>STRING protein associations</h1>
<p>Mouse STRING v12.5 functional associations with a combined score of at least 0.70 between mapped PC1468 nominal hits. The graph shows __LINKED__ connected proteins and __EDGES__ links. The protein table also includes __ISOLATES__ isolates. These scores describe STRING associations, not interaction measurements from PC1468.</p>
__DOWNLOADS__
<label>Find a protein <input id="search" list="proteins" type="search" placeholder="UniProt accession or STRING ID"></label>
<datalist id="proteins"></datalist> <button id="reset" type="button">Reset</button>
<p id="status" role="status">Select a node or search to highlight its associations.</p>
<svg viewBox="0 0 1100 700" role="img" aria-label="STRING association graph"></svg>
<p>Data derived from <a href="https://string-db.org/">STRING v12.5</a>, mouse taxon 10090, under <a href="https://string-db.org/cgi/access.pl">CC BY 4.0</a>. Layout is seeded and serves visualization only.</p>
<script id="data" type="application/json">__DATA__</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent);
const svg=document.querySelector('svg'), status=document.getElementById('status');
const lookup=new Map(), markers=new Map(), connections=[], neighbors=new Map();
function element(tag,attributes,parent){
  const n=document.createElementNS('http://www.w3.org/2000/svg',tag);
  for(const [key,value] of Object.entries(attributes))n.setAttribute(key,value);
  parent.append(n);return n;
}
for(const {protein_a:a,protein_b:b,combined_score:score} of data.edges){
  const [x1,y1]=data.coordinates[a], [x2,y2]=data.coordinates[b];
  const line=element('line',{x1,y1,x2,y2,class:'edge'},svg);
  element('title',{},line).textContent=a+' · '+b+' · '+score;
  connections.push({a,b,line});
  for(const [source,target] of [[a,b],[b,a]]){
    if(!neighbors.has(source))neighbors.set(source,new Set());
    neighbors.get(source).add(target);
  }
}
for(const [id,node] of Object.entries(data.nodes)){
  for(const name of [id,...node.query_accessions.split(';')]){
    lookup.set(name.toUpperCase(),id);
    const option=document.createElement('option');option.value=name;document.getElementById('proteins').append(option);
  }
  if(!data.coordinates[id])continue;
  const [cx,cy]=data.coordinates[id];
  const mark=element('circle',{cx,cy,r:4},svg);
  element('title',{},mark).textContent=node.query_accessions+' · '+id;
  mark.addEventListener('click',()=>select(id));markers.set(id,mark);
}
function select(id){
  const linked=neighbors.get(id)||new Set();
  for(const [key,mark] of markers){
    mark.classList.toggle('dim',!!id&&key!==id&&!linked.has(key));
    mark.classList.toggle('active',key===id);
  }
  for(const {a,b,line} of connections){
    const isSelected=a===id||b===id;
    line.classList.toggle('dim',!!id&&!isSelected);
    line.classList.toggle('active-edge',isSelected);
  }
  status.textContent=id?data.nodes[id].query_accessions+' · '+id+' · '+linked.size+' associations':
    'Select a node or search to highlight its associations.';
}
const search=document.getElementById('search');
search.addEventListener('change',()=>{
  const id=lookup.get(search.value.trim().toUpperCase());
  if(id||!search.value.trim())select(id);
  else status.textContent='No matching protein.';
});
document.getElementById('reset').addEventListener('click',()=>{search.value='';select(null);});
</script></html>"""
    for key,value in {'LINKED':report['proteins_with_links'],'EDGES':report['association_links'],
                      'ISOLATES':report['isolates'],'DATA':data,'DOWNLOADS':download_links(payload)}.items():
        page=page.replace('__'+key+'__',str(value))
    output.write_text(page)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    render(args.inputs,args.output)
