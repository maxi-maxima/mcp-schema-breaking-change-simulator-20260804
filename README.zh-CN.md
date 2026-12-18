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

如果新旧 schema 的同一个顶层字段都声明了 `enum`，工具会把删除的值列入 `enum-values-removed`。例如，从 `[true, 1]` 改成 `[1]` 会报告删除了 `true`，退出码为 1。比较遵循 [JSON Schema 的相等规则](https://json-schema.org/draft/2020-12/json-schema-core#section-4.2.2)，对象的键顺序不影响结果，`1` 和 `1.0` 视为相等，数组的元素顺序会影响结果。

在脚本中可使用 `--format json`。退出码 0 表示本次检查没有发现破坏性变更，退出码 1 表示报告中至少有一项破坏性变更。

如果要把兼容性修复交给 Agent 或维护者，可以生成简洁修复提示词：

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
```

## 路线图

- GitHub Action mode

## 许可证

MIT
