export function createProceduralAudio() {
  let ctx = null;
  let osc = null;
  let gain = null;
  let filter = null;
  let enabled = false;

  const ensure = () => {
    if (ctx) return;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    ctx = new AudioCtx();
    osc = ctx.createOscillator();
    osc.type = 'triangle';
    osc.frequency.value = 110;
    filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 320;
    gain = ctx.createGain();
    gain.gain.value = 0.0;
    osc.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
  };

  const setEnabled = async (next) => {
    enabled = Boolean(next);
    if (enabled) {
      ensure();
      if (ctx?.state === 'suspended') await ctx.resume();
      if (gain && ctx) gain.gain.setTargetAtTime(0.035, ctx.currentTime, 0.08);
    } else if (gain && ctx) {
      gain.gain.setTargetAtTime(0.0, ctx.currentTime, 0.08);
    }
    return enabled;
  };

  const click = (freq = 540) => {
    if (!enabled || !ctx) return;
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(freq, ctx.currentTime);
    o.frequency.exponentialRampToValueAtTime(140, ctx.currentTime + 0.055);
    g.gain.setValueAtTime(0.06, ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.06);
    o.connect(g);
    g.connect(ctx.destination);
    o.start();
    o.stop(ctx.currentTime + 0.065);
  };

  const modulate = (speed, splitX) => {
    if (!enabled || !ctx || !osc || !filter) return;
    const freq = 96 + splitX * 84 + Math.min(speed * 18, 90);
    osc.frequency.setTargetAtTime(freq, ctx.currentTime, 0.08);
    filter.frequency.setTargetAtTime(240 + Math.min(speed * 220, 1200), ctx.currentTime, 0.08);
  };

  return {
    setEnabled,
    isEnabled: () => enabled,
    click,
    modulate,
    dispose: () => {
      try { osc?.stop(); } catch {}
      try { ctx?.close(); } catch {}
    }
  };
}
