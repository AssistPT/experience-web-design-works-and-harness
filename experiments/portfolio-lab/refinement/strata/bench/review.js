const element = id => document.getElementById(id);
const frame = element('frame');
const split = element('split');
const rail = element('rail');
const message = element('status');
const profileQuery = matchMedia('(max-width:700px)');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const images = import.meta.glob([
  '../preproduction/frames/{umbral,veta}-{mobile,desktop}.png',
  '../dcc/umbral-veta-r1.5/renders/{umbral-beauty-1080p,veta-beauty-1080p,umbral-mobile,veta-mobile,web-p000,web-p100,web-veta-mobile,web-umbral-mobile,umbral-mobile-r14}.png',
  '../dcc/umbral-veta-r1.4/renders/{umbral-beauty-1080p,veta-beauty-1080p,veta-mobile,web-p000,web-p100,web-veta-mobile,web-umbral-mobile}.png'
], { eager:true, import:'default', query:'?url' });

let profile = profileQuery.matches ? 'mobile' : 'desktop';
let shot = 'veta';
let mode = 'concept';
let progress = 1;
let player;
let loading;
let animation;
let direction = 0;

function pause() {
  cancelAnimationFrame(animation);
  direction = 0;
}

function render(value) {
  progress = Math.max(0, Math.min(1, value));
  rail.value = Math.round(progress * 1000);
  element('progress').value = Math.round(progress * 100) + '%';
  if (mode === 'live' && player) {
    const calls = player.draw(profile, progress);
    message.textContent = 'WebGL2 · ' + calls + ' llamadas de dibujo · ' +
      (profile === 'mobile' ? '9:16' : '16:9');
    element('umbral').setAttribute('aria-pressed', progress === 0);
    element('veta').setAttribute('aria-pressed', progress === 1);
  }
}

function play(sign) {
  pause();
  if (reduced.matches) {
    render(sign > 0 ? 1 : 0);
    return;
  }
  if (progress === (sign > 0 ? 1 : 0)) render(sign > 0 ? 0 : 1);
  direction = sign;
  let last = performance.now();
  function tick(time) {
    const delta = Math.min(100, Math.max(0, time - last));
    last = time;
    render(progress + direction * delta / 6500);
    if (progress > 0 && progress < 1 || !delta) animation = requestAnimationFrame(tick);
    else pause();
  }
  animation = requestAnimationFrame(tick);
}

function showImage(side, link, label, path) {
  const image = element(side);
  image.src = images[path];
  image.alt = label + ' · ' + shot;
  element(link).textContent = label + ' ↗';
  element(link).href = image.src;
}

async function refresh() {
  pause();
  const live = mode === 'live';
  const mobile = profile === 'mobile';
  frame.classList.toggle('portrait', mobile);
  for (const id of ['umbral','veta','desktop','mobile','concept','parity','before','web','live']) {
    element(id).setAttribute('aria-pressed', [profile, shot, mode].includes(id));
  }
  for (const item of frame.children) item.hidden = item.tagName === 'CANVAS' ? !live : live;
  document.querySelector('.legends').hidden = live;
  element('transport').hidden = !live;
  if (live) {
    message.textContent = 'Cargando escena…';
    try {
      loading ??= import('./review-live.js').then(module => module.createPlayer(frame));
      player = await loading;
      player.canvas.hidden = mode !== 'live';
      if (mode === 'live') render(progress);
    } catch {
      loading = null;
      if (mode === 'live') {
        mode = 'parity';
        refresh();
        message.textContent = 'WebGL2 no disponible. Mostrando las capturas guardadas.';
      }
    }
    return;
  }
  const current = '../dcc/umbral-veta-r1.5/renders/';
  const previous = '../dcc/umbral-veta-r1.4/renders/';
  const web = mobile ? 'web-' + shot + '-mobile.png' : shot === 'veta' ? 'web-p100.png' : 'web-p000.png';
  const cycles = shot + (mobile ? '-mobile.png' : '-beauty-1080p.png');
  const rebuilt = mobile && shot === 'umbral';
  const views = {
    concept: ['Concepto', '../preproduction/frames/' + shot + '-' + profile + '.png', 'Cycles R1.5', current + cycles],
    parity: ['Cycles R1.5', current + cycles, 'WebGL2 R1.5', current + web],
    before: ['Cycles R1.4', rebuilt ? current + 'umbral-mobile-r14.png' : previous + cycles, 'Cycles R1.5', current + cycles],
    web: ['WebGL2 R1.4', previous + web, 'WebGL2 R1.5', current + web]
  };
  const [first, left, second, right] = views[mode];
  showImage('left', 'first', first, left);
  showImage('right', 'second', second, right);
  message.textContent = rebuilt && mode === 'before'
    ? 'Umbral móvil R1.4 se renderizó de nuevo desde el maestro original.'
    : 'Deslizá la división o usá las flechas para comparar.';
}
for (const id of ['desktop','mobile']) element(id).onclick = () => {
  profile = id;
  refresh();
};
for (const id of ['umbral','veta']) element(id).onclick = () => {
  shot = id;
  progress = id === 'veta' ? 1 : 0;
  refresh();
};
for (const id of ['concept','parity','before','web','live']) element(id).onclick = () => {
  if (mode === 'live') shot = progress < .5 ? 'umbral' : 'veta';
  mode = id;
  refresh();
};
split.oninput = () => frame.style.setProperty('--split', split.value + '%');
rail.oninput = () => {
  pause();
  render(Number(rail.value) / 1000);
};
element('pause').onclick = pause;
element('back').onclick = () => play(-1);
element('forward').onclick = () => play(1);
document.addEventListener('visibilitychange', pause);
reduced.addEventListener('change', pause);
new ResizeObserver(() => {
  if (mode === 'live' && player) render(progress);
}).observe(frame);
refresh();
