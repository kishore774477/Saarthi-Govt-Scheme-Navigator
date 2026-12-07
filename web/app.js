document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    if (btn.dataset.tab === 'coverage') loadSweep();
  });
});

function traceToHtml(node, depth = 0) {
  const pad = '  '.repeat(depth);
  const mark = node.passed ? '✓' : '✗';
  if (node.kind === 'leaf') {
    return `<li>${mark} ${node.field} ${node.op} ${JSON.stringify(node.value)} (actual: ${JSON.stringify(node.actual)})</li>`;
  }
  const label = node.kind.toUpperCase();
  const children = (node.children || []).map((c) => traceToHtml(c, depth + 1)).join('');
  return `<li>${mark} ${label}<ul>${children}</ul></li>`;
}

function formFields(form) {
  const data = {};
  const fd = new FormData(form);
  for (const el of form.elements) {
    if (!el.name) continue;
    if (el.type === 'checkbox') {
      data[el.name] = el.checked;
    } else if (el.type === 'number') {
      data[el.name] = parseFloat(el.value);
    } else {
      data[el.name] = el.value;
    }
  }
  return data;
}

async function checkEligibility(ev) {
  ev.preventDefault();
  const form = document.getElementById('profileForm');
  const payload = formFields(form);
  const r = await fetch('/api/evaluate', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
  });
  const data = await r.json();
  document.getElementById('adviceEn').textContent = data.advice.en;
  document.getElementById('adviceTa').textContent = data.advice.ta;

  const list = document.getElementById('resultsList');
  list.innerHTML = data.results.map((r, i) => `
    <div class="scheme ${r.eligible ? 'eligible' : 'ineligible'}">
      <div class="scheme-head" data-idx="${i}">
        <span>${r.name_en} <span class="level-tag">${r.level}</span></span>
        <span class="badge">${r.eligible ? 'ELIGIBLE' : 'NOT ELIGIBLE'}</span>
      </div>
      <div class="scheme-body" id="body-${i}">
        <p>${r.benefit_en}<br><span style="color:#8a96a3">${r.benefit_ta}</span></p>
        ${r.eligible ? '' : `<p><strong>Why not / what would need to change:</strong></p><ul>${
          r.counterfactual_en.map((l, j) => `<li>${l}<br><span style="color:#8a96a3">${r.counterfactual_ta[j]}</span></li>`).join('')
        }</ul>`}
        <p><strong>Documents needed:</strong> ${r.documents_en.join(', ')}</p>
        <p><strong>Rule trace:</strong></p>
        <ul>${traceToHtml(r.trace)}</ul>
      </div>
    </div>`).join('');

  list.querySelectorAll('.scheme-head').forEach((head) => {
    head.addEventListener('click', () => {
      document.getElementById(`body-${head.dataset.idx}`).classList.toggle('open');
    });
  });
}

async function loadSweep() {
  const r = await fetch('/api/sweep');
  const data = await r.json();
  const rows = Object.entries(data.match_rate_by_scheme_pct).map(([k, v]) => `<tr><td>${k}</td><td>${v}%</td></tr>`).join('');
  document.getElementById('sweepOut').innerHTML = `
    <div class="metric-row">
      <div class="metric"><div class="v">${data.n_profiles}</div><div class="k">synthetic profiles</div></div>
      <div class="metric"><div class="v">${data.pct_matching_at_least_one}%</div><div class="k">match ≥1 scheme</div></div>
      <div class="metric"><div class="v">${data.avg_schemes_matched}</div><div class="k">avg schemes matched</div></div>
      <div class="metric"><div class="v">${data.pct_matching_zero_schemes}%</div><div class="k">match zero schemes</div></div>
    </div>
    <table><thead><tr><th>Scheme</th><th>Match rate</th></tr></thead><tbody>${rows}</tbody></table>
  `;
}

document.getElementById('profileForm').addEventListener('submit', checkEligibility);
checkEligibility({ preventDefault: () => {} });
