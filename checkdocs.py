"""Local handoff 18.6 checks for the JSON subset of YAML."""
import datetime, json, re

def require(value):
    if not value:
        raise ValueError("Invalid production documentation")

def check(root):
    require((root/'index.md').read_text(encoding="utf8").startswith('---\nokf_version: "0.2"\n---'))
    dates = [datetime.date.fromisoformat(x) for x in re.findall(r'^## (.+)$',(root/"log.md").read_text(encoding="utf8"),re.M)]
    require(dates and dates==sorted(dates, reverse=True))
    for folder in [root]+[p for p in root.rglob('*') if p.is_dir()]:
        require((folder/'index.md').exists())
    for path in root.rglob('*.md'):
        text = path.read_text(encoding="utf8")
        for target in re.findall(r'\]\(([^)]+)\)', text):
            require((path.parent/target).exists())
        if path.name in ('index.md','log.md'):
            continue
        require(path.name in (path.parent/'index.md').read_text(encoding="utf8"))
        head, data, body = text.split('---',2)
        require(not head and body.strip())
        fields=json.loads(data)
        require(fields.get('type') in ['System','Term','Fact','Runbook','Decision'])
        require(fields.get('title') and fields.get('description') and fields.get('generated',{}).get('by'))
        require(datetime.datetime.fromisoformat(fields['generated'].get('at','')).tzinfo)
        for value in re.findall(r'"(?:at|stale_after)"\s*:\s*"([^"]+)"', data):
            require(datetime.datetime.fromisoformat(value).tzinfo)
        require(set(re.findall(r'\[\^(.+?)\]',body)) <= {x['id'] for x in fields.get('sources',[])})
