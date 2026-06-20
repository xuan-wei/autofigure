---
name: autofigure
description: Generate, refine, post-process, and troubleshoot AutoFigure scientific diagrams. Use when Codex needs to create editable SVG or draw.io/mxGraph figures from text, Markdown, or PDFs with ResearAI/AutoFigure; configure OpenAI-compatible providers, base URLs, models, custom references, quality thresholds, and output directories; export PNG previews; or fix SVG compatibility issues in Inkscape, PowerPoint, Word, and publication workflows.
---

# AutoFigure

Use AutoFigure for publication-style diagrams when the user wants editable vector output rather than bitmap image generation. AutoFigure calls an LLM to write SVG or mxGraph XML, evaluates/refines the result, and renders a PNG preview.

## Authentication

AutoFigure generation requires an API key. Before running the SDK, check for `AUTOFIGURE_API_KEY` or an explicit `--api-key` value. If neither is available, stop and ask the user to provide an API key or export `AUTOFIGURE_API_KEY`; do not silently fall back to hand-written SVG when the user asked to use AutoFigure.

Resolution order:

1. `--api-key` script flag
2. `AUTOFIGURE_API_KEY` environment variable
3. `~/.autofigure/config.yaml`
4. User input in the current conversation

For OpenAI-compatible gateways, also ask for or infer `AUTOFIGURE_BASE_URL`, `AUTOFIGURE_MODEL`, and `AUTOFIGURE_PROVIDER=openrouter`.

The user config file may contain:

```yaml
api_key: "..."
base_url: "http://host:port/v1"
model: "gpt-4o"
provider: "openrouter"
max_iterations: 2
quality_threshold: 8.0
```

To create the config interactively, run:

```bash
python3 /path/to/autofigure/scripts/configure_autofigure.py \
  --base-url "http://host:port/v1" \
  --model "gpt-4o" \
  --provider "openrouter"
```

Use `--show` to inspect the config with the API key masked.

## Core Workflow

1. Prefer the Python SDK for repeatable generation. Use the web UI only when the user asks for interactive editing.
2. Collect or infer: figure description, output directory, filename stem, provider/base URL/model, iteration count, quality threshold, topic (`paper`, `survey`, `blog`, `textbook`), and optional reference images.
3. Keep API keys out of final answers. Read them from command flags, environment variables, `~/.autofigure/config.yaml`, or user-provided runtime context.
4. Generate SVG first. Also produce a PNG preview and an Inkscape/PPT-safe editable SVG copy.
5. Inspect the PNG visually before reporting completion. Check for cropped content, placeholder text, missing Chinese glyphs, unreadable labels, and overlap.

## Recommended Script

Use `scripts/generate_autofigure.py` for SDK generation and post-processing:

```bash
AUTOFIGURE_API_KEY="..." \
AUTOFIGURE_BASE_URL="http://host:port/v1" \
AUTOFIGURE_MODEL="gpt-4o" \
AUTOFIGURE_PROVIDER="openrouter" \
python3 /path/to/autofigure/scripts/generate_autofigure.py \
  --description-file prompt.md \
  --output-dir figs \
  --name fig4-1_paradigm \
  --topic textbook \
  --iterations 2 \
  --threshold 8.0
```

The script writes:

- `<name>_autofigure.svg`: original SVG
- `<name>_autofigure.png`: rendered preview
- `<name>_autofigure_editable.svg`: filter-free SVG for Inkscape/PPT
- `<name>_autofigure_editable.png`: rendered editable preview
- `<name>_autofigure_meta.json`: result metadata

Read `references/autofigure-usage.md` when installing AutoFigure, using paper-to-figure, enabling enhancement, starting the web UI, or troubleshooting rendering.

## Provider Guidance

- For OpenAI-compatible gateways, set `generation_provider="openrouter"` / `AUTOFIGURE_PROVIDER="openrouter"` and pass the custom `generation_base_url` / `AUTOFIGURE_BASE_URL`. Include `/v1` when the gateway expects OpenAI-style routes. Do not set `openai`: AutoFigure currently recognizes `openrouter`, `bianxie`, and `gemini`, and `openrouter` is the OpenAI-compatible path.
- Use text/chat models for SVG generation. Image models are only for optional enhancement, not the core diagram creation.
- Use `custom_references` when matching a local visual style. Provide absolute or workspace-relative PNG/SVG paths.

## SVG Compatibility Rules

Always create a compatibility copy for editing:

- Remove `filter="url(...)"` attributes; Inkscape and PowerPoint may hide entire groups with SVG filters.
- Avoid relying on PowerPoint `Convert to Graphics` for Chinese text. It may recalculate font size, line height, and baselines.
- For Word or final publication drafts, use PNG for maximum stability, or insert SVG without converting when vector output is required.
- On macOS, prefer `sips -s format png input.svg --out output.png` for simple SVG-to-PNG conversion. If CairoSVG works in the environment, it is also acceptable.

## Validation Checklist

- Generated files exist and are non-empty.
- SVG parses as XML.
- PNG dimensions are reasonable and not square-cropped accidentally.
- No visible `placeholder`, `Stage Icon`, `[icon]`, or English filler unless requested.
- Inkscape/PPT-safe editable SVG has zero `filter="url(...)"` attributes.
- Final answer includes paths to the recommended files and notes any generation or rendering limitation.
