# Contributing

1. Fork, create a branch, make a focused change.
2. Run the checks locally: `python3 -m py_compile api/*.py site/build.py ci/check.py`, `node --check browser/server.js`, `cd web && npm install && npm run build`.
3. Rebuild the website if you touch `site/`: `python3 site/build.py`.
4. Open a pull request that says what changed and why. Screenshots help for UI changes.

Design rules: the website and the app share one visual system (ink, ivory, brass; Cormorant Garamond and Manrope). Keep pages accessible: every page must pass the built-in audit with no accessibility findings.
