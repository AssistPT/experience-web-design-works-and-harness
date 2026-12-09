# Phase II — cinematic production review
2026-12-08. Four offline Blender 4.5.13 LTS experiments, 18 rendered stills (5+5+3+5). Technical first pass complete; artistic acceptance withheld. No Materia VII build or Netlify changes.
| Block | Technical evidence | Visual rejection |
|---|---|---|
| 07 Metamorphosis | 4800 sampled points, fixed-step forces, 21 cache states, endpoint RMS 0.01995 | Pebble-like uniform particles, incomplete solid-to-dust illusion, uneven ring |
| 08 Kinetic architecture | 12 independently animated solidified and beveled blades | Turbine-like silhouette, plain material, cropped edges, visible stage horizon |
| 09 Food cinematography | Sourced CC0 croissant with displacement, camera and focus keys | Pale fibrous macro, incomplete food realism; no new original food model |
| 10 Integrated transition | One world-space scene, continuous camera passage and geometric opening, no screen-space dissolve | Early destination reveal, abstract sphere ending and no meaningful destination environment |
## Transferable lessons
- Angular correspondence removes the conspicuous previous height-bin banding in this sample, but does not ensure even density or good material appearance. Separate particle radius distributions, phase-specific density, opacity/scattering and solid-to-particle handoff; evaluate against real macro/volumetric references.
- Physical thickness and edge bevels alone do not make a compelling architecture. Review silhouette, full-frame bounds and surface response before animation; test interpenetration and actual camera clearance.
- Macro footage exposes source scan limits. Do not substitute stronger DOF or displacement for a better asset. Compare real reference material and actual product scans when available.
- A real geometric transition can still fail cinematographically. The destination must carry narrative meaning, be deliberately concealed/revealed and have its own rich world composition. Reject a blank end frame or generic floating shape as a final shot.
- Fixed stills are only storyboard evidence. Before declaring a transition ready, inspect continuous playback, verify shape key/camera interpolation and clearance, and reproduce in interactive runtime with reverse/interruption and profiling. No continuous-motion or runtime acceptance in this pass.
- Next refinement should focus on one integrated shot (with a real destination, material variation and purposeful reveal) rather than multiplying isolated effects. Preserve full experience storyboard and existing DCC-FIRST gates. No numeric score assigned from the assistant's visual review alone.
## Reproduction and storage
Run phase2.py with -- 1 through -- 4 separately in Phase-II beside the previous local lab folders. Full .blend, caches and renders remain in the personal PC; Git stores source, metrics, hashes and reduced contact sheets, not a complete binary backup.
