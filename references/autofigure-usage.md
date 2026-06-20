# AutoFigure Usage Notes

## What AutoFigure Does

ResearAI/AutoFigure generates scientific figures from text descriptions or papers. The core loop is: generate SVG or mxGraph XML, evaluate the figure, refine until the quality threshold or iteration limit is reached, then render a PNG preview. It supports text-to-figure, paper-to-figure, optional image enhancement, custom reference figures, and a local web interface.

Primary SDK entry points:

```python
from autofigure import AutoFigureAgent, Config

config = Config(
    generation_api_key="...",
    generation_provider="openrouter",
    generation_base_url="http://host:port/v1",
    generation_model="gpt-4o",
    output_dir="./autofigure_output",
)
agent = AutoFigureAgent(config)
result = agent.generate(
    description="A flowchart showing ...",
    max_iterations=5,
    output_format="svg",
    quality_threshold=9.0,
    custom_references=["style.png"],
    topic="paper",
)
```

For paper inputs:

```python
result = agent.generate_from_paper(
    paper_path="./paper.pdf",
    max_iterations=5,
    output_format="svg",
)
```

Supported `output_format` values are `svg` and `mxgraphxml` (`mxgraph` is normalized to `mxgraphxml`). Result objects expose `success`, `svg_path`, `mxgraph_path`, `preview_path`, `enhanced_paths`, `final_score`, `iterations_used`, `methodology_text`, and `error`.

## Installation

Preferred install from the repository:

```bash
git clone https://github.com/ResearAI/AutoFigure.git
cd AutoFigure
pip install -e .
playwright install chromium
```

Dependencies include `openai`, `Pillow`, `requests`, `cairosvg`, `google-genai`, and `anthropic`. PDF and web features have extra dependencies. If `cairosvg` fails on macOS because native Cairo is missing, use `sips` as a practical SVG-to-PNG fallback.

## Environment Variables

AutoFigure's `Config.from_env()` reads:

- `AUTOFIGURE_API_KEY`
- `AUTOFIGURE_BASE_URL`
- `AUTOFIGURE_MODEL`
- `AUTOFIGURE_PROVIDER`
- `AUTOFIGURE_METHODOLOGY_API_KEY`
- `AUTOFIGURE_ENHANCEMENT_API_KEY`
- `AUTOFIGURE_ENHANCEMENT_PROVIDER`
- `AUTOFIGURE_ENHANCEMENT_MODEL`
- `AUTOFIGURE_ENHANCEMENT_BASE_URL`
- `AUTOFIGURE_ENHANCEMENT_INPUT_TYPE`
- `AUTOFIGURE_ART_STYLE`
- `AUTOFIGURE_MAX_ITERATIONS`
- `AUTOFIGURE_QUALITY_THRESHOLD`
- `AUTOFIGURE_OUTPUT_DIR`

Do not store API keys in skill files, prompts, generated scripts, or final answers.

Provider note: AutoFigure currently recognizes `openrouter`, `bianxie`, and `gemini`. For an OpenAI-compatible gateway, still use `AUTOFIGURE_PROVIDER=openrouter` and set `AUTOFIGURE_BASE_URL` to the gateway URL, usually ending in `/v1`. Do not use `AUTOFIGURE_PROVIDER=openai` unless the AutoFigure project adds that provider in a future version.

The skill wrapper also reads `~/.autofigure/config.yaml`, similar to MinerU's local config pattern. Authentication is required for real AutoFigure generation. Resolution order is `--api-key` flag > `AUTOFIGURE_API_KEY` env > `~/.autofigure/config.yaml` > user-provided key in the active conversation. If no key is available, ask the user for one and stop; do not describe hand-written SVG generation as AutoFigure output.

Example `~/.autofigure/config.yaml`:

```yaml
api_key: "..."
base_url: "http://host:port/v1"
model: "gpt-4o"
provider: "openrouter"
max_iterations: 2
quality_threshold: 8.0
output_dir: "autofigure_output"
```

Create or inspect this config with the bundled helper:

```bash
python3 /path/to/autofigure/scripts/configure_autofigure.py \
  --base-url "http://host:port/v1" \
  --model "gpt-4o" \
  --provider "openrouter"

python3 /path/to/autofigure/scripts/configure_autofigure.py --show
```

The helper saves the file with permission `0600` and masks `api_key` when showing config.

Example request to the user:

```text
I need an AutoFigure API key before I can run the SDK. Please provide one for this session, or run:
export AUTOFIGURE_API_KEY="..."
export AUTOFIGURE_BASE_URL="http://host:port/v1"
export AUTOFIGURE_MODEL="gpt-4o"
export AUTOFIGURE_PROVIDER="openrouter"
```

## Web Interface

The repository includes `start.sh`, which starts a Flask backend and Next.js frontend. The upstream script states localhost-only access and defaults to backend port `8796` and frontend port `6002`. Do not change it to `0.0.0.0` unless the user explicitly requests LAN access and understands the security implication.

## Prompting For Chinese Textbook Diagrams

For Chinese publication figures, include constraints in the description:

- All visible labels must be Chinese unless a technical English term is intentionally included.
- No placeholder text, icon labels, or image-description prose.
- Use stable margins, balanced spacing, and large readable labels.
- Prefer rectangles, arrows, loops, and concise bullet labels.
- Avoid SVG filters, clipping, masks, and complex effects when editability is important.

## Post-Processing

Create an editable copy by removing SVG filter attributes:

```bash
perl -0pi -e 's/\\sfilter="url\\([^"]+\\)"//g' figure_editable.svg
```

PowerPoint conversion caveat: `Convert to Graphics` may reinterpret SVG `<text>` and change Chinese font sizes. If exact appearance matters, edit text in Inkscape and export PNG. If PowerPoint editability is required but text fidelity matters more than text editability, convert text to paths in Inkscape before importing.

## Rendering Checks

Check the rendered PNG before delivery. Watch for:

- missing groups caused by SVG filters,
- cropped canvas or square previews,
- hidden background cards,
- text overlap after conversion,
- Chinese glyph substitution,
- low contrast or too-small labels.
