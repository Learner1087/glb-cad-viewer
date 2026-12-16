# glb-cad-viewer

A CAD-agnostic skill and zero-dependency Python bundler that packages one or more binary `.glb` 3D CAD models into a single, self-contained, dual-mode (**Laptop** and **Phone**) Three.js HTML viewer.

Works with any CAD or 3D tool that exports `.glb` (`FreeCAD`, `CadQuery`, `build123d`, `OpenSCAD`, `Blender`, `trimesh`)—designed for both zero-server Canvas previews and standalone offline `.html` sharing.

## Features

- **Single, multi-file, or folder bundling:** Pass one `.glb`, multiple `.glb` files, or a directory to generate one self-contained `.html` file.
- **Multi-model selector:** Synced dropdown in the top bar (Laptop View) and bottom sheet (Phone View), with per-model hidden-object persistence.
- **Dual-mode UI (`Auto` / `Laptop` / `Phone`):** Collapsible desktop sidebar and thumb-friendly mobile bottom-sheet drawer (`>= 44px` touch targets).
- **CAD navigation & object tree:** Touch orbit, pinch-zoom, two-finger pan, Fit (`F`), Iso (`0`), Front (`1`), Right (`3`), Top (`7`), Grid, Wireframe, Theme toggle, search filter, hide/show checkboxes, and `Solo` (isolate).
- **Local drag-and-drop:** Drop additional `.glb` files onto the viewer at any time.

## Usage

Requires Python 3 (standard library only):

```bash
# Single model
python3 scripts/bundle_glb.py model.glb -o viewer.html --title "My Assembly"

# Multiple models
python3 scripts/bundle_glb.py part_a.glb part_b.glb -o viewer.html --title "CAD Workspace" --active part_b

# Entire folder of .glb files
python3 scripts/bundle_glb.py ./models/ -o viewer.html --title "Exported Models"
```

## Structure

- `SKILL.md` — Agent skill definition and workflow instructions.
- `scripts/bundle_glb.py` — Zero-dependency `.glb` -> standalone `.html` bundler.
- `assets/viewer_template.html` — Dual-mode Three.js viewer template.
