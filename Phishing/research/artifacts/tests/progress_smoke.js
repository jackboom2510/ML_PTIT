// DOM/HTTP simulation; no live project or credentials required.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const plan = fs.readFileSync(path.join(__dirname, '../assets/progress-plan.js'), 'utf8');
const source = fs.readFileSync(path.join(__dirname, '../assets/progress.js'), 'utf8');
function makeApp(config, handler, storage = {}) {
  const nodes = new Map();
  const elem = id => {
    if (!nodes.has(id)) {
      const listeners = {};
      nodes.set(id, {id, hidden:false, disabled:false, value:'', textContent:'', innerHTML:'', style:{}, dataset:{}, open:false,
        classList:{toggle(){}}, addEventListener(type,cb){listeners[type]=cb;},
        fire(type, extra={}){return listeners[type]({preventDefault(){},currentTarget:this,...extra});},
        setAttribute(){}, focus(){}, showModal(){this.open=true;}, close(){this.open=false;}, reset(){},
        querySelector(){return {disabled:false};}
      });
    }
    return nodes.get(id);
  };
  elem('selected-workspace').hidden=true; // Match the HTML initial state.
  elem('task-form').elements=Object.fromEntries(['id','revision','title','description','assignee','status','priority','phase','due_date'].map(n=>[n,{value:''}]));
  const ctx={window:{ATLAS_PROGRESS_CONFIG:config, confirm:()=>true},document:{getElementById:elem,hidden:false},sessionStorage:{getItem:k=>storage[k]||null,setItem:(k,v)=>storage[k]=v,removeItem:k=>delete storage[k]},fetch:handler,setInterval(){},console};
  vm.runInNewContext(plan,ctx);
  vm.runInNewContext(source,ctx);
  return elem;
}
const ok = data => ({ok:true,status:200,text:async()=>JSON.stringify(data)});
(async()=>{
  let calls=[], fail=false;
  const handler=async(url,opts)=>{calls.push({url,opts});
    if(fail) throw Error('offline');
    if(url.includes('atlas_tasks') && opts.method==='GET') return ok([{id:'task',revision:1,title:'<script>bad</script>',description:'',assignee:'Thắng',status:'todo',priority:'high',phase:'Chung'}]);
    if(url.includes('atlas_tasks') && opts.method==='PATCH')return ok([]);
    return ok(null);
  };
  const demo=makeApp({},()=>{throw Error('Demo must not call network');});
  assert.equal(demo('new-task').disabled,true);
  assert.equal(demo('count-all').textContent,'—');
  assert.match(demo('task-area').innerHTML,/Chưa phân công/);
  assert.match(demo('filter-count').textContent,/66 \/ 66/);
  demo('member-filter').value='Tân'; demo('member-filter').fire('change');
  assert.match(demo('filter-count').textContent,/22 \/ 66/);
  assert.match(demo('task-area').innerHTML,/2-08/);
  assert.doesNotMatch(demo('task-area').innerHTML,/3-08/);
  demo('member-filter').value='Thái'; demo('member-filter').fire('change');
  assert.match(demo('task-area').innerHTML,/3-08/);
  assert.match(demo('task-area').innerHTML,/Conv1D/);
  assert.match(demo('task-area').innerHTML,/Đầu ra:/);
  assert.match(demo('task-area').innerHTML,/Phụ thuộc\/gate:/);
  assert.match(demo('filter-count').textContent,/kế hoạch/);
  assert.equal(demo('selected-workspace').hidden, true);
  demo('choose-thang').fire('click');
  assert.equal(demo('identity-gate').hidden, true);
  assert.equal(demo('selected-workspace').hidden, false);
  assert.equal(demo('selected-name').textContent, '@Thắng');
  demo('change-identity').fire('click');
  assert.equal(demo('identity-gate').hidden, false);
  assert.equal(demo('selected-workspace').hidden, true);
  demo('choose-tan').fire('click');
  assert.equal(demo('selected-name').textContent, '@Tân');
  assert.equal(demo('member-filter').value, 'Tân');
  assert.match(demo('filter-count').textContent,/22 \/ 66/);
  const persisted={};
  const first=makeApp({},()=>{throw Error('unexpected network');},persisted);
  first('choose-thai').fire('click');
  const restored=makeApp({},()=>{throw Error('unexpected network');},persisted);
  assert.equal(restored('selected-workspace').hidden, false);
  assert.equal(restored('selected-name').textContent, '@Thái');
  restored('change-identity').fire('click');
  assert.equal(Object.keys(persisted).length,0);
  const app=makeApp({url:'https://example.supabase.co/',publishableKey:'sb_publishable_test'},handler);
  await app('refresh').fire('click');
  assert.equal(calls.length,0);
  app('choose-thai').fire('click');
  await app('refresh').fire('click');
  assert.equal(app('member-filter').value, 'Thái');
  app('member-filter').value=''; app('member-filter').fire('change');
  assert.equal(app('count-all').textContent,1);
  assert.match(app('task-area').innerHTML,/&lt;script&gt;bad&lt;\/script&gt;/);
  assert.equal(app('new-task').disabled,false);
  assert.ok(calls.every(c=>!c.url.includes('/auth/')));
  assert.equal(calls[0].opts.headers.apikey,'sb_publishable_test');
  assert.equal(calls[0].opts.headers.Authorization,undefined);
  const fields=app('task-form').elements;
  for(const [k,v] of Object.entries({id:'task',revision:'1',title:'Test',status:'todo',priority:'medium',phase:'Chung'})) fields[k].value=v;
  await app('task-form').fire('submit');
  assert.match(app('form-error').textContent,/đã thay đổi/);
  assert.ok(calls.some(c=>c.url.includes('revision=eq.1')&&c.opts.method==='PATCH'));
  fail=true; await app('refresh').fire('click');
  assert.equal(app('new-task').disabled,true);
  assert.match(app('work-message').textContent,/có thể đã cũ/);
  fail=false; await app('refresh').fire('click');
  assert.equal(app('new-task').disabled,false);
  const legacy=makeApp({url:'https://example.supabase.co',publishableKey:'eyJabc.xyz'},handler);
  legacy('choose-thang').fire('click');
  await legacy('refresh').fire('click');
  assert.equal(calls.at(-1).opts.headers.Authorization,'Bearer eyJabc.xyz');
  console.log('progress smoke: public access, demo, escaping, conflict and offline recovery passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
