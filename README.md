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

When a top-level property has an `enum` in both schemas, the report lists removed values as `enum-values-removed`. For example, narrowing `[true, 1]` to `[1]` removes `true` and exits with code 1. The check follows [JSON Schema equality](https://json-schema.org/draft/2020-12/json-schema-core#section-4.2.2). Object key order and the difference between `1` and `1.0` do not matter. Array order does.

Use `--format json` in scripts. Exit code 0 means the check found no breaking changes. Exit code 1 means the report contains at least one breaking change.

To hand the compatibility work to an agent or maintainer, generate a compact repair prompt:

```bash
python src/mcp_schema_breaking_change_simulator.py examples/old_schema.json examples/new_schema.json --format prompt
```

## Roadmap

- GitHub Action mode

## License

MIT
