/* Verify the public Pages examples from a local directory or HTTPS. */
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const {fileURLToPath,pathToFileURL} = require('node:url');
const browsers = require('playwright');

const [browserName, base] = process.argv.slice(2);
const channels = {chrome: 'chrome', edge: 'msedge'};
const channel = channels[browserName];
const browserType = channel ? browsers.chromium : browsers[browserName];
const usesChromium = browserType === browsers.chromium;
const root = base.startsWith('https://') ? new URL(base.replace(/\/?$/, '/')) :
  pathToFileURL(path.resolve(base)+path.sep);
const expected = {
  caudate:{fdr:[31,80],context:[78,200]},
  reheat:{fdr:[0,0],context:[96,201]},
  proteomics:{fdr:[50,561],context:[133,837]}
};
const viewKeys = Object.keys(expected);
const digest = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const MAP_RENDER_TIMEOUT = 120_000;

async function waitForMap(page, dimensions){
  await page.waitForFunction(expected=>{
    const frame=document.querySelector('#map-frame');
    const svg=frame?.contentDocument?.querySelector('#network');
    if(!svg)return false;
    return svg.querySelectorAll('.node-marker').length===expected[0]
      &&svg.querySelectorAll('.edge').length===expected[1];
  },dimensions,{timeout:MAP_RENDER_TIMEOUT});
}

async function read(relative){
  const url=new URL(relative,root);
  if(url.protocol==='file:')return fs.readFile(fileURLToPath(url));
  const response=await fetch(url,{cache:'no-store'});
  assert.equal(response.status,200,url.href);
  return Buffer.from(await response.arrayBuffer());
}

async function verifyView(page, mode, graph, dimensions, name){
  assert.equal(await page.locator('#view-'+mode).getAttribute('aria-pressed'),'true');
  const frame=page.frameLocator('#map-frame');
  const svg=frame.locator('#network');
  await waitForMap(page,dimensions);
  const counts=await svg.evaluate(el=>[
    el.querySelectorAll('.node-marker').length,el.querySelectorAll('.edge').length
  ]);
  assert.deepEqual(counts,dimensions);
  assert.equal(await svg.locator('.edge-gene-label').count(),0);
  if(!graph.edges.length)return;
  const dropdown=frame.locator('#gene-label-bar #pair-dropdown');
  assert.equal(await dropdown.evaluate(el=>el.open),false);
  const width=await frame.locator('#network-viewport').evaluate(el=>el.clientWidth/el.parentElement.clientWidth);
  assert.ok(width>.98);
  if(name==='proteomics'&&mode==='fdr'){
    await frame.locator('svg[data-overview-paired="true"]').waitFor({state:'attached'});
    const overlaps=await svg.locator('.label-group[data-id] rect').evaluateAll(labels=>{
      const boxes=labels.map(label=>label.getBoundingClientRect());
      return boxes.some((a,i)=>boxes.slice(i+1).some(b=>
        a.left<b.right-.75&&a.right>b.left+.75&&a.top<b.bottom-.75&&a.bottom>b.top+.75));
    });
    assert.equal(overlaps,false);
  }
  const analysis=await frame.locator('#figure-data').evaluate(el=>JSON.parse(el.textContent));
  assert.equal(analysis.meta.membership.runs,500);
  assert.ok(analysis.nodes.every(node=>node.membership.assessed));
  assert.ok(analysis.edges.every(edge=>Number.isFinite(edge.coassignment)));
  await frame.locator('#membership-options > summary').click();
  await frame.locator('#membership-labels').check();
  await frame.locator('#membership-variability').check();
  await frame.locator('#membership-bridges').check();
  await frame.locator('#membership-details').check();
  const edge=graph.edges[0];
  const genes=edge.shared_gene_symbols.replaceAll(';',', ');
  const line=svg.locator('.edge[data-index="0"]');
  await line.dispatchEvent('click',{bubbles:true});
  const panel=frame.locator('#pair-genes');
  assert.equal(await panel.textContent(),genes);
  assert.equal(await dropdown.evaluate(el=>el.open),true);
  assert.equal(await frame.locator('#network-viewport').evaluate(el=>el.clientWidth/el.parentElement.clientWidth),width);
  const names=await Promise.all(['#pair-first','#pair-second'].map(id=>frame.locator(id).inputValue()));
  await frame.locator('#pair-first').fill(names[1]);
  await frame.locator('#pair-second').fill(names[0]);
  await frame.locator('#pair-second').blur();
  await frame.locator('#pair-find').click();
  assert.equal(await frame.locator('#pair-first').inputValue(),names[0]);
  assert.equal(await panel.textContent(),genes);
  await dropdown.locator('summary').press('Escape');
  assert.equal(await dropdown.evaluate(el=>el.open),false);
  await svg.locator(`.label-group[data-id="${edge.source}"]`).dispatchEvent('click',{bubbles:true});
  await frame.locator('#details tbody tr').first().waitFor();
  await frame.locator('#gene-label-toggle').click();
  const related=graph.edges.filter(e=>e.source===edge.source||e.target===edge.source);
  const visibleLabels=()=>svg.locator('.label-group[data-id]').evaluateAll(groups=>groups.filter(
    group=>getComputedStyle(group).visibility==='visible').map(group=>group.dataset.id).sort());
  const neighborhood=[...new Set(related.flatMap(e=>[e.source,e.target]))].sort();
  assert.deepEqual(await visibleLabels(),neighborhood);
  const aspect=await svg.locator('ellipse.connection-ring').evaluate(el=>
    Number(el.getAttribute('rx'))/Number(el.getAttribute('ry')));
  assert.ok(aspect>1.35,'Wide-screen pathway focus should use a wide ellipse');
  const score=frame.locator('#details .connection-scroll th.similarity-score');
  assert.equal(await score.textContent(),'Jaccard');
  assert.equal(await score.evaluate(el=>getComputedStyle(el).whiteSpace),'nowrap');
  await frame.locator('.membership-box').waitFor();
  assert.ok((await frame.locator('.membership-box').textContent()).includes('500 louvain runs'));
  await frame.locator('#membership-clear').click();
  assert.equal(await svg.locator('.edge-gene-label').count(),related.length);
  await frame.locator('#gene-label-toggle').click();
  assert.equal(await svg.locator('.edge-gene-label').count(),0);
  await frame.locator('#reset').click();
  assert.equal(await svg.evaluate(el=>el.classList.contains('has-selection')),false);
  const a=graph.nodes.find(n=>n.id===edge.source);
  await svg.locator(`.module-label[data-module="${a.module}"]`).dispatchEvent('click',{bubbles:true});
  await frame.locator('#details tbody tr').first().waitFor();
  assert.deepEqual(await visibleLabels(),graph.nodes.filter(n=>n.module===a.module).map(n=>n.id).sort());
  assert.equal(await score.evaluate(el=>getComputedStyle(el).whiteSpace),'nowrap');
  await frame.locator('#reset').click();
  assert.equal((await visibleLabels()).length,graph.nodes.length);

  if(usesChromium && (name!=='proteomics'||mode==='context')){
    const download=page.waitForEvent('download',{timeout:20000});
    await frame.locator('#download-view-pdf').click();
    const pdf=await download;
    const bytes=await fs.readFile(await pdf.path());
    assert.equal(bytes.subarray(0,5).toString(),'%PDF-');
    assert.ok(bytes.length>1000);
  }
}

(async ()=>{
  const home=(await read('index.html')).toString();
  for(const key of viewKeys)assert.ok(home.includes('href="'+key+'/"'));
  assert.ok(browserType, `Unknown browser: ${browserName}`);
  const browser=await browserType.launch(channel ? {channel} : {});
  console.log(browserName, browser.version(), process.platform, process.arch);
  try {
    for(const name of viewKeys){
      const manifest=JSON.parse(await read(name+'/provenance.json'));
      assert.ok(['development demo','release'].includes(manifest.build_channel));
      if(manifest.build_channel==='release')assert.equal(manifest.engine_version,manifest.release_tag.slice(1));
      else assert.match(manifest.source_revision,/^[a-f0-9]{40}$/);
      for(const [file,sha] of Object.entries(manifest.outputs)){
        assert.equal(digest(await read(name+'/'+file)),sha,file);
      }
      const map=JSON.parse(await read(name+'/map_data.json'));
      const context=await browser.newContext({viewport:{width:1440,height:1000},acceptDownloads:true,serviceWorkers:'block'});
      const errors=[],external=[];
      await context.route(/^https?:/, route=>{
        if(route.request().url().startsWith(root.href))return route.continue();
        external.push(route.request().url());return route.abort();
      });
      const page=await context.newPage();
      page.on('pageerror',error=>errors.push(String(error)));
      const extension=root.protocol==='file:'?'index.html':'';
      const initial=name==='proteomics'?'#context':'';
      await page.goto(new URL(name+'/'+extension+initial,root).href);
      if(name==='proteomics')assert.equal(await page.locator('#view-context').getAttribute('aria-pressed'),'true');
      const initialMode=await page.locator('#view-fdr').getAttribute('aria-pressed')==='true'?'fdr':'context';
      await verifyView(page,initialMode,map.views[initialMode],expected[name][initialMode],name);

      if(name==='proteomics'){
        await page.locator('#view-string').click();
        assert.equal(await page.locator('#view-string').getAttribute('aria-pressed'),'true');
        assert.equal(await page.locator('#map-frame').isVisible(),false);
        const stringFrame=page.locator('#string-frame');
        // Observe the srcdoc directly, as for the enrichment map. Firefox can
        // track the document in the DOM before Playwright tracks its frame.
        try{
          await page.waitForFunction(()=>{
            const svg=document.querySelector('#string-frame')?.contentDocument?.querySelector('svg');
            return svg?.querySelectorAll('circle').length===199
              && svg.querySelectorAll('line').length===398;
          },undefined,{timeout:MAP_RENDER_TIMEOUT});
        }catch(error){
          const state=await stringFrame.evaluate(frame=>({
            srcdoc:frame.hasAttribute('srcdoc'),
            readyState:frame.contentDocument?.readyState,
            nodes:frame.contentDocument?.querySelectorAll('svg circle').length,
            links:frame.contentDocument?.querySelectorAll('svg line').length,
          }));
          throw new Error(`STRING graph did not render: ${JSON.stringify(state)}; page errors: ${JSON.stringify(errors)}`,{cause:error});
        }
        await stringFrame.evaluate(frame=>{
          const marker=frame.contentDocument.querySelector('svg circle');
          marker.dispatchEvent(new MouseEvent('click',{bubbles:true}));
        });
        assert.equal(await stringFrame.evaluate(frame=>
          frame.contentDocument.querySelectorAll('svg circle.active').length),1);
        const proteins=stringFrame.contentFrame();
        for (const [id, filename, count] of [
          ['nodes-download', 'string-nodes.tsv', 407],
          ['edges-download', 'string-edges.tsv', 398],
        ]) {
          const [file] = await Promise.all([
            page.waitForEvent('download'),
            proteins.locator('#'+id).click(),
          ]);
          assert.equal(file.suggestedFilename(), filename);
          const contents = await fs.readFile(await file.path(), 'utf8');
          assert.equal(contents.trimEnd().split(/\r?\n/).length - 1, count);
        }
        await page.locator('#view-context').click();
        assert.equal(await page.locator('#string-associations').isVisible(),false);
        assert.equal(await page.locator('#map-frame').isVisible(),true);
      }else{
        await page.locator('#view-other').click();
        await page.locator('#other-pathways').waitFor();
        assert.equal(await page.locator('#other-pathways tbody tr').count(),name==='caudate'?14:0);
      }
      const otherMode=initialMode==='fdr'?'context':'fdr';
      const otherTab=page.locator('#view-'+otherMode);
      await otherTab.click();
      assert.equal(await otherTab.getAttribute('aria-pressed'),'true');
      await waitForMap(page,expected[name][otherMode]);

      // Firefox on Windows can lose the automation frame after srcdoc navigation
      // even when the browser itself has rendered the expected graph.
      if(map.views[otherMode].edges.length){
        const freshPage=await context.newPage();
        freshPage.on('pageerror',error=>errors.push(String(error)));
        try{
          const hash=otherMode==='context'?'#context':'';
          await freshPage.goto(new URL(name+'/'+extension+hash,root).href);
          await verifyView(freshPage,otherMode,map.views[otherMode],expected[name][otherMode],name);
        }finally{await freshPage.close();}
      }
      assert.deepEqual(errors,[]);
      assert.deepEqual(external,[]);
      console.log(browserName,root.href,name,'checksums, tabs, genes, focus, Reset and analyses passed');
      await context.close();
    }
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
