const $ = id => document.getElementById(id);
const feed = $('feed');
let paused = false, retryTimer, retryDelay = 1500, switching = false;
let imageFailed = false, cameraOnline = false;
let captures = [], toastTimer;
function toast(message) {
  $('toast').textContent = message; $('toast').style.display = 'block';
  clearTimeout(toastTimer); toastTimer = setTimeout(() => $('toast').style.display = 'none', 3500);
}
function empty(title, message) {
  $('empty-title').textContent = title; $('empty-message').textContent = message;
  $('empty').hidden = false; feed.hidden = true;
}
function connect() {
  clearTimeout(retryTimer);
  if (paused) return;
  imageFailed = false;
  feed.src = '/stream?mode=' + $('quality').value + '&t=' + Date.now();
}
feed.onerror = () => {
  if (paused || switching) return;
  imageFailed = true;
  empty('A brief intermission', 'Camera offline or all six spots are full. Retrying automatically…');
  $('live-label').textContent = 'RECONNECTING';
  clearTimeout(retryTimer); retryTimer = setTimeout(connect, retryDelay);
  retryDelay = Math.min(retryDelay * 1.5, 10000);
};
// Multipart image loading events differ across browsers. Natural dimensions
// confirm receipt of actual image data, independently of camera status.
setInterval(() => {
  if (!paused && !switching && !imageFailed && cameraOnline && feed.naturalWidth > 0) {
    feed.hidden = false; $('empty').hidden = true;
    retryDelay = 1500;
  }
}, 500);
$('pause').onclick = () => {
  paused = !paused;
  $('pause').textContent = paused ? '▶' : 'Ⅱ';
  $('pause').setAttribute('aria-label', paused ? 'Resume stream' : 'Pause stream');
  $('pause').title = paused ? 'Resume stream' : 'Pause stream';
  if (paused) {
    clearTimeout(retryTimer); feed.removeAttribute('src');
    empty('Take your time.', 'Your stream is paused and your viewing spot has been released.');
    $('live-label').textContent = 'PAUSED';
  } else { empty('Back to the live view', 'Connecting to your camera…'); connect(); }
};
$('quality').onchange = () => {
  if (paused) return;
  switching = true; feed.removeAttribute('src');
  empty('Changing stream mode', 'Reconnecting with your new setting…');
  setTimeout(() => { switching = false; connect(); }, 600);
};
$('fullscreen').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if ($('player').requestFullscreen) await $('player').requestFullscreen();
    else toast('Fullscreen is unavailable in this browser. Rotate your phone for a wider view.');
  } catch { toast('Fullscreen is unavailable. Try rotating your device.'); }
};
document.addEventListener('fullscreenchange', () => {
  $('fullscreen').setAttribute('aria-label', document.fullscreenElement ? 'Exit fullscreen' : 'Enter fullscreen');
});
$('snapshot').onclick = async () => {
  const button = $('snapshot'); button.disabled = true;
  try {
    const response = await fetch('/snapshot', {cache:'no-store'});
    if (!response.ok) throw new Error();
    const url = URL.createObjectURL(await response.blob());
    const now = new Date();
    captures.unshift({url, time:now.toLocaleTimeString(), filename:'field-' + now.toISOString().replace(/[:.]/g,'-') + '.jpg'});
    if (captures.length > 12) URL.revokeObjectURL(captures.pop().url);
    $('captures').replaceChildren();
    for (const capture of captures) {
      const card = document.createElement('article'); card.className='capture-card';
      const img = document.createElement('img'); img.src=capture.url; img.alt='Camera snapshot at ' + capture.time;
      const row = document.createElement('div');
      const time = document.createElement('small'); time.textContent=capture.time;
      const link = document.createElement('a'); link.href=capture.url; link.download=capture.filename; link.textContent='Download ↓';
      row.append(time,link); card.append(img,row); $('captures').append(card);
    }
    $('capture-count').textContent=String(captures.length).padStart(2,'0');
    toast('Frame captured. Download it to keep it.');
  } catch { toast('Could not capture a frame. Check the camera connection.'); }
  finally { button.disabled=false; }
};
function updateClock() {
  const now=new Date();
  $('clock').textContent=now.toLocaleTimeString([], {hour12:false});
  $('date').textContent=now.toLocaleDateString([], {month:'short',day:'numeric',year:'numeric'}).toUpperCase() + ' · YOUR LOCAL TIME';
}
updateClock(); setInterval(updateClock,1000);
let polling=false;
async function status() {
  if (polling) return; polling=true;
  try {
    const response=await fetch('/status', {cache:'no-store',signal:AbortSignal.timeout(5000)});
    if (!response.ok) throw new Error();
    const s=await response.json();
    cameraOnline=s.online;
    $('fps').textContent=s.fps.toFixed(1);
    $('temperature').textContent=s.temperature === null ? 'Unavailable' : s.temperature + ' °C';
    $('uptime').textContent=Math.floor(s.uptime/3600)+'h '+Math.floor(s.uptime%3600/60)+'m';
    $('viewers').textContent=s.viewers;
    $('health-dot').classList.toggle('online',s.online);
    [...$('viewer-bars').children].forEach((bar,i) => bar.classList.toggle('active',i<s.viewers));
    $('connection').textContent=s.online ? 'Camera connected · Capture rate shown at right' : s.message;
    if (!paused) $('live-label').textContent=s.online && !feed.hidden ? 'LIVE' : 'CONNECTING';
    if (!s.online && !paused) {
      empty('Camera taking a break', s.message);
    }
  } catch {
    cameraOnline=false;
    $('connection').textContent='Server unreachable. Check your network or Tailscale.';
    $('health-dot').classList.remove('online');
    if (!paused) {
      $('live-label').textContent='OFFLINE';
      empty('Connection interrupted', 'Check your network or Tailscale. Reconnecting automatically…');
    }
  } finally {polling=false;}
}
connect(); status(); setInterval(status,2000);
window.addEventListener('pagehide', () => { feed.removeAttribute('src'); captures.forEach(c => URL.revokeObjectURL(c.url)); });
