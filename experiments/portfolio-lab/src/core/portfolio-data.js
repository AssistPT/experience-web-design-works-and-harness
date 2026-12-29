export const PROFILE = {
  name: 'SUBSTRATA // Studio Lab',
  role: 'Creative Technologist & Spatial Web Engineer',
  location: 'San Salvador / Remote',
  email: 'hello@substrata.lab',
  year: '2026'
};

export const PROJECTS = [
  {
    id: 'aether-loom',
    index: '01',
    title: 'Aether Loom',
    year: '2026',
    category: 'Shaders',
    tags: ['GLSL', 'Flow Fields', 'WebGL2'],
    role: 'Shader Architecture & Direction',
    summary: 'Real-time woven light membrane where pointer velocity bends refractive filaments and leaves subtle interference trails.',
    architecture: 'Ping-pong FBO advection -> Curl displacement -> Chromatic Fresnel composite -> AgX tone mapping.',
    metrics: '60 FPS · 1.2 MB · WebGL2',
    palette: { bg: '#11161f', fg: '#eef3f8', accent: '#4ea8de' },
    seed: 1.37
  },
  {
    id: 'monolith-os',
    index: '02',
    title: 'Monolith OS',
    year: '2026',
    category: 'Systems',
    tags: ['Design Systems', 'Spatial UI', 'Tokens'],
    role: 'System Architect & Prototyping',
    summary: 'A tactile spatial operating environment unifying high-density engineering dashboards with calm editorial hierarchy.',
    architecture: 'Tokenized CSS custom properties -> Shared canvas state bus -> Keyboard-first command routing.',
    metrics: '60 FPS · 840 KB · Zero-Reflow',
    palette: { bg: '#1a1816', fg: '#f4f0e8', accent: '#e07a5f' },
    seed: 2.91
  },
  {
    id: 'solis-kinetic',
    index: '03',
    title: 'Solis Kinetic',
    year: '2025',
    category: '3D',
    tags: ['Three.js', 'Lighting', 'Spline'],
    role: '3D Lookdev & Web Engineering',
    summary: 'Architectural pavilion study where solar elevation scrubs across ribbed limestone shells and refractive glass fins.',
    architecture: 'Catmull-Rom spline camera -> Dynamic directional shadow rig -> Procedural stone PBR canvas maps.',
    metrics: '60 FPS · 1.8 MB · Shadow PCF',
    palette: { bg: '#201c17', fg: '#f8f2e6', accent: '#d9a441' },
    seed: 4.13
  },
  {
    id: 'forma-type',
    index: '04',
    title: 'Forma Type Engine',
    year: '2025',
    category: 'UI',
    tags: ['Typography', 'Optical Lens', 'Motion'],
    role: 'Interactive Typography & UI',
    summary: 'Variable editorial specimen playground blending crisp Swiss grids with optical magnification and inertia-driven layouts.',
    architecture: 'Offscreen CanvasTexture rasterizer -> Optical lens refraction shader -> Spring-damped layout solver.',
    metrics: '60 FPS · 620 KB · DPR-Aware',
    palette: { bg: '#141916', fg: '#f1f5f1', accent: '#52b788' },
    seed: 5.47
  },
  {
    id: 'resonance-field',
    index: '05',
    title: 'Resonance Field',
    year: '2025',
    category: 'Audio',
    tags: ['Web Audio', 'Reactive', 'DSP'],
    role: 'Audio-Visual Engineering',
    summary: 'Zero-asset procedural synthesizer paired with dual-layer wireframe telemetry reacting directly to scroll acceleration.',
    architecture: 'Web Audio API oscillator bank -> Biquad filter sweep -> Velocity-coupled FFT amplitude mapping.',
    metrics: '60 FPS · 0 KB Audio · Web Audio',
    palette: { bg: '#1c1218', fg: '#f8eef3', accent: '#ff3b5c' },
    seed: 6.82
  },
  {
    id: 'strata-archive',
    index: '06',
    title: 'Strata Archive',
    year: '2024',
    category: '3D',
    tags: ['NPR', 'Cross-Hatch', 'Interactive'],
    role: 'Creative Direction & NPR Shaders',
    summary: 'Living architectural monograph rendered as dynamic cross-hatched ink plates that flood with color upon inspection.',
    architecture: 'Procedural tri-planar hatch shader -> Fresnel ink edge detector -> Noise-masked radial reveal wave.',
    metrics: '60 FPS · 1.1 MB · Custom NPR',
    palette: { bg: '#171714', fg: '#f6f3ec', accent: '#b5651d' },
    seed: 8.19
  }
];

export const CANDIDATES = [
  {
    id: 'c1',
    code: 'C1',
    name: 'Editorial Gravity',
    innovation: 'Semantic Gravity + Physical Optical Lens',
    href: './c1-editorial-gravity/',
    tags: ['Infinite Canvas', 'GLSL Lens', 'DOM-Free Plates'],
    summary: 'Mineral editorial gallery where category filters attract/repel plates with physics and the cursor acts as a refractive blueprint lens.'
  },
  {
    id: 'c2',
    code: 'C2',
    name: 'Tactile Memory',
    innovation: 'Persistent Ping-Pong FBO Interaction Memory',
    href: './c2-tactile-memory/',
    tags: ['Ping-Pong FBO', 'Displacement', 'Material Laws'],
    summary: 'Obsidian studio sculpture that remembers every cursor stroke as lingering trails, switching between 4 distinct physical material laws.'
  },
  {
    id: 'c3',
    code: 'C3',
    name: 'Split-Reality Telemetry',
    innovation: 'Dual-Camera Render Targets + Procedural Audio',
    href: './c3-split-reality/',
    tags: ['Dual RT', 'X-Ray Portal', 'Web Audio API'],
    summary: 'Synchronized Beauty vs. Engineering X-Ray scenes blended through a draggable split-curtain or lens with zero-asset synthesized audio.'
  },
  {
    id: 'c4',
    code: 'C4',
    name: 'SUBSTRATA Strata',
    innovation: 'Living Geological Cut + Diegetic Typography',
    href: './c4-substrata-strata/',
    tags: ['Spline Camera', 'Dynamic Sun', '4 Architectural Strata'],
    summary: 'Vertical descent through 4 distinct architectural strata lit by a scroll-driven sun with titles baked directly onto 3D geometry.'
  },
  {
    id: 'c5',
    code: 'C5',
    name: 'Live Ink NPR',
    innovation: 'Dynamic Cross-Hatching + Organic Color Invasion',
    href: './c5-live-ink-npr/',
    tags: ['NPR Shader', 'Halftone', 'Color Flood'],
    summary: 'Interactive architectural ink studio where light controls procedural hatching density and hovering floods objects with organic color.'
  }
];
