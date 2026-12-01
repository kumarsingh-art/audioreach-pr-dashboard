"""Fetch all open/merged PRs from every AudioReach repo and write index.html."""
import json, os, urllib.request

ORG = "AudioReach"
TOKEN = os.environ.get("GITHUB_TOKEN")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "pr-dashboard", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def paged(url):
    page = 1
    while True:
        data = get(f"{url}{'&' if '?' in url else '?'}per_page=100&page={page}")
        yield from data
        if len(data) < 100:
            return
        page += 1


prs = []
for repo in [r["name"] for r in paged(f"https://api.github.com/orgs/{ORG}/repos")]:
    for p in paged(f"https://api.github.com/repos/{ORG}/{repo}/pulls?state=all"):
        if p.get("merged_at"):
            status = "Merged"
        elif p["state"] == "open":
            status = "Open"
        else:
            continue  # closed without merge: skipped
        prs.append({"repo": repo, "number": p["number"], "title": p["title"], "url": p["html_url"],
                    "status": status, "user": p["user"]["login"], "date": p["created_at"][:10]})

prs.sort(key=lambda x: x["date"], reverse=True)
prs.sort(key=lambda x: x["status"] != "Open")  # stable: open first, newest first

from datetime import datetime, timezone
updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

TEMPLATE = r'''<!doctype html><html><head><meta charset="utf-8"><title>AudioReach PR Dashboard</title>
<style>
body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#f6f8fa;color:#1f2328}
h1{margin:0 0 4px}.up{color:#656d76;font-size:13px;margin-bottom:12px}.cards{display:flex;gap:12px;margin-bottom:16px}
.card{background:#fff;border:1px solid #d0d7de;border-radius:8px;padding:12px 20px}.card b{font-size:24px;display:block}
.bar{display:flex;gap:10px;margin-bottom:12px}input,select{padding:6px 8px;border:1px solid #d0d7de;border-radius:6px}input{flex:1}
table{border-collapse:collapse;width:100%;background:#fff;border:1px solid #d0d7de}
th,td{padding:7px 10px;border-bottom:1px solid #eaeef2;text-align:left;font-size:14px}th{background:#eaeef2;position:sticky;top:0}
.s{padding:2px 9px;border-radius:12px;color:#fff;font-size:12px}.Open{background:#1a7f37}.Merged{background:#8250df}
a{color:#0969da;text-decoration:none}#pg{margin-top:10px}button{padding:5px 12px}
</style></head><body>
<h1>AudioReach – Pull Requests (all repositories)</h1>
<div class="up">Last updated: __UPDATED__ (refreshes every 6 hours)</div>
<div class="cards"><div class="card"><b id="n_all"></b>Total</div><div class="card"><b id="n_open"></b>Open</div><div class="card"><b id="n_merged"></b>Merged</div></div>
<div class="bar"><input id="q" placeholder="Search description / repo / author"><select id="st"><option value="">All status</option><option>Open</option><option>Merged</option></select><select id="rp"><option value="">All repos</option></select></div>
<table><thead><tr><th>S.No</th><th>Repository</th><th>PR Description</th><th>PR Link</th><th>Status</th><th>Author</th><th>Created</th></tr></thead><tbody id="tb"></tbody></table>
<div id="pg"><button id="pv">Prev</button> <span id="pi"></span> <button id="nx">Next</button></div>
<script>
const D=__DATA__;const PS=100;let page=0,F=D;
const $=i=>document.getElementById(i);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
$("n_all").textContent=D.length;$("n_open").textContent=D.filter(x=>x.status=="Open").length;$("n_merged").textContent=D.filter(x=>x.status=="Merged").length;
[...new Set(D.map(x=>x.repo))].sort().forEach(r=>$("rp").add(new Option(r,r)));
function filt(){const q=$("q").value.toLowerCase();F=D.filter(x=>(!$("st").value||x.status==$("st").value)&&(!$("rp").value||x.repo==$("rp").value)&&(x.title+x.repo+x.user).toLowerCase().includes(q));page=0;draw()}
function draw(){const s=F.slice(page*PS,page*PS+PS);$("tb").innerHTML=s.map((x,i)=>`<tr><td>${page*PS+i+1}</td><td>${esc(x.repo)}</td><td>${esc(x.title)}</td><td><a href="${x.url}" target="_blank">#${x.number}</a></td><td><span class="s ${x.status}">${x.status}</span></td><td>${esc(x.user)}</td><td>${x.date}</td></tr>`).join("");$("pi").textContent=`Page ${page+1} of ${Math.max(1,Math.ceil(F.length/PS))} (${F.length} PRs)`}
$("q").oninput=filt;$("st").onchange=filt;$("rp").onchange=filt;
$("pv").onclick=()=>{if(page>0){page--;draw()}};$("nx").onclick=()=>{if((page+1)*PS<F.length){page++;draw()}};
filt();
</script></body></html>'''

data = json.dumps(prs, separators=(",", ":")).replace("</", "<\\/")
with open("index.html", "w", encoding="utf-8") as f:
    f.write(TEMPLATE.replace("__DATA__", data).replace("__UPDATED__", updated))
print(f"Wrote index.html with {len(prs)} PRs")
