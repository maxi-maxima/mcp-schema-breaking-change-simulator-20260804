import subprocess, sys, pathlib, json
root=pathlib.Path(__file__).resolve().parents[1]
cmd=[sys.executable,str(root/'src'/'mcp_schema_breaking_change_simulator.py'),str(root/'examples'/'old_schema.json'),str(root/'examples'/'new_schema.json'),'--json']
p=subprocess.run(cmd,text=True,capture_output=True)
assert p.returncode==1
j=json.loads(p.stdout); assert j['breaking_count']>=2
print('ok mcp-schema-breaking-change-simulator')
