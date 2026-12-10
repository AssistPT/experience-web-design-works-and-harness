# Pan Trillizos product photogrammetry — pilot 001

Status: intake QA ready; no genuine multi-view capture, sparse reconstruction, dense reconstruction or mesh approval yet. Preserve the V5 flour-only scene.

## Capture protocol (one palmier, then one representative bread and cookie)
- Obtain internal authorization to photograph the product and retain images locally. Do not include staff, screens, documents or private background details.
- Set one unchanged specimen on a matte, textured, nonreflective support; diffuse constant lighting, no direct flash, no moving shadows. A scale marker beside the object is useful; measure width, depth and height in mm and record product ID.
- Move camera around a stationary product. Keep the lens, focus/exposure and distance as stable as possible; no digital zoom, portrait blur, filters, image enhancement or screenshots. Use original photos, preferably 2,000+ pixels short edge, at least 1,200 for this gate.
- Capture 24 photos per ring at ~15 degree azimuth increments, low 15–25 degrees, middle 35–45 degrees, high 60–75 degrees above horizontal. Aim for roughly 70–80% overlap; include top and side details as necessary. Keep every part of object visible and in focus. Do not flip fragile pastries in this first pass; underside is a known unobserved region. Never mix two specimens into one capture.
- Put originals in capture/PT-PALMIER-001/ring-low, ring-mid, ring-high; put a ruler photo and product dimensions in reference/. For other products create a separate capture ID. Do not resave/compress photos via messaging apps.

## Intake gate (PowerShell, no extra dependency)
From the pilot directory run:
```powershell
.\tools\Test-Capture.ps1 -CaptureRoot .\capture\PT-PALMIER-001 -ReportPath .\reports\PT-PALMIER-001.json
```
Require at least 18 distinct decodable original images per ring, short edge >=1200 px, reference image, no exact duplicates or corrupt input. Global blur/exposure scores are advisory, not claims of image quality. A pass means ready for manual review, not reconstruction success. Manual checks: same rigid specimen, actual azimuth and elevation coverage, ~70% adjacent overlap, object focus, scale marker and absence of moving background. Keep raw photos private and local. Do not commit them.

## Reconstruction route
SOPORTE-IT has i3-1115G4, 4 logical processors, 15.78 GB RAM, Intel UHD, 4.34 GB free on C: as measured. No new heavy packages installed. Keep captures small until storage is resolved. Before installing, check space and hardware again; target >=20 GB free for pilot working data (planning allowance, not vendor requirement). COLMAP CPU for sparse registration; choose binary/version with CPU support, verify CLI options before execution. Meshroom CPU draft may be preview-only; dense MVS requires CUDA for standard Meshroom and COLMAP. Prefer a capable authorized workstation or approved external/mobile processing only if privacy and licenses permit; no upload or purchase without approval.

### Acceptance gates (targets, not measurements)
1. Capture: intake pass + human coverage approval.
2. Sparse: >=90% images registered in one connected reconstruction, inspect camera trajectory and reprojection error (target <=1.5px); repeat capture if failure.
3. Dense/mesh: inspect silhouette, surface gaps, floating geometry and color; report actual coverage and scale error (target <=5% measured width). Don't fabricate unseen surfaces as scans. Preserve raw scan; repair only as a derived copy.
4. DCC: isolated studio comparison under fixed camera/light, visible texture and lamination, no unexplained topology/intersections, source manifest, binary/hash. Approve exact render revision before integration.
5. Web: derived low-poly/LOD and texture baking, runtime validation; no approval by metrics alone. V5 flour-only stays baseline until an approved asset passes.

Sources:
- https://colmap.github.io/faq.html
- https://github.com/alicevision/meshroom-manual/blob/develop/source/first-steps/install/requirements.rst
- https://dev.epicgames.com/documentation/realityscan-mobile/Photogrammetry-Camera-Movement?lang=en-US

Only scripts and non-sensitive QA summary are committed. Real product imagery, scan binaries and captures remain local.
