# Agent-native research — ANI-02–08
Status: experimental capability gates, not stable harness promotion; no artistic approval. Date: 2026-12-14.

## Decision method
Select by fidelity to the actual backend and native assets, reproducibility, inspectable outputs, dependency footprint, recovery and portability. Use external automation only when it improves a real workflow. No token comparison (no instrumentation); no performance claims beyond measured samples.

| Phase | Alternatives examined | Adopted / deferred |
|---|---|---|
| ANI-02 DCC | Blender headless bpy; CLI-Anything Blender JSON-to-bpy; MCP bridge | Native bpy for .blend masters, pinned CLI-Anything generator for bounded scene fixtures only. Both rendered equivalent pixels in a controlled fixture. No arbitrary .blend roundtrip via upstream JSON demonstrated. MCP is an option for live stateful editing, not needed for the batch. |
| ANI-03 Lookdev | native Blender nodes; glTF PBR; MaterialX/USD; WebGPU TSL | glTF PBR embedded color/metallic-roughness maps for transferable web lookdev; Three.js PMREM, shadows and lights. Native shader graphs, MaterialX/OCIO and USD color/interchange need dedicated fidelity experiments; no adoption yet. |
| ANI-04 AV | FFmpeg/ffprobe; GUI timeline apps; Web Audio | Native FFmpeg for sampled delivery and measured loudness; deterministic PCM synthesis linked to simulation events. Web Audio remains existing interactive runtime; no claim of automatic interactive soundtrack migration. |
| ANI-05 Assets | canonical Blender LOD; glTF Transform SDK + Meshoptimizer; Khronos Validator | Keep existing LOD masters and add SDK optimizer, compare original and generated LOD on real assets, validate all. No blind optimization, texture codec or geometry-error claims. |
| ANI-06 Visual | browser screenshots only; direct CDP; Playwright | CDP + actual WebGL render/pixel checks, paired reference and full-geometry frames, exact repeated frame. Human art review separate. No hardware/mobile parity, accessibility or WebGPU certification. |
| ANI-07 Interop | shell scripts, MCP, generic workflow framework, local explicit stages | Fixed recipe registry, structured contracts, native backend stages, immutable output, manifest + hashes, nonzero failure; narrow scope. No general DAG scheduler or automatic restart/replay. |
| ANI-08 Dynamics | custom analytic field; Blender bake; Rapier/Houdini/WebGPU compute | Deterministic fixed-step CPU particle integration with floor and analytic sphere contacts, damping/restitution, cache consumed by renderer and audio. Real dynamics at this scope; not mesh collision, fluid, FEM, fracture, cloth or GPU compute. Evaluate larger solvers on capable machine before adopting. |

## Primary references and exact inputs
- CLI-Anything pinned commit 34f519533bc175d2fe287ab8316b0dd99bb9cc43: https://github.com/HKUDS/CLI-Anything/tree/34f519533bc175d2fe287ab8316b0dd99bb9cc43 ; read HARNESS and Blender generator, session, backend, tests. No global installation or generic shell bridge. The generated fixture is real bpy, not emulation.
- Blender official 5.3.0 Linux release and checksum: https://download.blender.org/release/Blender5.3/ ; SHA-256 dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05. CLI argument semantics: https://docs.blender.org/manual/en/5.0/advanced/command_line/arguments.html
- glTF Transform https://gltf-transform.dev/cli ; SDK core/functions 4.5.1, meshoptimizer 1.3.0, Khronos gltf-validator 2.0.0-dev.3.10: https://github.com/KhronosGroup/glTF-Validator/tree/main/node ; exact lockfile retained. All registry tarball integrity fields and package names inspected, install lifecycle scripts disabled. This is provenance/lock review, not exhaustive source/security audit of every dependency.
- FFmpeg https://ffmpeg.org/download.html and https://ffmpeg.org/ffmpeg-filters.html ; FFprobe https://ffmpeg.org/ffprobe-all.html ; Gyan 9.0.2 essentials build archive https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.0.2-essentials_build.7z SHA-256 4705843ccaaf54257c16ad90f3e952ece33c17df964ecf7bfdbb0f49c7171077. No redistribution of tool binaries.
- Three.js r187 from existing licensed portable package; https://threejs.org/docs/ ; future TSL https://threejs.org/docs/pages/TSL . Chromium DevTools only on loopback and private temporary browser profile.
- MaterialX https://github.com/AcademySoftwareFoundation/MaterialX ; https://modelcontextprotocol.io/ ; considered but not executed.

## Transfer rule
Native formats and artist control remain canonical. An agent interface must prove actual outputs, not only produce scripts or describe potential. Only tested recipes promoted within this experimental branch. Active Theory remains the direction; this is a small lookdev/audio/simulation study, not a new flagship or equivalence to that studio.
