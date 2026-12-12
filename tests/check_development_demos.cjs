/* Verify the two public Pages examples from a local directory or HTTPS. */
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const {fileURLToPath,pathToFileURL} = require('node:url');
const browsers = require('playwright');

const [browserName, base] = process.argv.slice(2);
const root = base.startsWith('https://') ? new URL(base.replace(/\/?$/, '/')) :
  pathToFileURL(path.resolve(base)+path.sep);
const expected = {
  caudate:{fdr:[31,80],context:[78,200]},
  reheat:{fdr:[0,0],context:[96,201]}
};
const viewKeys = Object.keys(expected);
const digest = bytes => crypto.createHash('sha256').update(bytes).digest('hex');

async function read(relative){
  const url=new URL(relative,root);
  if(url.protocol==='file:')return fs.readFile(fileURLToPath(url));
  const response=await fetch(url,{cache:'no-store'});
  assert.equal(response.status,200,url.href);
  return Buffer.from(await response.arrayBuffer());
}

async function verifyView(page, mode, graph, dimensions){
  await page.locator('#view-'+mode).click();
  const frame=page.frameLocator('#map-frame');
  const svg=frame.locator('#network');
  await svg.waitFor({state:'attached'});
  const counts=await svg.evaluate(el=>[
    el.querySelectorAll('.node-marker').length,el.querySelectorAll('.edge').length
  ]);
  assert.deepEqual(counts,dimensions);
  assert.equal(await svg.locator('.edge-gene-label').count(),0);
  if(!graph.edges.length)return;
  const edge=graph.edges[0];
  const genes=edge.shared_gene_symbols.replaceAll(';',', ');
  const line=svg.locator('.edge[data-index="0"]');
  await line.dispatchEvent('click',{bubbles:true});
  const panel=frame.locator('#pair-genes');
  assert.equal(await panel.textContent(),genes);
  const names=await Promise.all(['#pair-first','#pair-second'].map(id=>frame.locator(id).inputValue()));
  await frame.locator('#pair-first').fill(names[1]);
  await frame.locator('#pair-second').fill(names[0]);
  await frame.locator('#pair-second').blur();
  await frame.locator('#pair-find').click();
  assert.equal(await frame.locator('#pair-first').inputValue(),names[0]);
  assert.equal(await panel.textContent(),genes);
  await svg.locator(`.label-group[data-id="${edge.source}"]`).dispatchEvent('click',{bubbles:true});
  await frame.locator('#details tbody tr').first().waitFor();
  await frame.locator('#gene-label-toggle').click();
  const related=graph.edges.filter(e=>e.source===edge.source||e.target===edge.source);
  assert.equal(await svg.locator('.edge-gene-label').count(),related.length);
  await frame.locator('#gene-label-toggle').click();
  assert.equal(await svg.locator('.edge-gene-label').count(),0);
  await frame.locator('#reset').click();
  assert.equal(await svg.evaluate(el=>el.classList.contains('has-selection')),false);
  const a=graph.nodes.find(n=>n.id===edge.source);
  await svg.locator(`.module-label[data-module="${a.module}"]`).dispatchEvent('click',{bubbles:true});
  await frame.locator('#details tbody tr').first().waitFor();
  await frame.locator('#reset').click();

  if(browserName==='chromium'){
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
  const browser=await browsers[browserName].launch();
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
      await page.goto(new URL(root.protocol==='file:'?name+'/index.html':name+'/',root).href);
      for(const [mode,count] of Object.entries(expected[name])){
        await verifyView(page,mode,map.views[mode],count);
      }
      await page.locator('#view-other').click();
      await page.locator('#other-pathways').waitFor();
      assert.equal(await page.locator('#other-pathways tbody tr').count(),name==='caudate'?14:0);
      assert.deepEqual(errors,[]);
      assert.deepEqual(external,[]);
      console.log(browserName,root.href,name,'checksums, tabs, genes, focuses and Reset passed');
      await context.close();
    }
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
