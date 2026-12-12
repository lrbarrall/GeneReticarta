"""Share the atlas map layout and compact evidence controls across public demos."""
from .gene_label_spacing import add_gene_spacing
from .hover_stability import add_stable_hover
from .module_focus_space import add_module_focus_space
from .pathway_focus_ellipse import add_pathway_focus_ellipse
from .responsive_module_fit import add_responsive_fit
from .text_collision_guard import add_text_collision_guard


CONTROLS_STYLE = """<style id="demo-compact-controls">
.map-workspace {display:block;}
#network-viewport {width:100%;box-sizing:border-box;}
#pair-dropdown {position:relative;margin-inline-start:auto;flex:none;}
#pair-dropdown > summary {cursor:pointer;padding:6px 10px;border:1px solid #7697a6;
  border-radius:4px;background:white;color:#12485b;font-weight:700;}
#pair-dropdown > summary:focus-visible {outline:2px solid #0e7490;outline-offset:2px;}
#pair-dropdown .pair-sidebar {position:absolute;inset-block-start:calc(100% + 6px);
  inset-inline-end:0;z-index:2;width:min(22rem,calc(100vw - 24px));box-sizing:border-box;
  max-height:min(60vh,28rem);overflow:auto;border:1px solid #94a3b8;border-radius:5px;
  box-shadow:0 6px 18px #13272d33;}
.connection-scroll .similarity-score {min-inline-size:7ch;white-space:nowrap;overflow-wrap:normal;}
#network[data-overview-paired]:not(.has-selection) .module-link,
#network[data-overview-paired]:not(.has-selection) .label-link {display:none;}
#network[data-dense-overview]:not(.has-selection):not(.has-hover) .edge {opacity:.035;}
</style>"""

CONTROLS_SCRIPT = """<script id="demo-shared-genes">
(()=>{
  const dropdown=document.getElementById('pair-dropdown');
  const summary=dropdown.querySelector('summary');
  document.getElementById('gene-label-bar').append(dropdown);
  document.addEventListener('pointerdown',event=>{
    if(dropdown.open&&!dropdown.contains(event.target))dropdown.open=false;
  });
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'&&dropdown.open){
      event.preventDefault();event.stopImmediatePropagation();dropdown.open=false;
      summary.focus({preventScroll:true});
    }
  },true);
  if(payload.edges.length>12*payload.nodes.length)svg.dataset.denseOverview='';
})();
</script>"""


def customize_demo(template):
    if 'id="demo-compact-controls"' in template:
        return template
    sidebar='<aside class="pair-sidebar" aria-label="Shared-gene lookup">'
    start='<details id="pair-dropdown"><summary>Shared genes</summary>'+sidebar
    if template.count(sidebar)!=1 or template.count('</aside></div>')!=1:
        raise ValueError('The v0.4.2 shared-gene panel markup was not found.')
    template=template.replace(sidebar,start,1).replace('</aside></div>','</aside></details></div>',1)
    template=template.replace('          <h2>Shared genes</h2>\n','',1)
    template=template.replace('pairResults.replaceChildren(summary,list);',
                              "pairResults.replaceChildren(summary,list);document.getElementById('pair-dropdown').open=true;",1)
    template=template.replace('function clearPair(){','function clearPair(){\n  document.getElementById("pair-dropdown").open=false;',1)
    for name,row in (('text','headRow'),('label','tr')):
        old=f"th.textContent={name};{row}.append(th);"
        new=(f"th.textContent={name};if({name}===(payload.meta.similarity_label||'Jaccard'))"
             f"th.classList.add('similarity-score');{row}.append(th);")
        if old not in template:
            raise ValueError('The connection table header markup was not found.')
        template=template.replace(old,new,1)
    if 'data-pathway-labels="adjacent"' not in template:
        template=template.replace('<svg id="network"','<svg id="network" data-pathway-labels="adjacent"',1)
        template=add_module_focus_space(add_stable_hover(add_responsive_fit(add_text_collision_guard(template))))
        template=add_pathway_focus_ellipse(add_gene_spacing(template))
    template=template.replace('</head>',CONTROLS_STYLE+'</head>',1)
    head,tail=template.rsplit('</body>',1)
    return head+CONTROLS_SCRIPT+'</body>'+tail
