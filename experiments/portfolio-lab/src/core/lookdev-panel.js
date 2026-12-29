import { Pane } from 'tweakpane';

export function createLookdevPanel({ title = 'Lookdev', params, bindings = [], onReset, theme = 'dark' }) {
  const wrap = document.createElement('div');
  wrap.className = 'lookdev-wrap';

  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = `lookdev-toggle theme-${theme}`;
  toggle.textContent = 'Lookdev [P]';
  toggle.setAttribute('aria-expanded', 'false');

  const body = document.createElement('div');
  body.className = 'lookdev-body';
  body.hidden = true;

  wrap.appendChild(toggle);
  wrap.appendChild(body);
  document.body.appendChild(wrap);

  const pane = new Pane({ title, container: body, expanded: true });

  for (const b of bindings) {
    const opts = {};
    if (b.min !== undefined) opts.min = b.min;
    if (b.max !== undefined) opts.max = b.max;
    if (b.step !== undefined) opts.step = b.step;
    if (b.label !== undefined) opts.label = b.label;
    if (b.options !== undefined) opts.options = b.options;
    const input = pane.addBinding(params, b.key, opts);
    if (typeof b.onChange === 'function') {
      input.on('change', (ev) => b.onChange(ev.value));
    }
  }

  pane.addBlade({ view: 'separator' });

  const exportBtn = pane.addButton({ title: 'Export JSON' });
  exportBtn.on('click', () => {
    const json = JSON.stringify(params, null, 2);
    console.log(`[Lookdev ${title}]`, json);
    navigator.clipboard?.writeText?.(json).catch(() => {});
    toggle.textContent = 'Copied JSON ✓';
    setTimeout(() => {
      toggle.textContent = 'Lookdev [P]';
    }, 1200);
  });

  if (typeof onReset === 'function') {
    const resetBtn = pane.addButton({ title: 'Reset Params' });
    resetBtn.on('click', () => {
      onReset();
      pane.refresh();
    });
  }

  const setOpen = (open) => {
    body.hidden = !open;
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  };

  toggle.addEventListener('click', () => setOpen(body.hidden));

  const onKeyDown = (e) => {
    if (e.key.toLowerCase() === 'p' && !e.metaKey && !e.ctrlKey && !e.altKey) {
      const tag = document.activeElement?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;
      setOpen(body.hidden);
    }
  };
  window.addEventListener('keydown', onKeyDown);

  return {
    pane,
    setOpen,
    dispose: () => {
      window.removeEventListener('keydown', onKeyDown);
      pane.dispose();
      wrap.remove();
    }
  };
}
