import subprocess, sys, pathlib, json
root=pathlib.Path(__file__).resolve().parents[1]
cmd=[sys.executable,str(root/'src'/'mcp_schema_breaking_change_simulator.py'),str(root/'examples'/'old_schema.json'),str(root/'examples'/'new_schema.json'),'--json']
p=subprocess.run(cmd,text=True,capture_output=True)
assert p.returncode==1
j=json.loads(p.stdout); assert j['breaking_count']>=2
manifest=[sys.executable,str(root/'src'/'mcp_schema_breaking_change_simulator.py'),str(root/'examples'/'old_manifest.json'),str(root/'examples'/'new_manifest.json'),'--tool','search_graph','--json']
mp=subprocess.run(manifest,text=True,capture_output=True)
assert mp.returncode==1
mj=json.loads(mp.stdout); assert any(i[1]=='removed-field' and i[2]=='limit' for i in mj['issues'])
missing=subprocess.run(manifest[:-2]+['missing_tool'],text=True,capture_output=True)
assert missing.returncode==2 and 'not found' in missing.stderr
print('ok mcp-schema-breaking-change-simulator')
