#!/usr/bin/env python
import argparse, json, sys

def load_schema(path, tool=None):
    doc=json.load(open(path,encoding='utf-8'))
    if tool is None: return doc
    for item in doc.get('tools') or []:
        if item.get('name')==tool:
            schema=item.get('inputSchema') or item.get('input_schema') or item.get('schema')
            if schema is None: raise ValueError(f'tool {tool!r} has no input schema')
            return schema
    raise ValueError(f'tool {tool!r} not found in {path}')

def props(s): return set((s.get('properties') or {}).keys())
def required(s): return set(s.get('required') or [])
def enums(s):
    return {k: tuple(v.get('enum',[])) for k,v in (s.get('properties') or {}).items() if isinstance(v,dict) and 'enum' in v}

def compare(old, new):
    issues=[]
    oldp,newp=props(old),props(new)
    for f in sorted(oldp-newp): issues.append(('breaking','removed-field',f))
    for f in sorted((required(new)-required(old)) & oldp): issues.append(('breaking','new-required-field',f))
    for f in sorted(oldp & newp):
        ot=(old['properties'][f] or {}).get('type'); nt=(new['properties'][f] or {}).get('type')
        if ot and nt and ot!=nt: issues.append(('breaking','type-changed',f,f'{ot}->{nt}'))
    oe,ne=enums(old),enums(new)
    for f in sorted(set(oe)&set(ne)):
        removed=set(oe[f])-set(ne[f])
        if removed: issues.append(('breaking','enum-values-removed',f,','.join(sorted(removed))))
    for f in sorted(newp-oldp): issues.append(('safe','added-optional-field',f) if f not in required(new) else ('breaking','added-required-field',f))
    return issues

def main():
 p=argparse.ArgumentParser(description='Compare MCP JSON schemas and flag breaking changes before agents rely on them.')
 p.add_argument('old'); p.add_argument('new'); p.add_argument('--tool',help='extract this tool input schema from MCP manifests'); p.add_argument('--json', action='store_true')
 a=p.parse_args()
 try: old=load_schema(a.old,a.tool); new=load_schema(a.new,a.tool)
 except ValueError as e: p.error(str(e))
 issues=compare(old,new); score=sum(1 for i in issues if i[0]=='breaking')
 if a.json: print(json.dumps({'breaking_count':score,'issues':issues}, indent=2))
 else:
  print(f'Breaking changes: {score}')
  for i in issues: print(' - '+' | '.join(i))
 sys.exit(1 if score else 0)
if __name__=='__main__': main()
