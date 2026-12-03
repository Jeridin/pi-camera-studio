(() => {
  const form = document.getElementById('speak-form');
  const input = document.getElementById('speak-text');
  const send = document.getElementById('speak-send');
  const status = document.getElementById('speak-status');
  const count = document.getElementById('speak-count');
  input.addEventListener('input', () => count.textContent = `${input.value.length} / 300`);
  let busy = false;
  const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (event.isComposing || busy || !input.value.trim()) return;
    busy = true; send.disabled = true; input.readOnly = true;
    send.textContent = 'Sending…';
    status.textContent = 'Sending your message to the Pi…';
    status.classList.remove('speech-error');
    let accepted = false;
    try {
      const response = await fetch('/speak', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({text: input.value}), signal: AbortSignal.timeout(10000)
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || 'Could not send speech.');
      accepted = true; send.textContent = 'Queued…';
      status.textContent = 'Queued for the Pi speaker…';
      const deadline = Date.now() + 780000;
      while (Date.now() < deadline) {
        await wait(700);
        const check = await fetch('/speech-status/' + data.job, {
          cache: 'no-store', signal: AbortSignal.timeout(10000)
        });
        const job = await check.json();
        if (!check.ok) throw new Error(job.error || 'Could not check playback.');
        status.textContent = job.message;
        send.textContent = job.state === 'speaking' ? 'Speaking…' : 'Queued…';
        if (job.state === 'error') throw new Error(job.message);
        if (job.state === 'done') {
          input.value = ''; count.textContent = '0 / 300';
          return;
        }
      }
      throw new Error('Playback status timed out. Check the speaker before sending again.');
    } catch (error) {
      status.classList.add('speech-error');
      status.textContent = error.name === 'TimeoutError' || error.name === 'TypeError'
        ? (accepted ? 'Message accepted, but connection lost. Check playback before sending again.'
                    : 'Connection lost. Check the speaker before trying again; delivery is uncertain.')
        : error.message;
    } finally {
      busy = false; send.disabled = false; input.readOnly = false;
      send.textContent = 'Speak ↗'; input.focus();
    }
  });
  input.addEventListener('keydown', event => {
    if (event.key === 'Enter' && event.isComposing) event.preventDefault();
  });
})();
