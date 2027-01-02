# I Am Legend 4.3c — verified progression checkpoint

This checkpoint advances the conversion represented by the unchanged active HTML at baseline commit c85247c5bd7169f4313177c396ef309ca92008be.

- Reconstruct the standalone game from this repository checkout: `python3 checkpoints/4.3c-progression/rebuild.py` (requires Python 3 and Node). Open the resulting root-level `I_Am_Legend_Progression.html` offline.
- The split gzip payload is the tested, byte-exact single-file HTML. Every part, complete payload, generated HTML and all 108 recovered source blocks are hash-verified.
- Local verification: 40/40 controlled Node VM + native Canvas checks, all five mode startups, ten Story missions reachable in controlled scenario, 17 source rank thresholds, and both Last Stand gate breaches then player defeat in 119.24 simulation seconds without input.
- See test_results.json, verification.json, provenance.json, archive_verification.json and laststand_probe.log. The source archive includes 444 records. No original recovery files or active entry points have been removed.
- New GitHub Actions workflow reconstructs candidate, runs separate real Chromium smoke, uploads the HTML artifact, then publishes the tested candidate as a separate root-level HTML on main. It cannot replace `index.html` or `I_Am_Legend.html`. Browser smoke is not a complete player-controlled campaign or multiplayer verification.

The existing repository validation asserts older provisional mechanisms and is intentionally preserved. Full production promotion remains pending until the browser checks, remaining item mechanics, animation/texture dependencies, and complete gameplay coverage are verified.
