/* Compare delivered artifacts on the frozen recipient tasks. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const [baseline, updated, output] = process.argv.slice(2);
const tasks = JSON.parse(fs.readFileSync(path.join(baseline, 'tasks.json')));
const clock = () => performance.now();
const tokens = text => text.split(/,\s*/).filter(Boolean);
const pairKey = (a, b) => [a,b].sort().join('|');
const raf = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
const measure = async fn => { const start=clock(); const value=await fn(); return {ms:clock()-start,value}; };

async function open(browser, file, run) {
  const context=await browser.newContext({viewport:{width:1440,height:1000},serviceWorkers:'block'});
  const external=[];
  await context.route(/^https?:/, route=>{external.push(route.request().url());return route.abort();});
  try {
    const page=await context.newPage();
    return {...await run(page,pathToFileURL(path.resolve(file)).href),external};
  } finally { await context.close(); }
}

function verify(actual, expected) {
  assert.deepEqual([...new Set(actual)].sort(), [...expected].sort());
}

async function project(browser, folder, name, task, isUpdated) {
  const file=path.join(folder,name,'index.html');
  return open(browser,file,async (page,url)=>{
    const frame=page.frameLocator('#map-frame');
    const svg=frame.locator('#network');
    const render=await measure(async ()=>{
      await page.goto(url,{waitUntil:'commit'});
      await svg.locator('.node-marker').first().waitFor({state:'attached'});
      return svg.evaluate(async el=>{
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
        return {nodes:el.querySelectorAll('.node-marker').length,links:el.querySelectorAll('.edge').length,
                svgGeneLabels:el.querySelectorAll('.edge-gene-label').length};
      });
    });
    assert.equal(render.value.nodes,Object.keys(task.nodes).length);
    assert.equal(render.value.links,task.project_edges.length);
    if(isUpdated)assert.equal(render.value.svgGeneLabels,0);
    const pairs=[];
    for(const key of task.pairs){
      const {a,b,genes}=task.reference[key];
      if(isUpdated){
        const line=svg.locator(`.edge[data-source="${a}"][data-target="${b}"],.edge[data-source="${b}"][data-target="${a}"]`);
        const result=await measure(async ()=>{
          await line.dispatchEvent('click',{bubbles:true});
          await svg.evaluate(raf);
          return tokens(await frame.locator('#pair-genes').textContent());
        });
        verify(result.value,genes);
        const names=await Promise.all(['#pair-first','#pair-second'].map(id=>frame.locator(id).inputValue()));
        // The reverse order forces a new lookup and verifies symmetric selection.
        await frame.locator('#pair-first').fill(names[1]);
        await frame.locator('#pair-second').fill(names[0]);
        await frame.locator('#pair-second').blur();
        const search=await measure(async ()=>{
          await frame.locator('#pair-find').click();
          await svg.evaluate(raf);
          assert.equal(await frame.locator('#pair-first').inputValue(), names[0]);
          return tokens(await frame.locator('#pair-genes').textContent());
        });
        verify(search.value,genes);
        pairs.push({key,ms:result.ms,searchSubmitMs:search.ms});
      } else {
        const result=await measure(async ()=>{
          await frame.locator('#reset').dispatchEvent('click');
          await svg.locator(`.label-group[data-id="${a}"]`).dispatchEvent('click',{bubbles:true});
          const row=frame.locator('#details tbody tr').filter({
            has:frame.getByRole('button',{name:task.nodes[b].label,exact:true})
          });
          await svg.evaluate(raf);
          return tokens(await row.locator('td').nth(1).textContent());
        });
        verify(result.value,genes);
        pairs.push({key,ms:result.ms});
      }
    }
    await frame.locator('#reset').dispatchEvent('click');
    const module=await measure(async ()=>{
      await svg.locator(`.module-label[data-module="${task.module.id}"]`).dispatchEvent('click',{bubbles:true});
      await svg.evaluate(raf);
      return frame.locator('#details tbody tr').evaluateAll(rows=>rows.map(row=>
        [row.dataset.source,row.dataset.target,row.cells[2].textContent]));
    });
    const moduleRows=new Map(module.value.map(([a,b,genes])=>[pairKey(a,b),tokens(genes)]));
    for(const key of task.module.edges)verify(moduleRows.get(key),task.reference[key].genes);
    let enabledModuleLabels;
    if(isUpdated){
      await frame.locator('#gene-label-toggle').dispatchEvent('click',{bubbles:true});
      await svg.evaluate(raf);
      const labelRows=await svg.locator('.edge-gene-label').evaluateAll(labels=>labels.map(label=>[
        label.dataset.source,label.dataset.target,[...label.querySelectorAll('tspan')].map(span=>span.textContent).join(' ')
      ]));
      const map=new Map(labelRows.map(([a,b,genes])=>[pairKey(a,b),tokens(genes)]));
      for(const key of task.module.edges)verify(map.get(key),task.reference[key].genes);
      enabledModuleLabels=map.size;
      await frame.locator('#gene-label-toggle').dispatchEvent('click',{bubbles:true});
      assert.equal(await svg.locator('.edge-gene-label').count(),0);
    }
    return {bytes:fs.statSync(file).size,render,pairs,moduleMs:module.ms,moduleLinks:task.module.edges.length,enabledModuleLabels};
  });
}

async function cytoscape(browser,name,task){
  const file=path.join(baseline,'cy-web/web_session/index.html');
  return open(browser,file,async (page,url)=>{
    const ids=Object.fromEntries(Object.values(task.nodes).map(n=>[n.cy_id,n.id]));
    const render=await measure(async ()=>{
      await page.goto(url,{waitUntil:'commit'});
      await page.locator('#network canvas').first().waitFor({state:'attached'});
      await page.locator('#network-selector').selectOption({label:name});
      await page.waitForFunction(ids=>{
        const cy=window.jQuery('#network').cytoscape('get');
        return cy?.nodes().length===Object.keys(ids).length &&
          cy.nodes().every(n=>Object.hasOwn(ids,n.data('name').toUpperCase()));
      },ids);
      await page.evaluate(raf);
      return page.evaluate(ids=>{
        const graph=window.jQuery('#network').cytoscape('get');
        return {nodes:graph.nodes().length,links:graph.edges().length,endpoints:graph.edges().map(e=>
          [e.source(),e.target()].map(n=>ids[n.data('name').toUpperCase()]).sort().join('|'))};
      },ids);
    });
    assert.equal(render.value.nodes,Object.keys(task.nodes).length);
    assert.deepEqual(render.value.endpoints.sort(),[...task.project_edges].sort());
    delete render.value.endpoints;
    const setup=await measure(async ()=>{
      await page.locator('[ng-click="toggleTableBrowser()"]').click();
      await page.getByText('Edge',{exact:true}).click();
    });
    const collect=async keys=>{
      const wanted=keys.map(k=>{
        const {a,b}=task.reference[k];
        return [task.nodes[a].cy_id,task.nodes[b].cy_id].sort().join('|');
      });
      await page.evaluate(wanted=>{
        const cy=window.jQuery('#network').cytoscape('get');
        const key=e=>[e.source(),e.target()].map(n=>n.data('name').toUpperCase()).sort().join('|');
        cy.edges(':selected').unselect();
        cy.edges().filter((_,e)=>wanted.includes(key(e))).select();
      },wanted);
      const handle=await page.waitForFunction(expected=>{
        const pane=document.querySelector('#table-view .tab-pane.active');
        if(!pane)return false;
        const headings=[...pane.querySelectorAll('thead td')].map(td=>td.textContent.trim());
        const name=headings.indexOf('name'), overlap=headings.indexOf('EnrichmentMap_Overlap_genes');
        if(name<0||overlap<0)return false;
        const rows=[...pane.querySelectorAll('tbody tr')];
        const results=rows.map(row=>[row.cells[name]?.textContent.match(/[A-Z]+_\d+/g)?.sort().join('|'),row.cells[overlap]?.textContent]);
        return results.length===expected.length && expected.every(key=>results.some(r=>r[0]===key)) ? results : false;
      },wanted);
      await page.evaluate(raf);
      const values=await handle.jsonValue();
      await handle.dispose();
      return new Map(values.map(([key,genes])=>[key.split('|').map(id=>ids[id]).sort().join('|'),JSON.parse(genes)]));
    };
    const pairs=[];
    for(const key of task.pairs){
      const result=await measure(()=>collect([key]));
      verify(result.value.get(key),task.reference[key].genes);
      pairs.push({key,ms:result.ms});
    }
    const module=await measure(()=>collect(task.module.edges));
    for(const key of task.module.edges)verify(module.value.get(key),task.reference[key].genes);
    return {render,setupMs:setup.ms,pairs,moduleMs:module.ms,moduleLinks:task.module.edges.length};
  });
}

(async ()=>{
  const browser=await chromium.launch({args:['--disable-background-networking']});
  try{
    const result={browser:browser.version(),platform:process.platform,architecture:process.arch,
                  cpu:require('node:os').cpus()[0]?.model,datasets:{}};
    const methods=[
      ['baseline',(name,task)=>project(browser,baseline,name,task,false)],
      ['updated',(name,task)=>project(browser,updated,name,task,true)],
      ['cytoscape',(name,task)=>cytoscape(browser,name,task)]
    ];
    for(const [name,task] of Object.entries(tasks)){
      const records=Object.fromEntries(methods.map(([key])=>[key,[]]));
      for(let repeat=0;repeat<3;repeat++){
        for(let i=0;i<methods.length;i++){
          const [key,run]=methods[(repeat+i)%methods.length];
          records[key].push(await run(name,task));
          console.log(name,key,repeat+1);
        }
      }
      result.datasets[name]=records;
      fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');
    }
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
