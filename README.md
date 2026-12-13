# Cadence-MCP-AI-Skill

[English](README.en.md) · [连接指南](skills/cadence-mcp-ai-skill/references/setup.md) · [分析手册](skills/cadence-mcp-ai-skill/references/workflow.md) · [排错记录](skills/cadence-mcp-ai-skill/references/troubleshooting.md)

选一个网络，从 OrCAD Capture 的逻辑端口追到 Allegro PCB 的物理焊盘，查看走线在哪一层、拐了几次、用了多宽的线。适合学习参考设计和复核网络连接。

| 你要做的事 | 所需环境 | 能看到什么 |
|---|---|---|
| 检查已打开的设计 | Windows、Cadence、[BoomFlow MCP](https://github.com/boooomkoko/boomflow-cadence-mcp)、本地 Agent | 进程连接、原理图页、元件引脚、板层、网络及已有 DRC 标记 |
| 对照已保存的设计 | Windows、Cadence 原生工具、Python 3.11+ | 自包含 HTML，按网络切换原理图导线、PCB 直线、焊盘、过孔与长度表。可单独输入 DSN 或 BRD |

默认只读。没有自动改线、保存设计或全板 DRC 功能。离线报告可脱离 MCP 使用，需在有权使用的 Cadence 环境生成。

## 安装 Skill

在解压后的仓库根目录运行。安装器仅复制技能，遇到不同版本会停止。`--snippet` 单独输出 MCP 配置，不覆盖客户端设置。已接入 BoomFlow 的用户无需重复注册。

```powershell
python install.py codex --dry-run
python install.py codex
python install.py codex --snippet
```

可将 `codex` 替换为 `claude`、`cursor`、`gemini`、`kimi`、`opencode`、`cline`、`hermes` 或 `grok`。自定义技能父目录用 `--skills-dir`。首次使用请按[连接指南](skills/cadence-mcp-ai-skill/references/setup.md)安装上游服务并核对只读状态。

## 试试这样提问

> 使用 $cadence-mcp-ai-skill，只确认 OrCAD 和 Allegro 的 MCP 连接状态，不读取设计明细。

> 只读分析我提供的两份设计，按网络对照端口、焊盘、线宽和过孔。把直接观察和推测分开，生成本地报告。

## 不用 Agent，直接生成报告

在仓库根目录执行。将 `$env:CDSROOT` 设置为本地 Cadence 安装根目录。输入为自备的可信文件，使用未被占用的输出文件名。

```powershell
python skills/cadence-mcp-ai-skill/scripts/read_design.py --root "$env:CDSROOT" --dsn ..\sample.dsn --brd ..\sample.brd --out ..\network-review.html
```

报告包含设计数据。请在仓库之外保存，勿公开上传。脚本仅在临时副本上调用原生工具。网络名一致只表示候选关联，不能证明完整连通或设计正确。

## 验证范围

Codex 曾在 Windows、Cadence 24.1 和 BoomFlow v0.2.0 上完成双端实时只读查询。Capture 使用 Viewer 手动加载，Allegro 使用桥接重启命令恢复。未验证每种环境下的自动启动。其余 8 个客户端仅测试安装目录和配置生成。

运行 `python -m unittest discover -s tests -v` 可用合成数据测试，无需 Cadence。发布前参阅[隐私与发布清单](PUBLISHING.md)。

本项目独立于 Cadence 和 BoomFlow，原创代码与文档采用 [MIT 许可](LICENSE)。不分发商业软件、第三方服务程序或实际设计。
