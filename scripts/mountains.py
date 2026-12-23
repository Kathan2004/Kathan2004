"""Draws the last 12 months of GitHub contributions as a mountain range (one point = one week, one tick = one day)
and a card with the all-time total and streaks.
Usage: mountains.py out_dir   (writes mountains.svg and stats.svg; needs the gh CLI, signed in or with GH_TOKEN)"""
import json, subprocess, sys
USER, W, H, L, R, BASE, TOP = "Kathan2004", 900, 270, 24, 876, 196, 74
def ask(q): return json.loads(subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, text=True, check=True).stdout)["data"]["user"]
years = sorted(ask('{user(login:"%s"){contributionsCollection{contributionYears}}}' % USER)["contributionsCollection"]["contributionYears"])
part = 'y%d:contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}'
got = ask('{user(login:"%s"){%s}}' % (USER, " ".join(part % (y, y, y) for y in years)))
days = {}
for y in years:
    for w in got["y%d" % y]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            if d["date"][:4] == str(y): days[d["date"]] = d["contributionCount"]
total = sum(days.values()); assert total and total == sum(got["y%d" % y]["contributionCalendar"]["totalContributions"] for y in years), "calendar looks incomplete"
active = sorted(d for d, c in days.items() if c); first = active[0]
import datetime; today = datetime.date.today().isoformat()
days = {d: c for d, c in sorted(days.items()) if first[:7] <= d[:7] and d <= max(today, active[-1])}
dl = [x for x in days.items() if x[0] <= today]
last = ask('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER)["contributionsCollection"]["contributionCalendar"]
steps = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in last["weeks"]]      # GitHub's own weeks
assert sum(c for b in steps for _, c in b) == last["totalContributions"], "calendar looks incomplete"
ticks = [c for b in steps for _, c in b]
if len(steps[-1]) < 4: steps[-2] += steps.pop()          # a week that has just begun would look like a drop
names = [b[0][0] for b in steps]; tot = [sum(c for _, c in b) for b in steps]
X = lambda i: L + (R - L) * i / (len(tot) - 1)
top = max(max(tot), 1); Y = lambda v, k=1: BASE - (BASE - TOP) * k * (v / top) ** .5          # square root keeps quiet weeks visible
front = [(X(i), Y(v)) for i, v in enumerate(tot)]
soft = [sum(tot[max(0, i-2):i+3]) / len(tot[max(0, i-2):i+3]) for i in range(len(tot))]
back = [(X(i), Y(v, .95) - 14 - (12 if i % 2 else 0)) for i, v in enumerate(soft)]
peak = tot.index(max(tot)); r = 34; sx, sy = min(max(X(peak), L + r), R - r), TOP - 6
CSS = """<style>.bg{fill:#060608}.t{fill:#F4F4F6}.m{fill:#8B949E}.tick{stroke:#F4F4F6}.edge{stroke:#FFF;stroke-opacity:.10}.far{stop-color:#C9CBD6}.end{stop-color:#F4F4F6}.hot{stop-color:#FFC22E}.gl{opacity:1}.n1{stop-color:#FFC94D}.n2{stop-color:#FF7A3D}.n3{stop-color:#E8483A}.n4{stop-color:#8F74FF}
@media (prefers-color-scheme:light){.bg{fill:#FBF8FF}.t{fill:#1F2328}.m{fill:#656D76}.tick{stroke:#57606A}.edge{stroke:#7650F0;stroke-opacity:.28}.far{stop-color:#8C8FA3}.end{stop-color:#6E7282}.hot{stop-color:#FF9F1C}.gl{opacity:.55}.n1{stop-color:#F08C00}.n2{stop-color:#E8501C}.n3{stop-color:#C0341D}.n4{stop-color:#6A35FF}}
text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}</style>"""
grad = lambda i, a, b: f'<linearGradient id="{i}" x1="0" y1="0" x2="1" y2="1"><stop offset=".1" class="{a}"/><stop offset=".9" class="{b}"/></linearGradient>'
path = lambda p, dy=0: "M" + " L".join(f"{x:.1f},{y+dy:.1f}" for x, y in p)
def layer(p, w, op, n, gap):
    body = f'<path d="{path(p)} L{R},{BASE+40} L{L},{BASE+40} Z" class="bg"/>'
    return body + "".join(f'<path d="{path(p, i*gap)}" fill="none" stroke="url(#lit)" stroke-width="{w*(1-.09*i):.2f}" stroke-linejoin="round" opacity="{op*.62**i:.2f}"/>' for i in range(n))
slits = "".join(f'<rect x="{sx-r-1:.1f}" y="{sy+2+i*6.4:.1f}" width="{2*r+2}" height="{1.2+i*.7:.1f}" class="bg"/>' for i in range(5))
tick = lambda i, c: f'M{L+(R-L)*i/(len(ticks)-1):.1f},244 v-{9 if c else 3}'
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
labels = "".join(f'<text x="{X(i):.0f}" y="260">{MON[int(m[5:7])-1]}</text>' for i, m in enumerate(names) if i and m[5:7] != names[i-1][5:7] and X(i) < R - 18)
open(sys.argv[1] + "/mountains.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{sum(tot)} contributions in the last year, drawn as mountains">{CSS}<defs>{grad("num", "n2", "n3")}
<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{sx:.1f}" cy="{sy}" r="330"><stop offset=".06" class="hot"/><stop offset=".18" stop-color="#FF7A3D"/><stop offset=".34" stop-color="#E8483A"/><stop offset=".56" stop-color="#7650F0"/><stop offset=".82" class="far"/><stop offset="1" class="end"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".5"/><stop offset=".38" stop-color="#6B3FE0" stop-opacity=".22"/><stop offset="1" stop-color="#2A1BFF" stop-opacity="0"/></radialGradient>
<linearGradient id="sun" x1=".2" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#FFE08A"/><stop offset=".4" stop-color="#FF8A4C"/><stop offset=".72" stop-color="#E8483A"/><stop offset="1" stop-color="#6A3FE0"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="10"/></clipPath><clipPath id="disc"><circle cx="{sx:.1f}" cy="{sy}" r="{r}"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" class="bg"/><circle cx="{sx:.1f}" cy="{sy}" r="230" fill="url(#glow)" class="gl"/>
<g clip-path="url(#disc)"><circle cx="{sx:.1f}" cy="{sy}" r="{r}" fill="url(#sun)"/>{slits}</g>
{layer(back, 1.2, .45, 3, 7)}{layer(front, 2.4, 1, 6, 7)}<rect y="{BASE+36}" width="{W}" height="60" class="bg"/>
<path d="{" ".join(tick(i, c) for i, c in enumerate(ticks))}" class="tick" stroke-width="1.1" opacity=".7"/>
<g font-size="10" class="m">{labels}</g>
<text x="{L}" y="34" font-size="15" class="t"><tspan font-weight="700" font-size="18" fill="url(#num)">{sum(tot)}</tspan> contributions in the last year</text></g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="none" class="edge"/></svg>''')
print(total, "since", first, "in chart", sum(tot), "busiest week from", names[peak], max(tot), "by year", {y: sum(c for d, c in days.items() if d[:4] == str(y)) for y in years})

flags = [c > 0 for _, c in dl]; run = best = 0
for f in flags: run = run + 1 if f else 0; best = max(best, run)
now = run
if not flags[-1]:                                            # today can still be saved, so count up to yesterday
    for f in reversed(flags[:-1]):
        if not f: break
        now += 1
cell = lambda x, v, l, g: f'<text x="{x}" y="66" font-size="32" font-weight="700" fill="url(#{g})">{v}</text><text x="{x}" y="104" font-size="13" class="m">{l}</text>'
open(sys.argv[1] + "/stats.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="128" viewBox="0 0 {W} 128" role="img" aria-label="{total} total contributions, current streak {now} days, longest streak {best} days">{CSS}<defs>{grad("a", "n1", "n2")}{grad("b", "n2", "n3")}{grad("c1", "n3", "n4")}
<linearGradient id="wash" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF9F2E" stop-opacity=".16"/><stop offset=".5" stop-color="#E8483A" stop-opacity=".08"/><stop offset="1" stop-color="#7650F0" stop-opacity=".20"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFB02E"/><stop offset=".5" stop-color="#E8483A"/><stop offset="1" stop-color="#7650F0"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".34"/><stop offset=".45" stop-color="#6B3FE0" stop-opacity=".16"/><stop offset="1" stop-color="#2A1BFF" stop-opacity="0"/></radialGradient><clipPath id="c"><rect width="{W}" height="128" rx="10"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="128" class="bg"/><rect width="{W}" height="128" fill="url(#wash)"/><circle cx="450" cy="56" r="190" fill="url(#glow)" class="gl"/></g>
<g text-anchor="middle">{cell(150, total, "Total contributions", "a")}{cell(450, now, "Current streak (days)", "b")}{cell(750, best, "Longest streak (days)", "c1")}</g>
<circle cx="450" cy="55" r="33" fill="none" stroke="url(#g)" stroke-width="4"/><rect x=".5" y=".5" width="{W-1}" height="127" rx="10" fill="none" class="edge"/></svg>''')
print("streak now", now, "longest", best)
