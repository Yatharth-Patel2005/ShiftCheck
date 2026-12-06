const get = id => document.getElementById(id);
const size = 20;
let rows = [];
let page = 0;

function render() {
  const threshold = Number(get('threshold').value) / 100;
  get('value').value = threshold.toFixed(2);
  get('threshold').setAttribute('aria-valuetext', threshold.toFixed(2));
  let caught = 0, missed = 0, falseAlarms = 0;
  const subset = rows.filter(row => {
    const alert = row[5] >= threshold, failed = row[6] === 1;
    if (alert && failed) caught++;
    if (!alert && failed) missed++;
    if (alert && !failed) falseAlarms++;
    return get('filter').value === 'all' || (get('filter').value === 'missed' ? !alert && failed : alert);
  });
  get('caught').textContent = caught;
  get('missed').textContent = missed;
  get('false').textContent = falseAlarms;
  get('summary').textContent = (caught + falseAlarms) + ' alerts across ' + rows.length.toLocaleString() + ' held-out readings · ' + (caught + missed) + ' recorded failures';
  const start = page * size;
  const visible = subset.slice(start, start + size);
  get('readings').replaceChildren(...visible.map(([id,type,rpm,torque,wear,score,failed]) => {
    const tr = document.createElement('tr');
    for (const value of [id,type,rpm,torque,wear,score.toFixed(3),score >= threshold ? 'Yes' : 'No',failed ? 'Yes' : 'No']) {
      tr.insertCell().textContent = value;
    }
    return tr;
  }));
  get('range').textContent = visible.length ? (start + 1) + '–' + (start + visible.length) + ' of ' + subset.length : 'No matching readings';
  get('prev').disabled = page === 0;
  get('next').disabled = start + size >= subset.length;
}
try {
  const response = await fetch('./readings.json');
  if (!response.ok) throw Error();
  const snapshot = await response.json();
  rows = snapshot.rows;
  get('quality').textContent = 'Average precision: ' + snapshot.averagePrecision.toFixed(3) + '. Failure prevalence baseline: ' + (rows.filter(r => r[6]).length / rows.length).toFixed(3) + '.';
  get('threshold').disabled = false;
  for (const [id,event] of [['threshold','input'],['filter','change']]) {
    get(id).addEventListener(event, () => { page = 0; render(); });
  }
  get('prev').onclick = () => { page--; render(); };
  get('next').onclick = () => { page++; render(); };
  render();
} catch {
  get('summary').textContent = 'Could not load scored readings. Reload to try again.';
}
