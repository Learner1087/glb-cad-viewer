# glb-cad-viewer

A CAD-agnostic **Gemini skill** that packages one or more binary `.glb` 3D CAD models into a self-contained, dual-mode (**Laptop** and **Phone**) Three.js HTML viewer—rendered directly inside **Gemini Canvas** with zero servers, tunnels, or hosting required.

Because Gemini's Cloud VM is a private sandbox and cannot expose a public web server URL, this skill gives you a remote-first 3D CAD workflow on both desktop and mobile Gemini: export `.glb` from any CAD tool (`FreeCAD`, `CadQuery`, `build123d`, `OpenSCAD`, `Blender`, `trimesh`), bundle it into a single HTML file, and inspect it interactively right in Canvas.

## Adding This Skill to Gemini

This repository is structured as a standard multi-file skill (`SKILL.md`, `scripts/bundle_glb.py`, `assets/viewer_template.html`).

### Method 1: Import via Gemini Skills Manager
1. Download this repository as a `.zip` (GitHub **Code → Download ZIP**) or clone it locally:
   ```bash
   git clone https://github.com/Learner1087/glb-cad-viewer
   ```
2. Open **Skills Manager** in Gemini and import/upload the `glb-cad-viewer` skill folder (containing `SKILL.md`, `scripts/`, and `assets/`).
3. Ensure **`glb-cad-viewer`** is enabled in your skills list.

### Method 2: Ask Gemini to Install It
Connect the cloned `glb-cad-viewer` folder (or share the repository link) in a Gemini chat and prompt:

> *"Import the `glb-cad-viewer` skill from this folder and save it to my skills."*

## Using It Inside Gemini

Once enabled, Gemini automatically invokes `glb-cad-viewer` whenever you ask to view, preview, inspect, or compare `.glb` CAD models—or you can reference it explicitly:

- **Headless CAD modeling in Gemini's Cloud VM (no local PC needed):**
  > *"Design a parametric NEMA 17 stepper motor L-bracket in Python, export it as a named-node `.glb`, and open it in the `glb-cad-viewer`."*
- **Inspect `.glb` files exported from desktop CAD (FreeCAD, Blender, Fusion, SolidWorks):**
  > *"Here are two `.glb` assemblies I exported—bundle them with `glb-cad-viewer` so I can switch between them and toggle individual parts on my phone."*
- **Compare multiple revisions or parts in one Canvas:**
  > *"Bundle all `.glb` files in my `models/` folder into one interactive 3D viewer and open `v2_housing.glb` first."*

### What You Get in Gemini Canvas
- **Works on Desktop & Mobile Gemini:** Auto-switches between a docked collapsible sidebar (**Laptop View**) and a thumb-friendly bottom-sheet drawer (**Phone View**), with a manual `Auto / Laptop / Phone` toggle in the header.
- **Multi-Model Switcher:** Switch between multiple bundled `.glb` files (or drag-and-drop extra `.glb` files into the viewer) while keeping each model's hidden-object state independent.
- **Per-Object Tree:** Search parts, hide/show individual nodes, `Solo` (isolate) a part, or `Show All / Hide All`.
- **CAD Navigation & Visual Clarity:** CAD crease edge lines (`Edges` / `E`, on by default) + studio environment reflections (`RoomEnvironment`), touch orbit, pinch-to-zoom, two-finger pan, Fit (`F`), Iso (`0`), Front (`1`), Right (`3`), Top (`7`), reference grid, wireframe, and dark/light theme.

## Tips & Limits in Gemini
- **Keep total raw `.glb` size under ~10 MB** per Canvas bundle (Base64 embedding adds ~33% overhead). For heavier assemblies, coarsen mesh tessellation before exporting.
- **Export named nodes** in your CAD tool so each solid or sub-assembly gets its own toggle in the Objects panel.
- **Snapshot workflow:** Each Canvas viewer is a point-in-time bundle; after editing geometry, ask Gemini to re-export and re-bundle to refresh Canvas.

## Standalone CLI Usage (Optional)

You can also run the bundler outside Gemini with Python 3 (standard library only):

```bash
# Single model
python3 scripts/bundle_glb.py model.glb -o viewer.html --title "My Assembly"

# Multiple models
python3 scripts/bundle_glb.py part_a.glb part_b.glb -o viewer.html --title "CAD Workspace" --active part_b

# Entire folder of .glb files
python3 scripts/bundle_glb.py ./models/ -o viewer.html --title "Exported Models"
```
