# ANI-09–16 — experimental execution record
Date 2026-12-15. DEV-EQUIP-MAIN (Acer i3-1115G4, 4 logical threads, 15.78 GiB RAM, Intel UHD; ~345 GiB free during runs). Base 2b25c3f. No modifications to existing runtime or stable harness.
 
| Initiative | Actual validated capability | Limitation |
|---|---|---|
| ANI-09 | doctor detects Node, Git, Blender, FFmpeg/FFprobe, disk, CPU, RAM and recommends preview profile; pinned npm lock | No automatic installer or cross-platform provisioning |
| ANI-10 | 8 indexed assets with hashes; real CC0 HDRI acquired and converted to preview | fixed catalog; ambientCG returned 403; not a search/download service |
| ANI-11 | Blender 5.3, 10 Geometry Nodes, 18 ribs, 8676 evaluated polygons, two-bone weighted animated rig; GLB 6 meshes, 27668 triangles, 1 skin/animation; Khronos 0 errors, 1 warning NODE_SKINNED_MESH_NON_ROOT | warning retained; no generalized rig/cloth/fluid; first export omitted evaluated lattice; fixed by explicit baked export |
| ANI-12 | real TSL node material on Three.js r187 WebGPURenderer in forced WebGL2 fallback; animated band and emission | native WebGPU adapter unavailable in tested headless browser; no KTX2 or production shader library |
| ANI-13 | editable camera keys, materials and illumination, timeline, 24 real frames at 800x450, H.264 4s | silent 6fps preview; no final creative quality or real-time claim |
| ANI-14 | Playwright UI render, save/reload, camera editing, stale update 409 and invalid state rejection; actual Spector.js capture 37 commands, 6 draw commands | separate WebGLRenderer capture route, not Spector MCP or full visual regression suite |
| ANI-15 | bounded serial local queue, resource checks, logs, three registered jobs passed | no remote worker, GPU scheduling or general DAG; initial frame screenshot 451px vs required 450px, fixed integer-aligned viewport |
| ANI-16 | functional browser editor with asset list, inspector, playback, camera key controls, shared scene contract, optimistic revision persistence and JSON export | single authored scene, not generic scene graph; no production approval |

Rapier 0.19.3: 18 bodies; 480 Hz (1920 steps), 121 samples over 4 seconds; repeated cache identical, min center Y 0.09163927 vs nominal floor contact 0.095 (about 0.00336 penetration in scene units). Earlier 120 Hz tests failed penetration gate (0.0513 and 0.0556), corrected by smaller step, CCD and solver iterations. No advanced fluid physics or arbitrary collisions claimed.
Browser 3 distinct frames, initial 35661 renderer-reported triangles and 20 calls, zero console errors on final test. Actual shader and HDRI used. GPU request returned fallback, no adapter. No physical GPU benchmarks. Initial browser test failed due favicon 404 (fixed). 
Queue success: contracts 511ms; GLB 184ms; cinematic 26925ms, internal elapsed 26361ms. All 24 frame hashes unique; ffprobe H.264 800x450, 24 frames, 4 seconds. No token instrumentation or ranking. 
Current assets and screenshots visually inspected: proof of coherent authoring workflow with modest geometry and reflective studio lighting; still simple, insufficient for Active Theory-level flagship. The shader effect, scene editor and physical cache are independent reusable components, not approval of artistic direction. 
References: official Blender Python GeometryNodeTree https://docs.blender.org/api/5.3/bpy.types.GeometryNodeTree.html ; Three WebGPU renderer/fallback https://threejs.org/manual/pages/webgpurenderer ; Spector https://github.com/BabylonJS/Spector.js ; future MCP https://github.com/BabylonJS/Spector.js/blob/master/mcp/README.md ; Khronos KTX https://github.com/KhronosGroup/KTX-Software ; Rapier https://rapier.rs/ ; assets see ASSETS.md. npm dependencies reviewed via lock/integrity metadata; lifecycle scripts disabled; not exhaustive transitive source audit.

