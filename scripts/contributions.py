import os, json, urllib.request
from pathlib import Path
query = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { contributionCount weekday } } } } } }"""
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query,"variables":{"login":os.environ["PROFILE_LOGIN"]}}).encode(), headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-landscape"})
with urllib.request.urlopen(req) as response:
    result=json.load(response)
if result.get("errors"):
    raise RuntimeError(result["errors"])
calendar=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks=calendar["weeks"]
peak=max(1,max(d["contributionCount"] for w in weeks for d in w["contributionDays"]))
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 285" role="img" aria-label="Isometric GitHub contribution landscape">','<rect width="900" height="285" rx="16" fill="#090b13"/>','<text x="30" y="32" fill="#bba3ff" font-family="monospace" font-size="13" letter-spacing="2">KS / CONTRIBUTION LANDSCAPE</text>']
for i,w in enumerate(weeks):
    for d in w["contributionDays"]:
        r=d["weekday"]; n=d["contributionCount"]
        x=75+i*14-r*7; y=125+i*1.2+r*9
        h=3+int(75*(n/peak)**0.55) if n else 3
        top,left,right=("#c3aaff","#7654b7","#493570") if n else ("#35314d","#242337","#1d1e2b")
        out.append(f'<g><title>{n} contributions</title><path d="M{x} {y-h}l7 -3 8 3 -7 3z" fill="{top}"/><path d="M{x} {y-h}l8 3v{h}l-8 -3z" fill="{left}"/><path d="M{x+8} {y-h+3}l7 -3v{h}l-7 3z" fill="{right}"/></g>')
out.append(f'<text x="30" y="267" fill="#aaa4c5" font-family="monospace" font-size="12">{calendar["totalContributions"]} contributions / past year</text></svg>')
Path("assets/contributions.svg").write_text("\n".join(out),encoding="utf-8")
