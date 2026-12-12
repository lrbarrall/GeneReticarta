/* Measure application milestones and automation overhead with one browser call per pair. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const [baseline, updated, output, mode = "batch"] = process.argv.slice(2);
assert.ok(["locator","direct","batch"].includes(mode));
const tasks = JSON.parse(fs.readFileSync(path.join(baseline, 'tasks.json')));
const local = file => pathToFileURL(path.resolve(file)).href;

async function profile(page, name, task, arm) {
  const isPanel = arm === 'panel';
  let target, scope;
  if (isPanel) {
    await page.goto(local(path.join(updated, name, 'index.html')));
    target = page.frameLocator('#map-frame').locator('#pair-result');
    await target.scrollIntoViewIfNeeded();
    scope=page.frames().find(frame=>frame!==page.mainFrame() && frame.url()==='about:srcdoc');
    assert.ok(scope,'Expected offline map frame');
  } else {
    await page.goto(local(path.join(baseline, 'cy-web/web_session/index.html')));
    await page.locator('#network canvas').first().waitFor();
    await page.locator('#network-selector').selectOption({label:name});
    const ids = Object.values(task.nodes).map(n=>n.cy_id);
    await page.waitForFunction(expected=>{
      const graph=window.jQuery('#network').cytoscape('get');
      return graph?.nodes().length===expected.length &&
        graph.nodes().every(node=>expected.includes(node.data('name').toUpperCase()));
    },ids);
    await page.locator('[ng-click="toggleTableBrowser()"]').click();
    await page.getByText('Edge',{exact:true}).click();
    target = page.locator('#table-view');
    scope=page;
  }
  const cases=task.pairs.map(key=>{
    const {a,b}=task.reference[key];
    return {key,a,b,cy:[task.nodes[a].cy_id,task.nodes[b].cy_id].sort().join('|')};
  });
  const runInBrowser=async (first,second)=>{
    const {cases,isPanel,warmup}=second||first;
    const region=second?first:document.querySelector(isPanel?'#pair-result':'#table-view');
    const graph=isPanel?null:window.jQuery('#network').cytoscape('get');
    const key=(a,b)=>[a,b].sort().join('|');
    const edges=new Map(isPanel
      ? [...document.querySelectorAll('.edge[data-source][data-target]')].map(line=>
          [key(line.dataset.source,line.dataset.target),line])
      : graph.edges().map(edge=>[
          key(edge.source().data('name').toUpperCase(),edge.target().data('name').toUpperCase()),edge
        ]));
    async function measure(item) {
      const edge=edges.get(isPanel?key(item.a,item.b):item.cy);
      if(!edge)throw Error('Missing matched edge '+item.key);
      const previous=isPanel?region.querySelector('#pair-genes'):null;

      function read() {
        if(isPanel){
          const current=region.querySelector('#pair-genes');
          return current&&current!==previous ? current.textContent.split(/,\s*/).filter(Boolean) : null;
        }
        const pane=region.querySelector('.tab-pane.active');
        if(!pane)return null;
        const columns=[...pane.querySelectorAll('thead td')].map(td=>td.textContent.trim());
        const name=columns.indexOf('name'), genes=columns.indexOf('EnrichmentMap_Overlap_genes');
        const rows=pane.querySelectorAll('tbody tr');
        if(name<0||genes<0||rows.length!==1)return null;
        const row=rows[0];
        return row.cells[name].textContent.match(/[A-Z]+_\d+/g)?.sort().join('|')===item.cy
          ? JSON.parse(row.cells[genes].textContent) : null;
      }

      let observer,rejectMissing,finish;
      const ready=new Promise((resolve,reject)=>{finish=resolve;rejectMissing=reject;});
      let started;
      const check=()=>{
        const genes=read();
        if(genes){
          observer.disconnect();
          finish({genes,domMs:performance.now()-started});
        }
      };
      observer=new MutationObserver(check);
      observer.observe(region,{childList:true,subtree:true,characterData:true});
      const timeout=setTimeout(()=>{observer.disconnect();rejectMissing(Error('Answer did not render '+item.key));},5000);
      started=performance.now();
      if(isPanel)edge.dispatchEvent(new MouseEvent('click',{bubbles:true}));
      else {graph.edges(':selected').unselect();edge.select();}
      const actionMs=performance.now()-started;
      check();
      const answer=await ready;
      clearTimeout(timeout);
      const firstFrameMs=await new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now()-started)));
      const secondFrameMs=await new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now()-started)));
      return {key:item.key,...answer,actionMs,firstFrameMs,secondFrameMs};
    }
    if(warmup)await measure(cases.at(-1));
    const results=[];
    for(const item of cases)results.push(await measure(item));
    return results;
  };
  function verify({genes,...sample}) {
    assert.deepEqual([...new Set(genes)].sort(),[...task.reference[sample.key].genes].sort());
    return sample;
  }
  if(mode==='batch'){
    const start=performance.now();
    const observed=await scope.evaluate(runInBrowser,{cases,isPanel,warmup:true});
    const batchMs=performance.now()-start;
    return {batchMs,samples:observed.map(verify)};
  }
  const endpoint=mode==='direct'?scope:target;
  const samples=[];
  for(const item of cases){
    const start=performance.now();
    const [observed]=await endpoint.evaluate(runInBrowser,{cases:[item],isPanel});
    const automationMs=performance.now()-start;
    samples.push({...verify(observed),automationMs});
  }
  return samples;
}

(async ()=>{
  const browser=await chromium.launch({args:['--disable-background-networking']});
  try{
    const repeats=mode==='batch'?5:3;
    const result={mode,repeats,browser:browser.version(),cpu:require('node:os').cpus()[0]?.model,datasets:{}};
    for(const [name,task] of Object.entries(tasks)){
      const records={panel:[],cytoscape:[]};
      for(let repeat=0;repeat<repeats;repeat++){
        const order=(repeat+Object.keys(result.datasets).length)%2===0?['panel','cytoscape']:['cytoscape','panel'];
        for(const arm of order){
          const context=await browser.newContext({viewport:{width:1440,height:1000},serviceWorkers:'block'});
          let external=0;
          await context.route(/^https?:/,route=>{external++;return route.abort();});
          try{records[arm].push(await profile(await context.newPage(),name,task,arm));}
          finally{await context.close();}
          assert.equal(external,0);
          console.log(name,arm,repeat+1);
        }
      }
      result.datasets[name]=records;
      fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
    }
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
