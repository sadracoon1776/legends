# Source conversion status

Source archive: `I am Legend..w3x` (2,394,841 bytes), identified as a Warcraft III map archive. The archive has not yet been decoded in this environment, so no original trigger logic or imported assets are claimed as extracted.

## Current HTML5 field build — implemented
- Standalone browser startup uses a classic script tag, avoiding module-script CORS restrictions when opened from `file://`.
- First 2.5D renderer pass: 2:1 diamond projection, angled ground plane, raised building side faces and roof planes, layered tree canopies, projected vehicles/characters/supplies, depth sorting, and a follow camera.
- Player aim is inverse-projected from screen space into simulation/map coordinates.
- Existing provisional field-build systems remain: movement, shooting/reloading, stamina, day/night, infected, vehicles/fuel/condition, pickups, named sites, and a three-stage questline.
- Rendering and simulation use separate coordinate handling; collision and quest coordinates remain in the original flat map coordinate system.

## Not yet verified against the original map
- Original imported textures/models/icons/audio.
- Actual vehicle types and controls.
- Original questline, objectives, dialogue, and progression.
- Exact building functions, interiors, and interactions.
- Original combat, infected, inventory, survival balance, and win/loss rules.
- Original terrain dimensions, camera presentation, and placement of map objects.

## Extraction blocker
The source is an MPQ-based Warcraft III map. An MPQ extraction utility/library is not available in the current environment. The current scene and mechanics are therefore explicitly provisional scaffolding, not a faithful source conversion. Next source-driven step is decoding the MPQ archive and inspecting terrain, object data, imported resources, and trigger/script files, then replacing provisional content with verified content incrementally.
