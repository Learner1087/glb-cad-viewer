---
name: glb-cad-viewer
description: Package one or more 3D CAD models exported as GLB files into a self-contained, dual-mode (Laptop and Phone) Three.js HTML viewer with a multi-model selector, touch orbit, pinch-to-zoom, camera presets, and per-object hide/show toggles. Use for remote-first CAD-agnostic workflows in the Gemini Cloud VM or locally whenever the user wants to view, preview, inspect, compare, or share GLB models from FreeCAD, CadQuery, build123d, Blender, OpenSCAD, or trimesh in Gemini Canvas or a standalone browser file.
---
# GLB CAD Viewer

Bundle one or more CAD-agnostic binary `.glb` models into a single, self-contained HTML 3D viewer with responsive Laptop and Phone layouts, touch controls, a multi-model switcher, and a per-object visibility tree.

Because the Gemini Cloud VM is a private, ephemeral sandbox that cannot expose a live public web server URL, this skill provides the zero-server remote-first workflow: run any headless CAD tool in the VM to export `.glb`, bundle it into a self-contained `.html` file, and display it directly in Gemini Canvas on desktop or mobile (or download it for offline viewing).

## When to Use

- The user generates, exports, or uploads one or more `.glb` files from any CAD or 3D tool (`build123d`, `CadQuery`, `trimesh`, `OpenSCAD`, `Blender`, `FreeCAD` / `freecadcmd`) and wants to inspect them interactively without running a web server.
- The user wants a remote-first workflow inside the Gemini Cloud VM to model parts headlessly and preview them on desktop or mobile inside Gemini Canvas.
- The user wants to compare or switch between multiple `.glb` parts or revisions in a single interactive viewer.

## Workflow

1. **Generate or locate the `.glb` file(s):**
   - Run the user's chosen headless CAD/3D tool in the VM (or use uploaded/exported `.glb` files).
   - Export distinct parts or bodies as separate named glTF nodes so the Objects panel can hide, show, or isolate each part individually.
2. **Check payload size before bundling:**
   - Keep total raw `.glb` size under **10 MB** when embedding as inline Base64 for smooth mobile decoding and Canvas rendering (Base64 adds ~33% overhead).
   - If a model is larger, coarsen mesh deflection / tessellation tolerance in the CAD exporter before bundling, or split into separate viewer snapshots.
3. **Bundle into a self-contained HTML viewer:**
   - Run `scripts/bundle_glb.py` (Python 3 stdlib only, zero extra dependencies) on one `.glb` file, multiple `.glb` files, or a directory of `.glb` files.
4. **Verify output:**
   - Confirm the script exits with code `0` and prints the bundled model count and output size.
5. **Present to the user:**
   - Show the generated `.html` file directly in Gemini Canvas (`google:show_file`) so the user can orbit, toggle parts, and switch models on both laptop and phone immediately.

## Bundler Usage

Single model:

```bash
python3 scripts/bundle_glb.py model.glb -o viewer.html --title "My Assembly"
```

Multiple models (enables the in-viewer Model Selector dropdown):

```bash
python3 scripts/bundle_glb.py part_a.glb part_b.glb -o viewer.html --title "CAD Workspace" --active part_b
```

Entire folder of `.glb` files (sorted newest first):

```bash
python3 scripts/bundle_glb.py ./models/ -o viewer.html --title "Exported Models"
```

Expected verification output:

```text
Bundled 2 model(s) (0.03 MB raw) -> viewer.html (0.05 MB)
```

## Viewer Features

- **CAD-agnostic `.glb` parsing:** Decodes inline Base64 `.glb` payloads directly into `ArrayBuffer` objects via Three.js `GLTFLoader.parse()`, plus drag-and-drop and a `Load GLB` file picker for adding local `.glb` files on the fly.
- **Multi-model selector:** When 2+ models are bundled (or added via drag-and-drop), displays a synced model dropdown in the top bar (Laptop View) and top of the bottom sheet (Phone View), preserving each model's hidden-object state independently.
- **Dual-mode layout (`Auto` / `Laptop` / `Phone`):** Auto-switches between a docked collapsible desktop sidebar and a thumb-friendly mobile bottom-sheet drawer (minimum 44px touch targets), with a manual mode toggle in the header.
- **Per-object visibility controls:** Traverses the loaded glTF scene graph to build an indented hierarchy with search filtering, hide/show checkboxes, `Solo` (isolate), and `Show All` / `Hide All`.
- **CAD navigation:** Touch orbit, pinch-to-zoom, two-finger pan (`touch-action: none`), Fit-to-View (`F`), Isometric (`0`), Top (`7`), Front (`1`), and Right (`3`) camera presets, auto-scaled reference grid, wireframe toggle, and dark/light theme.

## Gotchas

- **No live public server in Gemini VM:** Each bundled `.html` is a point-in-time snapshot rendered in Canvas. After editing CAD geometry, re-export the `.glb` and re-run `scripts/bundle_glb.py` to refresh the Canvas view.
- **Large assemblies (>10 MB):** Coarsen tessellation in the CAD tool first; for very large assemblies or true live-reloading URLs, host the raw binary `.glb` files on an external web server instead of inlining Base64.
- **Unnamed CAD meshes:** Some headless exporters merge solids into a single unnamed mesh. Export multi-part models as named scene nodes so each body gets its own toggle.
- **CDN dependency:** The template imports Three.js from jsDelivr via ES module import maps, so the browser needs internet access on first load.
