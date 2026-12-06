(() => {
  'use strict';
  const config = window.ATLAS_PROGRESS_CONFIG || {};
  const root = typeof config.url === 'string' ? config.url.replace(/\/$/, '') : '';
  const key = config.publishableKey || '';
  const configured = /^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(root) && /^(sb_publishable_[A-Za-z0-9_-]+|eyJ[A-Za-z0-9_.-]+)$/.test(key);
  const $ = id => document.getElementById(id);
  const labels = { todo: 'Cần làm', doing: 'Đang làm', review: 'Chờ review', done: 'Hoàn thành' };
  const priorities = { low: 'Thấp', medium: 'Trung bình', high: 'Cao' };
  const sample = window.ATLAS_PROGRESS_PLAN || [];
  const state = {tasks: [], view:'list', ready:false, demo:!configured};
  let loadQueue = Promise.resolve();
  let selected = '';
  const identityKey = 'atlas-progress-avatar';
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const message = (text, error=false) => { $('work-message').textContent=text; $('work-message').classList.toggle('work-error',error); };
  const sync = (text, ok=false) => { $('sync-state').innerHTML = '<span></span> '+esc(text); $('sync-state').classList.toggle('is-online',ok); };
  async function request(path, {method='GET',body,prefer}={}) {
    const headers = {apikey:key};
    // Legacy anon keys are JWTs. New publishable keys must not be sent as bearer JWTs.
    if (key.startsWith('eyJ')) headers.Authorization='Bearer '+key;
    if (body !== undefined) headers['Content-Type']='application/json';
    if (prefer) headers.Prefer=prefer;
    const res = await fetch(root+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body)});
    const raw = await res.text(); let data=null;
    try {data=raw?JSON.parse(raw):null;} catch {data=null;}
    if (!res.ok) { const error=new Error(data?.message || 'Không thể kết nối tới dịch vụ.'); error.status=res.status; throw error; }
    return data;
  }
  function load() {
    // Serialize reads, including reads following writes, so stale responses cannot
    // overwrite newer results from this tab.
    loadQueue=loadQueue.catch(()=>{}).then(async()=>{
      if (!configured || !selected) return;
      try {
        const tasks=await request('/rest/v1/atlas_tasks?select=*&order=created_at.asc');
        if (!Array.isArray(tasks)) throw new Error('Phản hồi dữ liệu không hợp lệ.');
        state.ready=true; state.tasks=tasks; state.demo=false;
        updateControls(); sync('Đã kết nối · cập nhật mỗi 30 giây',true); message('Bảng công khai: mọi người có thể xem, tạo, sửa và xóa công việc.'); render();
      } catch (err) {
        state.ready=false; updateControls(); render();
        sync('Không thể đồng bộ'); message('Chưa tải được dữ liệu; các dữ liệu còn hiện có thể đã cũ. '+err.message,true);
      }
    });
    return loadQueue;
  }
  function updateControls() {
    $('setup-notice').hidden=configured;
    $('new-task').disabled=!state.ready;
    $('refresh').disabled=!configured;
  }
  const normalize = s => String(s||'').toLocaleLowerCase('vi').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d');
  function render() {
    const tasks=state.tasks;
    if(state.demo || !state.ready) {
      for (const id of ['count-all','count-doing','count-done','percent']) $(id).textContent='—';
      $('progress-bar').style.width='0%';
    } else {
      const done=tasks.filter(t=>t.status==='done').length;
      $('count-all').textContent=tasks.length;
      $('count-doing').textContent=tasks.filter(t=>t.status==='doing').length;
      $('count-done').textContent=done;
      const percent=tasks.length?Math.round(done/tasks.length*100):0;
      $('percent').textContent=percent+'%'; $('progress-bar').style.width=percent+'%';
    }
    const query=normalize($('task-search').value.trim()), member=$('member-filter').value;
    const filtered=tasks.filter(t => (!query || normalize([t.title,t.description,t.phase,t.assignee].join(' ')).includes(query)) && (!member || (member==='unassigned' ? !t.assignee : t.assignee===member)));
    $('filter-count').textContent=`${filtered.length} / ${tasks.length} công việc${state.demo?' kế hoạch':''}`;
    const card=t=>`<article class="task-card"><div class="task-card-top"><span class="task-phase">${esc(t.phase)}</span><span class="priority priority-${esc(t.priority)}">${esc(priorities[t.priority]||t.priority)}</span></div><h4>${esc(t.title)}</h4><p class="task-description">${esc(t.description||'Chưa có mô tả.')}</p><div class="task-card-bottom"><span class="task-owner">${t.assignee?'<span class="avatar avatar-mini '+({'Thắng':'av-a','Tân':'av-b','Thái':'av-c'}[t.assignee]||'')+'">T</span> @'+esc(t.assignee):'<span class="avatar avatar-mini av-empty">?</span> Chưa phân công'}</span><span class="task-date">${t.due_date?'◷ '+esc(t.due_date):'Chưa có hạn'}</span></div>${state.ready?`<button class="task-edit" type="button" data-edit="${esc(t.id)}" aria-label="Chỉnh sửa ${esc(t.title)}">Chỉnh sửa ↗</button>`:''}</article>`;
    if (state.view==='board') {
      $('task-area').className='task-board';
      $('task-area').innerHTML=Object.entries(labels).map(([key,title])=>{ const group=filtered.filter(t=>t.status===key);return `<section class="task-column"><div class="column-heading"><div><span class="column-dot dot-${key}"></span><h3>${title}</h3><span class="column-count">${group.length}</span></div></div><div class="column-items">${group.map(card).join('')||'<p class="column-empty">Chưa có công việc</p>'}</div></section>`;}).join('');
    } else {
      $('task-area').className='task-list';
      $('task-area').innerHTML=filtered.length?filtered.map(t=>`<div class="task-list-row"><div><strong>${esc(t.title)}</strong><small>${esc(t.phase)}</small><p class="task-description">${esc(t.description||'Chưa có mô tả.')}</p></div><span class="status-label dot-${esc(t.status)}">${esc(labels[t.status]||t.status)}</span><span>${t.assignee?'@'+esc(t.assignee):'Chưa phân công'}</span><span>${t.due_date?esc(t.due_date):'Chưa có hạn'}</span>${state.ready?`<button class="work-quiet" type="button" data-edit="${esc(t.id)}">Sửa</button>`:''}</div>`).join(''):'<p class="column-empty">Không có công việc phù hợp.</p>';
    }
  }
  function openTask(task) {
    const form=$('task-form'); form.reset(); $('form-error').textContent='';
    for(const name of ['id','revision','title','description','assignee','status','priority','phase','due_date']) if (task && form.elements[name]) form.elements[name].value=task[name]??'';
    $('dialog-title').textContent=task?'Chỉnh sửa công việc':'Công việc mới'; $('delete-task').hidden=!task;
    $('task-dialog').showModal();
  }
  function fail(err) { $('form-error').textContent=err.message; }
  $('view-board').addEventListener('click',()=>{state.view='board';$('view-board').setAttribute('aria-pressed','true');$('view-list').setAttribute('aria-pressed','false');render();});
  $('view-list').addEventListener('click',()=>{state.view='list';$('view-list').setAttribute('aria-pressed','true');$('view-board').setAttribute('aria-pressed','false');render();});
  $('task-search').addEventListener('input',render); $('member-filter').addEventListener('change',render);
  $('task-area').addEventListener('click',event=>{ const button=event.target.closest('[data-edit]'); if(button&&state.ready){ const task=state.tasks.find(t=>t.id===button.dataset.edit); if(task)openTask(task); } });
  $('new-task').addEventListener('click',()=>{if(state.ready)openTask();});
  $('refresh').addEventListener('click',load);
  $('close-dialog').addEventListener('click',()=>$('task-dialog').close());
  $('cancel-dialog').addEventListener('click',()=>$('task-dialog').close());
  $('task-form').addEventListener('submit',async event=>{
    event.preventDefault(); const form=event.currentTarget; const submit=form.querySelector('[type=submit]'); submit.disabled=true; $('form-error').textContent='';
    try {
      const id=form.elements.id.value, revision=form.elements.revision.value;
      const task={title:form.elements.title.value.trim(), description:form.elements.description.value.trim(), assignee:form.elements.assignee.value||null,status:form.elements.status.value,priority:form.elements.priority.value,phase:form.elements.phase.value.trim(),due_date:form.elements.due_date.value||null};
      if(!task.title || !task.phase) throw new Error('Tên công việc và giai đoạn không được để trống.');
      const path=id?'/rest/v1/atlas_tasks?id=eq.'+encodeURIComponent(id)+'&revision=eq.'+encodeURIComponent(revision):'/rest/v1/atlas_tasks';
      const result=await request(path,{method:id?'PATCH':'POST',body:task,prefer:'return=representation'});
      if(!Array.isArray(result)||result.length!==1) throw new Error('Công việc đã thay đổi hoặc bị xóa. Hãy đóng cửa sổ, làm mới và thử lại.');
      $('task-dialog').close(); await load();
    } catch(err) {fail(err);} finally {submit.disabled=false;}
  });
  $('delete-task').addEventListener('click',async()=>{
    const form=$('task-form'); if(!window.confirm('Xóa công việc này cho toàn nhóm? Không thể hoàn tác.'))return;
    $('delete-task').disabled=true;
    try {const result=await request('/rest/v1/atlas_tasks?id=eq.'+encodeURIComponent(form.elements.id.value)+'&revision=eq.'+encodeURIComponent(form.elements.revision.value),{method:'DELETE',prefer:'return=representation'});if(!Array.isArray(result)||result.length!==1)throw new Error('Công việc đã thay đổi hoặc bị xóa. Hãy làm mới trước khi thử lại.');$('task-dialog').close();await load();}catch(err){fail(err);}finally{$('delete-task').disabled=false;}
  });
  function selectIdentity(name) {
    selected=name;
    // On entry, show the selected member's work first; TV1 remains unassigned.
    $('member-filter').value = name === 'Tân' || name === 'Thái' ? name : '';
    render();
    try { sessionStorage.setItem(identityKey,name); } catch {}
    $('selected-name').textContent='@'+name;
    $('identity-gate').hidden=true;
    $('selected-workspace').hidden=false;
    if(configured) load();
  }
  for(const [id,name] of [['choose-thang','Thắng'],['choose-tan','Tân'],['choose-thai','Thái']]) {
    $(id).addEventListener('click',()=>selectIdentity(name));
  }
  $('change-identity').addEventListener('click',()=>{
    selected='';
    try { sessionStorage.removeItem(identityKey); } catch {}
    $('selected-workspace').hidden=true; $('identity-gate').hidden=false;
    $('choose-tan').focus();
  });
  updateControls();
  if(!configured) {state.tasks=sample;sync('Chưa kết nối · chỉ xem kế hoạch');message(sample.length ? 'Bản kế hoạch từ bảng phân công; trạng thái và timeline chưa xác minh, chưa đồng bộ.' : 'Không tải được danh sách kế hoạch. Hãy làm mới trang hoặc kiểm tra tệp progress-plan.js.', !sample.length);render();}
  else {sync('Chưa kết nối');message('Chọn avatar để tải bảng công khai.');render();}
  let saved=''; try { saved=sessionStorage.getItem(identityKey) || ''; } catch {}
  if(['Thắng','Tân','Thái'].includes(saved)) selectIdentity(saved);
  setInterval(()=>{if(configured && selected && !document.hidden && !$('task-dialog').open)load();},30000);
})();
