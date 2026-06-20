#!/usr/bin/env python3
"""Create or inspect ~/.autofigure/config.yaml for the AutoFigure skill."""

from __future__ import annotations

import argparse
import getpass
from pathlib import Path


CONFIG_PATH = Path.home() / ".autofigure" / "config.yaml"


def mask(value: str) -> str:
    if len(value) <= 8:
        return "*" * len(value)
    return value[:4] + "*" * (len(value) - 8) + value[-4:]


def load_config(path: Path = CONFIG_PATH) -> dict[str, str]:
    if not path.exists():
        return {}
    config: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        config[key.strip()] = value.strip().strip('"').strip("'")
    return config


def write_config(config: dict[str, str], path: Path = CONFIG_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f'api_key: "{config["api_key"]}"',
        f'base_url: "{config["base_url"]}"',
        f'model: "{config["model"]}"',
        f'provider: "{config["provider"]}"',
        f'max_iterations: {config["max_iterations"]}',
        f'quality_threshold: {config["quality_threshold"]}',
        f'output_dir: "{config["output_dir"]}"',
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    path.chmod(0o600)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-key", help="API key. If omitted, prompt securely.")
    parser.add_argument("--base-url", default="", help="OpenAI-compatible base URL, often ending in /v1.")
    parser.add_argument("--model", default="gpt-4o")
    parser.add_argument("--provider", default="openrouter")
    parser.add_argument("--max-iterations", default="2")
    parser.add_argument("--quality-threshold", default="8.0")
    parser.add_argument("--output-dir", default="autofigure_output")
    parser.add_argument("--show", action="store_true", help="Show current config with masked key.")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if args.show:
        config = load_config()
        if not config:
            print(f"No config found at {CONFIG_PATH}")
            return 1
        for key, value in config.items():
            shown = mask(value) if key == "api_key" else value
            print(f"{key}: {shown}")
        return 0

    api_key = args.api_key or getpass.getpass("AutoFigure API key: ")
    if not api_key:
        print("No API key provided.")
        return 2

    write_config(
        {
            "api_key": api_key,
            "base_url": args.base_url,
            "model": args.model,
            "provider": args.provider,
            "max_iterations": str(args.max_iterations),
            "quality_threshold": str(args.quality_threshold),
            "output_dir": args.output_dir,
        }
    )
    print(f"Wrote {CONFIG_PATH}")
    print("API key saved with file permission 0600.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
