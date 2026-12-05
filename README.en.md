# image2-api

<!-- techdou-show:begin -->

[简体中文](README.md)

![Image 2 API project illustration](.github/readme/techdou-show.webp)

<!-- techdou-show:end -->

Generate or edit images through a configured OpenAI-compatible Images API. Review prompts and request plans offline before submitting them through the command line or the optional Model Context Protocol (MCP) server. PNG is the default still-image format. A compatible provider also enables native GIF and editable SVG output.

[Skill instructions](SKILL.md) · [Example prompt brief](examples/briefs/logo-mark.json) · [Project cover prompt](examples/briefs/open-source-project-hero.json) · [Changelog](CHANGELOG.md)

## Install and configure

Use Python 3.10 or later. Prompt review, dry runs, and local configuration checks run offline. Live requests need a reachable API and valid credentials.

~~~bash
git clone https://github.com/techdou/image2-api.git
cd image2-api
python -m pip install -r requirements.txt
cp .env.example .env
~~~

In Windows PowerShell, use `Copy-Item .env.example .env`. Set `IMAGE_API_BASE_URL`, `IMAGE_API_KEY`, and the model your provider actually exposes in your local `.env`. Set `IMAGE_API_MODEL_FAMILY` for a provider alias. Non-empty shell values take precedence, while blank values allow settings to fall back to subsequent `.env` files or defaults. See [multi-provider configuration](references/api-compatibility.md#multi-provider-fallback).

~~~bash
python scripts/doctor.py --json
~~~

This command checks local configuration. To test the live connection, `python scripts/doctor.py --probe` sends one low-quality image request and may incur a charge.

## Command-line usage

Run these commands from the repository root. Review the model, format, and parameters in the offline request plan before removing `--dry-run` to submit it.

### Compile and review a prompt

~~~bash
python scripts/build_prompt.py --brief examples/briefs/logo-mark.json --output output/prompt.txt
python scripts/prompt_doctor.py --prompt-file output/prompt.txt --profile logo
~~~

Pass the reviewed prompt to the generator with `--prompt-file output/prompt.txt`. See the [prompt brief schema](references/prompt-brief-schema.md) for the supported fields.

### Generate the default PNG

~~~bash
python scripts/generate_image.py \
  --prompt "Warm ivory background with a simple coffee-bean illustration." \
  --dry-run --json
~~~

### Edit an image

~~~bash
python scripts/edit_image.py --image input.png \
  --prompt "Keep the subject and composition. Change the background to warm ivory." \
  --dry-run --json
~~~

Repeat `--image` in reference order, with the primary image first. Use `--mask` to specify an editing region. For a transparent background, use PNG or WebP with `--background transparent`.

### Generate a native GIF

~~~bash
python scripts/generate_image.py --model gpt-image-2.6-flare \
  --output-format gif --frame-count 9 --frame-duration-ms 200 \
  --prompt "A coffee-bean mascot waves once and returns to its starting pose. Fixed camera, seamless loop." \
  --dry-run --json
~~~

To animate a still reference, use `edit_image.py --image input.png` with the same GIF parameters. GIF edits take references without a mask. See [GIF output and frame options](references/api-compatibility.md#animated-gif-output).

### Export an editable SVG

~~~bash
python scripts/generate_image.py --model gpt-image-2.6-sunburst \
  --output-format svg \
  --prompt "Draw a coffee-bean logo with editable paths and two flat colors." \
  --dry-run --json
~~~

Native SVG generation returns one output at a time. The edit endpoint accepts references and offers other formats. SVG requires a generation endpoint and a project or relay that supports the model and format. See [native SVG output](references/api-compatibility.md#native-svg-output).

## Install as an Agent Skill

~~~bash
python scripts/install_skill.py --target codex --scope user
~~~

The user-level Codex install goes to `~/.agents/skills/image2-api/`. Configure the local `.env` inside the installation or pass the environment variables through the host. For a project install, use `--scope project --project-dir /path/to/project`. See [integration](references/integration.md), [agent routing](references/agent-routing.md), and [troubleshooting](references/troubleshooting.md).

## Connect an MCP client

~~~bash
python -m pip install "mcp>=1.29,<3"
~~~

Register the server in a client that supports stdio. Replace the script path with its absolute path. If you installed the dependencies in a virtual environment, point `command` at that environment’s Python.

~~~json
{
  "image2-api": {
    "type": "stdio",
    "command": "python",
    "args": ["/absolute/path/to/image2-api/mcp_server.py"]
  }
}
~~~

| Tool | Purpose |
| --- | --- |
| `generate_image` | Generate PNG, JPEG, WebP, GIF, or SVG from text |
| `edit_image` | Edit an image, use visual references, or animate a reference into a GIF |
| `check_prompt` | Review an existing prompt offline |
| `diagnose_api` | Inspect local provider configuration offline |

Generation and editing accept `dry_run=true`. The run directory contains request plans, response summaries, and output records. The default is `output/` for the command line and `~/.agents/image2-api-output/` for MCP. Local logs can contain prompts and reference paths.

## Repository files and privacy

- [SKILL.md](SKILL.md) and `agents/` contain skill instructions and public agent metadata.
- [mcp_server.py](mcp_server.py) and [scripts/](scripts/) contain the MCP server, command-line tools, and shared implementation.
- [assets/](assets/) and [examples/](examples/) contain the structured prompt schema and public examples. [references/](references/) contains the public guides.
- [tests/](tests/) and [evals/](evals/) contain offline tests and routing evaluations. [.env.example](.env.example) contains placeholders.
- Keep real credentials, private settings, internal documents, and run records local. [The ignore rules](.gitignore) cover `internal/`, developer-tool configuration, and generated files. Review new public Markdown before adding it to the allowlist, and check `git diff --cached` before committing.

## Validate offline

~~~bash
python scripts/validate_skill.py
python -m unittest discover -s tests -v
python scripts/smoke_test.py
~~~

The smoke test uses a local mock API. With the official Agent Skills validator installed, you can also run `skills-ref validate "$PWD"`. See the [agent routing evaluation cases](evals/README.md).

## License

[MIT](LICENSE). See [Sources](references/sources.md) for the API and prompt references.
