# mcp-schema-breaking-change-simulator-20260804

## 解决的痛点

MCP 工具 schema 快速变化，新增必填字段或 enum 收缩会让 Agent 调用突然失败。

## 为什么现在值得做

MCP adoption is accelerating while Reddit/HN discussions keep highlighting security, context, and integration fragility. A preflight schema break simulator is immediately useful.

## 安装与运行

无需第三方依赖，使用 Python 3.10+。

```bash
python src/mcp_schema_breaking_change_simulator.py --help
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format markdown
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
python src/mcp_schema_breaking_change_simulator.py examples/old_manifest.json examples/new_manifest.json --tool search_graph
python tests/test_cli.py
```

## 示例

示例输入位于 `examples/`，可运行：

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json
```

如果 schema 嵌在 MCP manifest 中，可以传入工具名：

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_manifest.json examples/new_manifest.json --tool search_graph
```

如果要把兼容性修复交给 Agent 或维护者，可以生成简洁修复提示词：

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
```

## 路线图

- GitHub Action mode

## 许可证

MIT
