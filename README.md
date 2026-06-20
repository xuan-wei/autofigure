# AutoFigure Codex Skill

A Codex skill for generating editable scientific figures with [ResearAI/AutoFigure](https://github.com/ResearAI/AutoFigure). It helps Codex call the AutoFigure SDK, produce SVG/PNG outputs, create Inkscape/PowerPoint-friendly SVG copies, and manage API configuration.

## Install

Clone this repository into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/xuan-wei/autofigure.git ~/.codex/skills/autofigure
```

Restart Codex, then invoke the skill in a prompt:

```text
Use $autofigure to generate an editable textbook figure from this description.
```

## Install AutoFigure SDK

This skill is a Codex wrapper. It still requires the upstream AutoFigure package:

```bash
git clone https://github.com/ResearAI/AutoFigure.git
cd AutoFigure
pip install -e .
```

If you use paper-to-figure or the web interface, also install the upstream optional dependencies described in the AutoFigure repository.

## Configure API

Create a local config file:

```bash
python3 ~/.codex/skills/autofigure/scripts/configure_autofigure.py \
  --base-url "http://host:port/v1" \
  --model "gpt-4o" \
  --provider "openrouter"
```

The helper prompts for your API key and writes:

```text
~/.autofigure/config.yaml
```

The config is saved with file permission `0600`, and `--show` masks the key:

```bash
python3 ~/.codex/skills/autofigure/scripts/configure_autofigure.py --show
```

Resolution order:

```text
--api-key flag > AUTOFIGURE_API_KEY env > ~/.autofigure/config.yaml > current conversation
```

For OpenAI-compatible gateways, use `provider: openrouter` and set `base_url` to the gateway URL, usually ending in `/v1`.

## Direct Script Usage

```bash
python3 ~/.codex/skills/autofigure/scripts/generate_autofigure.py \
  --description-file prompt.md \
  --output-dir figs \
  --name fig_example \
  --topic textbook \
  --iterations 2 \
  --threshold 8.0
```

Outputs include:

- `*_autofigure.svg`
- `*_autofigure.png`
- `*_autofigure_editable.svg`
- `*_autofigure_editable.png`
- `*_autofigure_meta.json`

## Notes

- The core generation model is a text/chat model that writes SVG or mxGraph XML.
- Image models are only for optional enhancement.
- The editable SVG copy strips SVG filters because Inkscape and PowerPoint may hide groups that use filter effects.
- Do not commit API keys or `~/.autofigure/config.yaml`.
