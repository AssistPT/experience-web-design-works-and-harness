# Handoff — Agent-native ANI-01–08
Branch lab/substrata-agent-native-20261214; PR #1 targets lab/active-theory-initiative. Experimental only. Canonical SUBSTRATA runtime, worlds, DCC masters, existing evidence and portable ZIP untouched. 
- ANI-01: material variant + CDP evidence (existing).
- ANI-02–08: advanced/README.md, RESEARCH.md, RESULTS.md, pipeline.mjs, dcc.mjs, evidence/. Read docs and actual manifests first.
- Run baseline from root: node harness/experimental/world-evidence.mjs lab/phase-v/26-Substrata
- From lab/phase-v/26-Substrata/agent-native: node --test creative.test.mjs; node verify-evidence.mjs.
- From advanced/: node --test advanced.test.mjs; node pipeline.mjs verify evidence/resonance-v1; python verify-dcc-evidence.py. For full replay use npm ci --ignore-scripts --no-audit --no-fund --prefix deps and explicit tool paths per README. Use separate fresh output; don't overwrite evidence or canonical assets.
- ANI-02 CI triggered only by selected DCC paths on this experimental branch; no secrets, no deployment, read-only repository token. Archived evidence is permanent even after Actions artifact expiry.
- Next gate: artist-facing interaction and creative review, larger DCC/rig/simulation fidelity, physical device/GPU compatibility, reusable recipe expansion based on production needs. No tokens measured, no stable promotion or flagship replacement.
