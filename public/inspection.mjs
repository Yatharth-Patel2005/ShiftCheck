const byId = id => document.getElementById(id);
const fieldInfo = [
  ['Spindle speed', 'rpm', 'How fast the spindle rotates.'],
  ['Torque', 'Nm', 'The turning force on the spindle.'],
  ['Tool wear', 'min', 'How long the cutting tool has been used.'],
  ['Temperature rise', '°C', 'Process temperature minus air temperature.']
];
const fields = [];
const form = byId('check');
const result = byId('result-heading');
try {
  const response = await fetch('./inspection.json');
  if (!response.ok) throw Error();
  const model = await response.json();
  model.ranges.forEach(([min,max],i) => {
    const [name,unit,help] = fieldInfo[i];
    const wrapper = document.createElement('div');
    const label = document.createElement('label');
    const input = document.createElement('input');
    const hint = document.createElement('small');
    Object.assign(input,{id:'field-'+i,type:'number',min,max,step:i===0||i===2?'1':'0.1',required:true});
    label.htmlFor = input.id;
    label.textContent = name + ' (' + unit + ')';
    hint.id = 'hint-'+i;
    hint.textContent = help + ' Range: ' + min + '–' + max + '.';
    input.setAttribute('aria-describedby',hint.id);
    fields.push(input);
    wrapper.append(label,input,hint);
    byId('inputs').append(wrapper);
  });
  function predict() {
    const values = fields.map(f=>f.valueAsNumber);
    const steps = [];
    let node = model.nodes[0];
    while ('field' in node) {
      const i = node.field;
      const left = Math.fround(values[i]) <= node.limit;
      const item = document.createElement('li');
      item.textContent = fieldInfo[i][0] + ' was ' + values[i] + ' ' + fieldInfo[i][1] +
        (left ? ', at or below ' : ', above ') + 'the model split near ' + Number(node.limit.toFixed(2)) + ' ' + fieldInfo[i][1] + '.';
      steps.push(item);
      node = model.nodes[left ? node.left : node.right];
    }
    const rate = node.fail / node.n;
    const alert = rate >= model.cutoff;
    result.closest('section').classList.toggle('flag',alert);
    result.textContent = alert ? 'Flagged for inspection' : 'Below the alert threshold';
    byId('message').textContent = alert ? 'These readings match a pattern often seen with failures. In this simulation, this machine would enter the inspection queue.' : 'This reading would stay off the inspection queue. A machine can still fail below the alert threshold.';
    byId('evidence').textContent = node.fail + ' of ' + node.n + ' similar training readings recorded a failure (' + (100*rate).toFixed(1) + '%).';
    byId('path').replaceChildren(...steps);
    byId('path-box').hidden = false;
  }
  function example(index) {
    fields.forEach((f,i)=>{ f.value = model.examples[index][i]; });
    predict();
  }
  for (const [i,id] of ['routine','load'].entries()) {
    byId(id).disabled = false;
    byId(id).onclick = () => example(i);
  }
  form.addEventListener('input',()=>{
    result.textContent = 'Reading changed';
    result.closest('section').classList.remove('flag');
    byId('message').textContent = 'Select Check condition to evaluate your new readings.';
    byId('evidence').textContent = '';
    byId('path-box').hidden = true;
  });
  form.onsubmit = event => {event.preventDefault();predict();};
  byId('submit').disabled = false;
  byId('validation').textContent = 'On '+model.tested.toLocaleString()+' held-out readings, this check flagged '+model.caught+' of '+model.failures+' failures, missed '+(model.failures-model.caught)+', and raised '+model.falseAlerts+' false alarms.';
  example(0);
} catch {
  result.textContent = 'Machine check unavailable';
  byId('message').textContent = 'Reload the page to try loading the model again.';
}
