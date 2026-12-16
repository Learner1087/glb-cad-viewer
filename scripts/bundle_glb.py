#!/usr/bin/env python3
"""Bundle one or more binary .glb 3D models into a self-contained dual-mode Three.js HTML viewer."""

import argparse
import base64
import html
import json
from pathlib import Path
import sys
from typing import List, Optional

TITLE_PLACEHOLDER = "__MODEL_TITLE__"
MODELS_JSON_PLACEHOLDER = "__MODELS_JSON__"
ACTIVE_MODEL_PLACEHOLDER = "__ACTIVE_MODEL__"
RECOMMENDED_MAX_BYTES = 10 * 1024 * 1024  # 10 MB total raw GLB


def collect_glb_inputs(inputs: List[Path]) -> List[Path]:
    """Expand files and directories into an ordered list of unique .glb files."""
    collected: List[Path] = []
    seen = set()

    for item in inputs:
        if not item.exists():
            raise FileNotFoundError(f"Input path not found: {item}")
        if item.is_dir():
            dir_glbs = sorted(
                (p for p in item.glob("*.glb") if p.is_file() and not p.name.endswith(".tmp.glb")),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            for p in dir_glbs:
                resolved = p.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    collected.append(p)
        else:
            resolved = item.resolve()
            if resolved not in seen:
                seen.add(resolved)
                collected.append(item)

    if not collected:
        raise FileNotFoundError("No .glb files found in the provided input path(s).")
    return collected


def resolve_active_name(models: List[dict], active_arg: Optional[str]) -> str:
    if not active_arg:
        return models[0]["name"]
    needle = active_arg.strip().lower()
    for m in models:
        if m["name"].lower() == needle or m["label"].lower() == needle:
            return m["name"]
    print(
        f"Warning: --active '{active_arg}' did not match any input model; defaulting to '{models[0]['name']}'.",
        file=sys.stderr,
    )
    return models[0]["name"]


def bundle_glbs(
    input_paths: List[Path],
    output_html: Path,
    template_path: Path,
    title: str,
    active: Optional[str] = None,
) -> None:
    if not template_path.is_file():
        raise FileNotFoundError(f"Viewer template not found: {template_path}")

    glb_files = collect_glb_inputs(input_paths)
    models_payload = []
    total_raw_bytes = 0
    used_names = {}

    for glb_path in glb_files:
        glb_bytes = glb_path.read_bytes()
        total_raw_bytes += len(glb_bytes)

        if len(glb_bytes) < 4 or glb_bytes[:4] != b"glTF":
            print(
                f"Warning: {glb_path.name} does not start with the binary 'glTF' header. "
                "Ensure the file is a valid binary .glb.",
                file=sys.stderr,
            )

        base_name = glb_path.name
        if base_name in used_names:
            used_names[base_name] += 1
            unique_name = f"{glb_path.stem}_{used_names[base_name]}{glb_path.suffix}"
            label = f"{glb_path.stem} ({used_names[base_name]})"
        else:
            used_names[base_name] = 1
            unique_name = base_name
            label = glb_path.stem

        models_payload.append({
            "name": unique_name,
            "label": label,
            "b64": base64.b64encode(glb_bytes).decode("ascii"),
        })

    if total_raw_bytes > RECOMMENDED_MAX_BYTES:
        size_mb = total_raw_bytes / (1024 * 1024)
        print(
            f"Warning: total raw GLB payload is {size_mb:.2f} MB (> 10 MB). "
            "Base64 inlining adds ~33% overhead and may be slow on mobile or Canvas previews.",
            file=sys.stderr,
        )

    template_text = template_path.read_text(encoding="utf-8")
    if MODELS_JSON_PLACEHOLDER not in template_text:
        raise ValueError(f"Template is missing required placeholder: {MODELS_JSON_PLACEHOLDER}")

    active_name = resolve_active_name(models_payload, active)
    safe_title = html.escape(title, quote=True)
    models_json = json.dumps(models_payload, separators=(",", ":")).replace("</", "<\\/")
    active_json = json.dumps(active_name).replace("</", "<\\/")

    rendered = (
        template_text.replace(TITLE_PLACEHOLDER, safe_title)
        .replace(MODELS_JSON_PLACEHOLDER, models_json)
        .replace(ACTIVE_MODEL_PLACEHOLDER, active_json)
    )

    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(rendered, encoding="utf-8")

    in_mb = total_raw_bytes / (1024 * 1024)
    out_mb = output_html.stat().st_size / (1024 * 1024)
    print(f"Bundled {len(models_payload)} model(s) ({in_mb:.2f} MB raw) -> {output_html} ({out_mb:.2f} MB)")


def main() -> int:
    default_template = Path(__file__).resolve().parent.parent / "assets" / "viewer_template.html"

    parser = argparse.ArgumentParser(
        description="Inject one or more binary .glb CAD models into a standalone Laptop/Phone Three.js HTML viewer."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="One or more .glb files or directories containing .glb files",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output standalone .html path (defaults to <first_input>_viewer.html)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Display title in the viewer header",
    )
    parser.add_argument(
        "--active",
        type=str,
        default=None,
        help="Optional filename or stem of the model to display first",
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=default_template,
        help="Optional custom HTML viewer template path",
    )

    args = parser.parse_args()
    first_input = args.inputs[0]
    default_stem = first_input.name if first_input.is_dir() else first_input.stem
    output_path = args.output or first_input.parent / f"{default_stem}_viewer.html"
    title = args.title or (default_stem if len(args.inputs) == 1 else "3D CAD Workspace")

    try:
        bundle_glbs(args.inputs, output_path, args.template, title, active=args.active)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
