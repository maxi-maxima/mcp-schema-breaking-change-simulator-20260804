# mcp-schema-breaking-change-simulator-20260804

MCP tool schemas change quickly; client prompts and agent plans can break when required fields, enum values, or output shapes drift.

## Why now

MCP adoption is accelerating while Reddit/HN discussions keep highlighting security, context, and integration fragility. A preflight schema break simulator is immediately useful.

## Install and run

No third-party dependencies are required. Use Python 3.10+.

```bash
python src/mcp_schema_breaking_change_simulator.py --help
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format markdown
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
python src/mcp_schema_breaking_change_simulator.py examples/old_manifest.json examples/new_manifest.json --tool search_graph
python tests/test_cli.py
```

## Example

Sample input lives in `examples/`. Example command:

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json
```

To compare schemas embedded in MCP manifests, pass the tool name:

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_manifest.json examples/new_manifest.json --tool search_graph
```

To hand the compatibility work to an agent or maintainer, generate a compact repair prompt:

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
```

## Roadmap

- GitHub Action mode

## License

MIT
