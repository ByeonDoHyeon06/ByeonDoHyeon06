import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

today = dt.datetime.now(dt.timezone.utc).date()
start = today - dt.timedelta(days=30)
query = """query($login:String!, $from:DateTime!, $to:DateTime!) {
 user(login:$login) { contributionsCollection(from:$from,to:$to) {
 contributionCalendar { weeks { contributionDays { date contributionCount } } }
 } }
}"""
variables = {"login": "ByeonDoHyeon06", "from": start.isoformat()+"T00:00:00Z", "to": today.isoformat()+"T23:59:59Z"}
request = Request("https://api.github.com/graphql", data=json.dumps({"query":query,"variables":variables}).encode(), headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-activity"})
with urlopen(request, timeout=30) as response:
    data=json.load(response)
if data.get("errors"):
    raise RuntimeError(str(data["errors"]))
weeks=data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
counts={d["date"]:d["contributionCount"] for w in weeks for d in w["contributionDays"]}
days=[start+dt.timedelta(days=i) for i in range(31)]
if any(d.isoformat() not in counts for d in days):
    raise RuntimeError("Incomplete contribution calendar")
values=[counts[d.isoformat()] for d in days]
maximum=max(4, ((max(values)+3)//4)*4)
for theme,bg,fg,muted,grid,line in [
    ("light","#ffffff","#24292f","#57606a","#d0d7de","#24292f"),
    ("dark","#0d1117","#f0f6fc","#8b949e","#30363d","#b1bac4")]:
    points=[(58+i*28,208-v*140/maximum) for i,v in enumerate(values)]
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="260" viewBox="0 0 960 260" role="img"><title>GitHub contributions over the last 31 days</title><rect width="960" height="260" fill="{bg}"/><g font-family="Arial, sans-serif"><text x="24" y="29" font-size="19" font-weight="600" fill="{fg}">Contribution activity</text><text x="936" y="29" text-anchor="end" font-size="14" fill="{muted}">{sum(values)} contributions / 31 days</text>']
    for i in range(5):
        y=208-i*35
        parts.append(f'<path d="M58 {y}H898" stroke="{grid}" fill="none"/><text x="46" y="{y+4}" text-anchor="end" font-size="11" fill="{muted}">{maximum*i//4}</text>')
    poly=" ".join(f"{x:.1f},{y:.1f}" for x,y in points)
    parts.append(f'<polygon points="58,208 {poly} 898,208" fill="{line}" opacity=".09"/><polyline points="{poly}" fill="none" stroke="{line}" stroke-width="2" stroke-linejoin="round"/>')
    for x,y in points:
        parts.append(f'<circle cx="{x}" cy="{y:.1f}" r="2.5" fill="{line}"/>')
    for i in [0,7,14,21,30]:
        parts.append(f'<text x="{58+i*28}" y="232" text-anchor="middle" font-size="11" fill="{muted}">{days[i].strftime("%m/%d")}</text>')
    parts.append('</g></svg>')
    Path(f"assets/activity-{theme}.svg").write_text("".join(parts),encoding="utf-8")
