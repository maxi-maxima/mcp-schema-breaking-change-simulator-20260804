import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
cli = [sys.executable, str(root / 'src' / 'mcp_schema_breaking_change_simulator.py')]
cmd = cli + [str(root / 'examples' / 'old_schema.json'), str(root / 'examples' / 'new_schema.json'), '--json']
p = subprocess.run(cmd, text=True, capture_output=True)
assert p.returncode == 1
j = json.loads(p.stdout)
assert j['breaking_count'] >= 2
assert j['summary']['breaking'] == j['breaking_count']
assert j['summary']['by_kind']['removed-field'] >= 1

manifest = cli + [
    str(root / 'examples' / 'old_manifest.json'),
    str(root / 'examples' / 'new_manifest.json'),
    '--tool',
    'search_graph',
    '--json',
]
mp = subprocess.run(manifest, text=True, capture_output=True)
assert mp.returncode == 1
mj = json.loads(mp.stdout)
assert any(i[1] == 'removed-field' and i[2] == 'limit' for i in mj['issues'])

markdown_cmd = cli + [str(root / 'examples' / 'old_schema.json'), str(root / 'examples' / 'new_schema.json'), '--format', 'markdown']
markdown = subprocess.run(markdown_cmd, text=True, capture_output=True)
assert markdown.returncode == 1
assert '# MCP schema compatibility report' in markdown.stdout
assert '| breaking | removed-field |' in markdown.stdout

prompt_cmd = cli + [str(root / 'examples' / 'old_schema.json'), str(root / 'examples' / 'new_schema.json'), '--format', 'prompt']
prompt = subprocess.run(prompt_cmd, text=True, capture_output=True)
assert prompt.returncode == 1
assert 'You are updating an MCP client' in prompt.stdout
assert 'Add or update regression coverage' in prompt.stdout
assert 'breaking: removed-field on `limit`' in prompt.stdout

missing = subprocess.run(manifest[:-2] + ['missing_tool'], text=True, capture_output=True)
assert missing.returncode == 2 and 'not found' in missing.stderr
print('ok mcp-schema-breaking-change-simulator')
