# Restore on SOPORTE-IT or another authorized workstation

## 1. Git (public source and continuity only)
Use the existing repo, fetch and switch to `orbita-ad03-home-handoff` (do not reset a dirty tree; use a separate clone). Read CONTINUITY-R08.md. The source-snapshot tree is for source reference and recovery, not a deployable website. Never run Netlify deployment from it.

## 2. Private workspace
The home PC has an archive under C:\CreativeProduction\handoff-private\ named Orbita-AD03-R08-private.tar.gz, with a SHA256 sidecar and inventory. It contains experiments/orbita-ad03-dcc-01, assets, assets-private, toolchain lockfiles, and the continuity documents. Transfer it through an authorized private file channel or USB. It is intentionally NOT stored in the public repository. Never upload it to public GitHub, Netlify, or a public link. No private cloud transfer is claimed.

Verify SHA256 before extraction; inspect archive contents. Extract into a new staging directory (not directly over existing work). Use PowerShell:
```powershell
$archive = 'D:\Orbita-AD03-R08-private.tar.gz'
Get-FileHash $archive -Algorithm SHA256
$stage = 'C:\CreativeProduction-restore-R08'
New-Item -ItemType Directory -Path $stage -ErrorAction Stop
tar.exe -xzf $archive -C $stage
```
Compare hashes against the sidecar and inventory. Inspect existing C:\CreativeProduction first; merge only missing files or identical hashes. Keep conflicting files in a separate versioned folder; no overwrite. Historical scripts expect C:\CreativeProduction and %USERPROFILE%\CreativeLab\toolchain. If restoring elsewhere, adapt paths in a copy. Do not overwrite work PC ERP or other projects.

## 3. Environment
Check installed Blender (home 5.3.1), Node, Python, Chrome, FFmpeg and existing project-local dependencies before installing anything. Dependency files in toolchain/ are from home (Three.js 0.187.0, Playwright 1.66.0, glTF Transform 4.5.1, Python exact versions). For missing deps only, use npm ci in the project-local toolchain and pip install -r requirements-lock.txt in its venv. FFmpeg and Blender paths are historically fixed; verify actual executable paths. No machine-wide installation required. Do not copy a Python venv blindly between machines.

## 4. Smoke test
Open experiments/orbita-ad03-dcc-01/R08/REVIEW-R08.html, check assets, then ABRIR-R08.cmd. Private server binds 127.0.0.1 only. Check scroll, interruption, both branches, reverse and resize. Compare R08/qa.json and R08/R08-results.json; do not claim equivalent performance without running actual tests. R04–R07 have independent launchers and review HTML. Keep all historical captures intact; run tests in a working copy because scripts can overwrite their own evidence. The public source snapshot contains no binary GLB, masters, images or film; missing binary files after clone alone are expected.

## 5. Resume
Read CONTINUITY-R08.md and R08/BRIEF-CAPTURA.md. Artistic gate remains closed. User wants extraordinary direction, not another incremental technology demo. Prioritize storyboard and coherent shot-specific resources, human action, photography and composition before front end. Do not start a full production application or publish private assets.
