# 连接与安装

## 先区分三个组件

- Skill 提供分析流程与本地读取脚本。`python install.py codex` 从仓库根目录安装。
- [BoomFlow 的发布页](https://github.com/boooomkoko/boomflow-cadence-mcp/releases)提供独立 MCP 服务。只用可信来源，对照发布页检查 SHA-256。项目不附带其二进制或桥接源码。
- Cadence 程序提供底层数据库访问。客户端、服务和编辑器应在同一 Windows 用户会话中工作。仅生成 HTML 可跳过 MCP 安装。

## 首次接入

先查是否已有服务。需要安装时先获授权并备份现有 pcbenv 中的 allegro.ilinit 和 Capture 的 capAutoLoad 配置。检查上游 `doctor` 输出中的目录，尤其是多版本安装。安装器有可能在未发现用户目录时写入系统目录。若范围不符合预期，使用上游说明里的手动加载方式。

在已下载、核验并按上游说明命名的程序目录执行以下 PowerShell 命令。

```powershell
$exe = (Resolve-Path .\boomflow-cadence-mcp.exe).Path
Get-FileHash $exe -Algorithm SHA256
$env:BOOMFLOW_MCP_NO_UPDATE_CHECK = '1'
& $exe doctor
& $exe install
$server = Join-Path $env:LOCALAPPDATA 'boomflow-cadence-mcp\bin\boomflow-cadence-mcp.exe'
codex mcp add boomflow-cadence --env BOOMFLOW_MCP_NO_UPDATE_CHECK=1 -- $server serve --readonly
codex mcp get boomflow-cadence
```

最后两行仅用于未注册的 Codex。其他客户端回到仓库目录，用 `python install.py kimi --snippet --server "$server"` 等生成配置。仅合并服务项，保留原配置。Codex 和 Grok 用 TOML，Hermes 用 YAML，OpenCode 用 mcp 本地命令数组，其余模板为 mcpServers JSON。客户端版本和配置位置可能不同。若已有同名服务，先检查启动参数，避免重复注册。

## 验收与退出

打开获授权的测试副本，等待弹窗处理完，刷新 Agent 后调用 `cadence_list_instances`。只看 `alive=true` 仍不足以证明能读数据库。需要实测时再读一项页面或板信息。`--readonly` 限制当前 MCP 服务，不能约束其他客户端或应用本身。工具列表仍可能展示写工具。保留本机访问边界，勿公开实例注册文件。

撤销时先关闭相关会话。仅针对本次安装的 Codex 项执行 `codex mcp remove boomflow-cadence`。如需移除桥接，先核对上游 uninstall 的作用范围并比对原备份。保留其他工具对启动文件的修改。
