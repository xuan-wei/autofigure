#!/usr/bin/env python3
"""Generate AutoFigure diagrams and create editing-safe SVG/PNG copies."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


CONFIG_PATH = Path.home() / ".autofigure" / "config.yaml"


def load_user_config(path: Path = CONFIG_PATH) -> dict[str, str]:
    """Load a minimal key: value YAML config without requiring PyYAML."""
    if not path.exists():
        return {}

    config: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip().strip('"').strip("'")
        config[key.strip()] = value
    return config


def first_value(*values: str | None) -> str | None:
    for value in values:
        if value:
            return value
    return None


def read_description(args: argparse.Namespace) -> str:
    if args.description:
        return args.description
    if args.description_file:
        return Path(args.description_file).read_text(encoding="utf-8")
    raise SystemExit("Provide --description or --description-file.")


def strip_svg_filters(svg_text: str) -> str:
    return re.sub(r"\sfilter=(['\"])url\([^)]+\)\1", "", svg_text)


def copy_or_none(src: str | None, dst: Path) -> str | None:
    if not src:
        return None
    path = Path(src)
    if not path.exists():
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dst)
    return str(dst)


def render_svg(svg_path: Path, png_path: Path) -> bool:
    if sys.platform == "darwin" and shutil.which("sips"):
        result = subprocess.run(
            ["sips", "-s", "format", "png", str(svg_path), "--out", str(png_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        return result.returncode == 0 and png_path.exists()

    try:
        import cairosvg  # type: ignore

        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path))
        return png_path.exists()
    except Exception:
        return False


def build_parser() -> argparse.ArgumentParser:
    user_config = load_user_config()
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--description", help="Text description for text-to-figure generation.")
    source.add_argument("--description-file", help="UTF-8 text/Markdown file containing the description.")
    source.add_argument("--paper", help="PDF or Markdown paper path for generate_from_paper().")
    parser.add_argument(
        "--output-dir",
        default=first_value(os.getenv("AUTOFIGURE_OUTPUT_DIR"), user_config.get("output_dir"), "autofigure_output"),
    )
    parser.add_argument("--name", default="figure", help="Output filename stem.")
    parser.add_argument(
        "--provider",
        default=first_value(os.getenv("AUTOFIGURE_PROVIDER"), user_config.get("provider"), "openrouter"),
    )
    parser.add_argument(
        "--base-url",
        default=first_value(os.getenv("AUTOFIGURE_BASE_URL"), user_config.get("base_url")),
    )
    parser.add_argument(
        "--model",
        default=first_value(os.getenv("AUTOFIGURE_MODEL"), user_config.get("model")),
    )
    parser.add_argument(
        "--api-key",
        default=first_value(os.getenv("AUTOFIGURE_API_KEY"), user_config.get("api_key"), ""),
    )
    parser.add_argument("--topic", default="paper", choices=["paper", "survey", "blog", "textbook"])
    parser.add_argument("--format", default="svg", choices=["svg", "mxgraphxml", "mxgraph"])
    parser.add_argument(
        "--iterations",
        type=int,
        default=int(first_value(os.getenv("AUTOFIGURE_MAX_ITERATIONS"), user_config.get("max_iterations"), "5")),
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=float(first_value(os.getenv("AUTOFIGURE_QUALITY_THRESHOLD"), user_config.get("quality_threshold"), "9.0")),
    )
    parser.add_argument("--reference", action="append", default=[], help="Custom reference image path; repeatable.")
    parser.add_argument("--enhance", action="store_true", help="Enable AutoFigure image enhancement.")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if not args.api_key:
        print(
            "AutoFigure API key is required. Provide --api-key, export AUTOFIGURE_API_KEY, "
            f"or add api_key to {CONFIG_PATH}.",
            file=sys.stderr,
        )
        return 2

    try:
        from autofigure import AutoFigureAgent, Config
    except Exception as exc:
        print(f"Could not import autofigure: {exc}", file=sys.stderr)
        print("Install AutoFigure first, e.g. `pip install -e /path/to/AutoFigure`.", file=sys.stderr)
        return 2

    out_dir = Path(args.output_dir).resolve()
    work_dir = out_dir / "autofigure_work" / args.name
    work_dir.mkdir(parents=True, exist_ok=True)

    config = Config(
        generation_api_key=args.api_key,
        generation_provider=args.provider,
        generation_base_url=args.base_url,
        generation_model=args.model,
        max_iterations=args.iterations,
        quality_threshold=args.threshold,
        output_dir=str(work_dir),
        custom_references=args.reference or None,
    )
    agent = AutoFigureAgent(config)

    if args.paper:
        result = agent.generate_from_paper(
            paper_path=args.paper,
            max_iterations=args.iterations,
            output_format=args.format,
            enable_enhancement=args.enhance,
            custom_references=args.reference or None,
            output_dir=str(work_dir),
        )
    else:
        result = agent.generate(
            description=read_description(args),
            max_iterations=args.iterations,
            output_format=args.format,
            quality_threshold=args.threshold,
            enable_enhancement=args.enhance,
            custom_references=args.reference or None,
            output_dir=str(work_dir),
            topic=args.topic,
        )

    stem = out_dir / f"{args.name}_autofigure"
    svg_copy = copy_or_none(result.svg_path, stem.with_suffix(".svg"))
    png_copy = copy_or_none(result.preview_path, stem.with_suffix(".png"))
    mxgraph_copy = copy_or_none(result.mxgraph_path, stem.with_suffix(".drawio"))

    editable_svg = None
    editable_png = None
    if svg_copy:
        editable_svg_path = out_dir / f"{args.name}_autofigure_editable.svg"
        editable_svg_path.write_text(
            strip_svg_filters(Path(svg_copy).read_text(encoding="utf-8")),
            encoding="utf-8",
        )
        editable_svg = str(editable_svg_path)
        editable_png_path = out_dir / f"{args.name}_autofigure_editable.png"
        if render_svg(editable_svg_path, editable_png_path):
            editable_png = str(editable_png_path)

    meta = {
        "success": result.success,
        "error": result.error,
        "final_score": result.final_score,
        "iterations_used": result.iterations_used,
        "svg": svg_copy,
        "png": png_copy,
        "editable_svg": editable_svg,
        "editable_png": editable_png,
        "mxgraph": mxgraph_copy,
        "enhanced_paths": result.enhanced_paths,
        "work_dir": str(work_dir),
    }
    meta_path = out_dir / f"{args.name}_autofigure_meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())
