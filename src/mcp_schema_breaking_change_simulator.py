#!/usr/bin/env python
import argparse
import json
import sys


def load_schema(path, tool=None):
    doc = json.load(open(path, encoding='utf-8'))
    if tool is None:
        return doc
    for item in doc.get('tools') or []:
        if item.get('name') == tool:
            schema = item.get('inputSchema') or item.get('input_schema') or item.get('schema')
            if schema is None:
                raise ValueError(f'tool {tool!r} has no input schema')
            return schema
    raise ValueError(f'tool {tool!r} not found in {path}')


def props(s):
    return set((s.get('properties') or {}).keys())


def required(s):
    return set(s.get('required') or [])


def enums(s):
    return {k: tuple(v.get('enum', [])) for k, v in (s.get('properties') or {}).items() if isinstance(v, dict) and 'enum' in v}


def enum_key(value):
    """Use JSON equality, including inside arrays and unordered objects."""
    if isinstance(value, dict):
        return 'object', frozenset((k, enum_key(v)) for k, v in value.items())
    if isinstance(value, list):
        return 'array', tuple(enum_key(v) for v in value)
    if isinstance(value, bool):
        return 'boolean', value  # In Python, True == 1 and False == 0.
    return value


def removed_enum_detail(old, new):
    removed = {enum_key(v): v for v in old}
    for value in new:
        removed.pop(enum_key(value), None)
    if not removed:
        return ''
    # Preserve the existing string-only report. Quote strings in mixed enums.
    if all(isinstance(v, str) and v for v in old + new):
        return ','.join(sorted(removed.values()))
    values = (json.dumps(v, sort_keys=True, separators=(',', ':')) for v in removed.values())
    return ','.join(sorted(values))


def issue_record(severity, kind, field, detail=''):
    return {'severity': severity, 'kind': kind, 'field': field, 'detail': detail}


def compare(old, new):
    issues = []
    oldp, newp = props(old), props(new)
    for f in sorted(oldp - newp):
        issues.append(issue_record('breaking', 'removed-field', f))
    for f in sorted((required(new) - required(old)) & oldp):
        issues.append(issue_record('breaking', 'new-required-field', f))
    for f in sorted(oldp & newp):
        ot = (old['properties'][f] or {}).get('type')
        nt = (new['properties'][f] or {}).get('type')
        if ot and nt and ot != nt:
            issues.append(issue_record('breaking', 'type-changed', f, f'{ot}->{nt}'))
    oe, ne = enums(old), enums(new)
    for f in sorted(set(oe) & set(ne)):
        removed = removed_enum_detail(oe[f], ne[f])
        if removed:
            issues.append(issue_record('breaking', 'enum-values-removed', f, removed))
    for f in sorted(newp - oldp):
        if f in required(new):
            issues.append(issue_record('breaking', 'added-required-field', f))
        else:
            issues.append(issue_record('safe', 'added-optional-field', f))
    return issues


def legacy_issue(issue):
    values = [issue['severity'], issue['kind'], issue['field']]
    if issue.get('detail'):
        values.append(issue['detail'])
    return tuple(values)


def summarize(issues):
    summary = {'breaking': 0, 'safe': 0, 'by_kind': {}}
    for issue in issues:
        summary[issue['severity']] = summary.get(issue['severity'], 0) + 1
        summary['by_kind'][issue['kind']] = summary['by_kind'].get(issue['kind'], 0) + 1
    return summary


def render_markdown(issues):
    summary = summarize(issues)
    lines = [
        '# MCP schema compatibility report',
        '',
        f"- Breaking changes: {summary.get('breaking', 0)}",
        f"- Safe changes: {summary.get('safe', 0)}",
        '',
        '| Severity | Kind | Field | Detail |',
        '| --- | --- | --- | --- |',
    ]
    for issue in issues:
        lines.append(f"| {issue['severity']} | {issue['kind']} | `{issue['field']}` | {issue.get('detail') or ''} |")
    if not issues:
        lines.append('| safe | no-change |  | No schema differences detected. |')
    return '\n'.join(lines)


def render_prompt(issues):
    summary = summarize(issues)
    lines = [
        'You are updating an MCP client, prompt, or tool-call fixture for a changed input schema.',
        '',
        f"Breaking changes: {summary.get('breaking', 0)}",
        f"Safe changes: {summary.get('safe', 0)}",
        '',
        'Required work:',
        '- Update every hard-coded tool call, example, test fixture, and prompt instruction that uses the old schema.',
        '- Preserve behavior for unchanged fields.',
        '- Add or update regression coverage for each breaking change below.',
        '',
        'Schema changes:',
    ]
    if not issues:
        lines.append('- No schema differences were detected.')
    for issue in issues:
        detail = f" ({issue['detail']})" if issue.get('detail') else ''
        lines.append(f"- {issue['severity']}: {issue['kind']} on `{issue['field']}`{detail}")
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser(description='Compare MCP JSON schemas and flag breaking changes before agents rely on them.')
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('--tool', help='extract this tool input schema from MCP manifests')
    p.add_argument('--json', action='store_true', help='emit legacy JSON output')
    p.add_argument('--format', choices=['text', 'json', 'markdown', 'prompt'], default='text', help='output format')
    a = p.parse_args()
    try:
        old = load_schema(a.old, a.tool)
        new = load_schema(a.new, a.tool)
    except ValueError as e:
        p.error(str(e))
    issues = compare(old, new)
    score = sum(1 for i in issues if i['severity'] == 'breaking')
    output_format = 'json' if a.json else a.format
    if output_format == 'json':
        print(json.dumps({'breaking_count': score, 'summary': summarize(issues), 'issues': [legacy_issue(i) for i in issues]}, indent=2))
    elif output_format == 'markdown':
        print(render_markdown(issues))
    elif output_format == 'prompt':
        print(render_prompt(issues))
    else:
        print(f'Breaking changes: {score}')
        for i in issues:
            values = [i['severity'], i['kind'], i['field']]
            if i.get('detail'):
                values.append(i['detail'])
            print(' - ' + ' | '.join(values))
    sys.exit(1 if score else 0)


if __name__ == '__main__':
    main()
