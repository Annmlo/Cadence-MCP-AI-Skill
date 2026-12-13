# Cadence-MCP-AI-Skill

[中文](README.md) · [Setup](skills/cadence-mcp-ai-skill/references/setup.md) · [Troubleshooting](skills/cadence-mcp-ai-skill/references/troubleshooting.md)

Inspect OrCAD Capture and Allegro PCB Editor through [BoomFlow MCP](https://github.com/boooomkoko/boomflow-cadence-mcp) in read-only mode. An independent local reader compares saved DSN and BRD files in a browser, highlighting individual nets, pads, vias and straight copper segments.

## Quick start

On Windows with Python 3.11+, run from the repository root.

```powershell
python install.py codex
python install.py codex --snippet
```

The installer copies the skill only. Choose `codex`, `claude`, `cursor`, `gemini`, `kimi`, `opencode`, `cline`, `hermes` or `grok`. Override the parent folder with `--skills-dir`. Use a trusted upstream release and review its installation hooks before running `boomflow-cadence-mcp install`. Add the generated server entry to your client, using `--snippet --server` with a local executable path if needed. Never publish that path. Start the editors and ask the agent to list instances, verify `readOnly=true` and inspect only the intended example. Detailed guidance is in Chinese. Ask the agent to respond in your language.

## Local HTML report

Requires a licensed Cadence installation with Extracta and the Capture Tcl export tools. Set CDSROOT to the installation root. Use trusted input files and a new output filename outside the repository. Either input can be omitted.

```powershell
python skills/cadence-mcp-ai-skill/scripts/read_design.py --root "$env:CDSROOT" --dsn ..\sample.dsn --brd ..\sample.brd --out ..\review.html
```

Reports contain design data. Never publish them without clearance. Matching uses exact net names. The viewer shows scalar wires on the first associated page and totals positive-width straight etch segments only. It omits arcs, planes and via depth. It does not edit boards or certify connectivity.

Codex was tested with Cadence 24.1 and BoomFlow 0.2.0 using manual bridge recovery. Other clients have offline profile tests only. Run `python -m unittest discover -s tests -v` for synthetic tests. Distributed under the [MIT license](LICENSE). Third-party applications and real designs are excluded.
