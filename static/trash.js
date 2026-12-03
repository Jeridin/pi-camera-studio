(() => {
  const button = document.getElementById('trash-analyze');
  const status = document.getElementById('trash-status');
  const resultPanel = document.getElementById('trash-result');
  let current = null, frameJob = null, polling = false, starting = false, localError = null;
  function render(s) {
    current = s;
    const busy = s.state === 'running';
    button.disabled = busy || starting;
    button.textContent = busy ? 'Analyzing…' : 'Analyze frame ↗';
    status.classList.toggle('speech-error', s.state === 'error' || (s.state === 'idle' && !!localError));
    if (busy) status.textContent = 'Analyzing a captured frame on your Pi. This may take a few minutes. The live feed stays available.';
    else if (s.state === 'error') status.textContent = s.error;
    else if (s.state === 'done') status.textContent = `Analysis finished in ${s.elapsed} seconds · Shared with everyone watching`;
    else status.textContent = localError || 'Snapshot analysis · LFM2.5-VL-450M';
    resultPanel.hidden = s.state !== 'done' || !s.result;
    if (s.state === 'done' && s.result) {
      if (frameJob !== s.job) {
        document.getElementById('trash-image').src = '/trash/frame/' + s.job;
        frameJob = s.job;
      }
      const label = document.getElementById('trash-label');
      label.textContent = s.result.classification;
      label.dataset.label = s.result.classification;
      document.getElementById('trash-object').textContent = s.result.object;
      document.getElementById('trash-reason').textContent = s.result.reason;
      document.getElementById('trash-time').textContent = 'Captured ' + new Date(s.captured_at).toLocaleString();
    }
  }
  button.addEventListener('click', async () => {
    localError = null;
    starting = true; button.disabled = true; status.textContent = 'Capturing your frame…';
    try {
      const response = await fetch('/trash/analyze', {
        method:'POST', headers:{'Content-Type':'application/json'}, body:'{}',
        signal:AbortSignal.timeout(10000)
      });
      const data = await response.json();
      if (!response.ok && response.status !== 409) throw new Error(data.error || 'Could not start analysis.');
      starting = false; render(data);
    } catch (error) {
      status.textContent = error.name === 'TypeError' || error.name === 'TimeoutError'
        ? 'Connection interrupted. Checking for an existing analysis before trying again…'
        : error.message;
      status.classList.add('speech-error');
      localError = status.textContent;
    } finally { starting = false; button.disabled = current?.state === 'running'; }
  });
  async function poll() {
    if (polling || starting) return;
    polling = true;
    try {
      const response = await fetch('/trash/status', {cache:'no-store', signal:AbortSignal.timeout(5000)});
      if (!response.ok) throw new Error();
      render(await response.json());
    } catch {
      status.textContent = 'Cannot reach the dashboard. Reconnecting…';
      status.classList.add('speech-error');
    } finally { polling = false; }
  }
  document.getElementById('trash-read').addEventListener('click', () => {
    if (!current?.result) return;
    const input = document.getElementById('speak-text');
    if (input.readOnly) { status.textContent = 'Wait for your current speech message to finish.'; return; }
    const r = current.result;
    input.value = `${r.object}. Suggested classification: ${r.classification}. ${r.reason}`.slice(0,300);
    input.dispatchEvent(new Event('input', {bubbles:true}));
    document.getElementById('speak-form').requestSubmit();
  });
  poll(); setInterval(poll,2000);
})();
