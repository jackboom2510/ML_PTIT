(() => {
  'use strict';
  const read = (key) => { try { return localStorage.getItem('research-atlas:' + key) === 'done'; } catch { return false; } };
  const write = (key, done) => { try { if (done) localStorage.setItem('research-atlas:' + key, 'done'); else localStorage.removeItem('research-atlas:' + key); } catch { /* HTML remains usable without storage. */ } };
  document.querySelectorAll('[data-progress]').forEach(el => {
    const done = read(el.dataset.progress);
    el.textContent = done ? 'ĐÃ ĐỌC ✓' : 'CHƯA ĐÁNH DẤU';
    el.classList.toggle('done', done);
  });
  document.querySelectorAll('[data-bookmark]').forEach(button => {
    let done = read(button.dataset.bookmark);
    const render = () => { button.setAttribute('aria-pressed', String(done)); button.innerHTML = done ? '★ <span>Đã đánh dấu đã đọc</span>' : '☆ <span>Đánh dấu đã đọc</span>'; };
    render();
    button.addEventListener('click', () => { done = !done; write(button.dataset.bookmark, done); render(); });
  });
  document.querySelectorAll('.chart').forEach(chart => {
    const rows = [...chart.querySelectorAll('[data-chart-bar]')];
    const result = chart.querySelector('[data-chart-result]');
    rows.forEach(row => row.addEventListener('click', () => {
      rows.forEach(item => item.setAttribute('aria-pressed', String(item === row)));
      result.textContent = `${row.dataset.label}: ${row.dataset.value}. Theo metric và thiết kế được ghi ở biểu đồ; không phải kết quả của nhóm.`;
    }));
  });
  const search = document.querySelector('#search');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const cards = [...document.querySelectorAll('[data-card]')];
  if (!search || !cards.length) return;
  let filter = 'all';
  const normalize = (s) => s.toLocaleLowerCase('vi').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
  const update = () => {
    const query = normalize(search.value.trim());
    let count = 0;
    cards.forEach(card => {
      const visible = (!query || normalize(card.dataset.search).includes(query)) && (filter === 'all' || normalize(card.dataset.model).includes(filter));
      card.hidden = !visible;
      if (visible) count++;
    });
    document.querySelector('#result-count').textContent = `HIỂN THỊ ${String(count).padStart(2,'0')} BÀI BÁO`;
    document.querySelector('#no-results').hidden = count !== 0;
  };
  search.addEventListener('input', update);
  filters.forEach(button => button.addEventListener('click', () => {
    filter = button.dataset.filter;
    filters.forEach(item => { const active = item === button; item.classList.toggle('active', active); item.setAttribute('aria-pressed', String(active)); });
    update();
  }));
})();
