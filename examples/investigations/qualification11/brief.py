"""Generate an offline, case-level explanation of the paired study."""
import json
import sys
from html import escape
from pathlib import Path

out=Path(sys.argv[1])
study=json.loads((out/'replay/study.json').read_text())
results=json.loads((out/'results.json').read_text())
a=results['arms']['open']
b=results['arms']['guided']
s=results['structure']
css="""
*{box-sizing:border-box}body{background:#f4f6f5;margin:0;color:#102e39;font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:900px;margin:auto;padding:32px 5% 60px}
header{display:flex;flex-wrap:wrap;justify-content:space-between;border-bottom:2px solid #187b68;padding-bottom:15px;color:#126a59;font-size:13px;font-weight:700;letter-spacing:.07em}
h1{font-size:clamp(30px,5vw,46px);letter-spacing:-.042em;line-height:1.1;margin:.7em 0 .45em}
h2{font-size:22px;line-height:1.25;letter-spacing:-.02em;margin:34px 0 12px}
p{margin:.6em 0 1em;max-width:72ch}a{color:#006d60;text-underline-offset:3px}
small,footer{font-size:14px;color:#435c66}
.bar{height:10px;border-radius:3px;background:#dce4e4;margin:6px 0 17px;overflow:hidden}
.bar i{display:block;height:100%;background:#087964}
.row,summary{display:flex;align-items:center;gap:8px;justify-content:space-between}
.row b,summary b{white-space:nowrap}
aside{background:#e2efe9;padding:16px;margin:24px 0;border-left:3px solid #087964}
summary{cursor:pointer;font-weight:600;padding:13px 0;list-style:none}
summary::-webkit-details-marker{display:none}
summary span{flex:1}summary:before{content:'+';color:#087964;font-size:21px}
details[open] summary:before{content:'−'}
details{border-bottom:1px solid #c7d5d5}details[open]{padding-bottom:18px}
table{border-collapse:collapse;width:100%;font-size:14px;text-align:left;table-layout:fixed}
th,td{border-bottom:1px solid #d8e1e1;padding:8px 3px;vertical-align:top}
th:first-child{width:52%}td:nth-child(n+2),th:nth-child(n+2){text-align:center}
.y{color:#086b58;font-weight:bold}.n{color:#8a460c}
footer{margin-top:30px;padding-top:14px;border-top:2px solid #187b68}
@media(max-width:520px){main{padding-top:18px}summary,.row{font-size:14px}th:first-child{width:46%}table,small{font-size:13px}}
@media(max-width:410px){th:first-child{width:40%;overflow-wrap:anywhere}td,th{font-size:12px;padding:8px 1px}td{overflow-wrap:anywhere}}
"""
page=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ORCIRA Core | Evidence review</title><style>'+css+'</style><main>']
page.append(f"""<header><span>ORCIRA / CORE</span><span>DRAFT.11 &nbsp; • &nbsp; RESEARCH</span></header>
<h1>Can another investigator verify the findings?</h1>
<p>Reviewers recovered all {a['scored']} expected answers from the alert-only group. Investigators gave <strong>{a['direct_cited']} direct, correct answers with every required citation.</strong> The distinction matters when the next person has to rely on the record.</p>
<small>12 synthetic cases · 2 AI investigators per case · 3 reports each · 5 scored questions per report</small>
<h2>How much was explicit?</h2>""")
for label,key in [('Recoverable by a reviewer','recovered'),('Direct and correct','direct'),('Also cites all keyed sources','direct_cited'),('Also free of recorded flags and gaps','clean')]:
    n,d=a[key],a['scored']
    page.append(f'<div class="row"><span>{label}</span><b>{n}/{d} &nbsp; {n/d:.1%}</b></div><div class="bar" aria-hidden="true"><i style="width:{100*n/d}%"></i></div>')
page.append(f"""<aside><strong>{a['reports_all_targets_cited']} of {a['reports']} alert-only reports</strong> met the direct, correct and cited test on all five questions. The guided group had the questions up front and met it in {b['reports_all_targets_cited']} of {b['reports']} reports. The key covers only those five questions.</aside>
<h2>Explore the 12 cases</h2>
<p>The count shows how many of 15 answers met that test in the alert-only group. Open a case to see what changed as two corrections arrived.</p>
<small>Read across from the initial report to the first and second updates. <strong class="y">Cited</strong> meets the test. <span class="n">Infer</span> required reviewer inference. <span class="n">Partial</span> lacked a keyed source.</small>""")
for case in study['cases']:
    x=case['open']
    phases=[r['scores'] for r in x['reports']]
    def label(v):
        if not v['direct']:
            return 'Infer'
        if not v['correct']:
            return 'Wrong'
        return 'Partial' if v['missing'] else 'Cited'
    count=sum(label(v)=='Cited' for p in phases for v in p)
    page.append(f"""<details><summary><span>{escape(x['case'])} · {escape(x['title'])}</span><b>{count}/15</b></summary>
<table><thead><tr><th scope="col">Claim being tested</th><th scope="col">Initial</th><th scope="col">First</th><th scope="col">Second</th></tr></thead><tbody>""")
    for i,objective in enumerate(x['plans']):
        page.append('<tr><th scope="row">'+escape(objective['objective'])+'</th>')
        for p in phases:
            v=p[i]
            assert v['number']==i+1 and v['objective']==objective['objective']
            grade=label(v)
            verdict={'u':'Unknown','y':'Yes','n':'No'}[v['expected']]
            cls='y' if grade=='Cited' else 'n'
            page.append(f'<td>{verdict}<br><span class="{cls}">{grade}</span></td>')
        page.append('</tr>')
    page.append(f"""</tbody></table><small>Each cell shows the expected verdict and how the record conveyed it. Assessment counts were {len(x['steps'])} for alert only and {len(case['guided']['steps'])} for guided.</small></details>""")
page.append(f"""<h2>What needs testing next?</h2>
<p><strong>Discovery.</strong> The alert-only group initially raised {a['pursued']}/{a['targets']} questions directly before seeing Core. Record a second plan with Core visible before releasing exhibits. The proposed goal for that second plan is 90%.</p>
<p><strong>Effort.</strong> The groups recorded {a['visits']} and {b['visits']} assessments, a {a['visits']/b['visits']:.2f}× ratio. Guided reports were restricted to five findings. Match reporting rules before comparing effort against the 1.25× goal.</p>
<p><strong>Change.</strong> The desk enforced {a['reconfirmations']+b['reconfirmations']} dependency rechecks. In the alert-only group {a['changes_explicit_both']}/{a['changes']} changed verdicts were direct and correct both before and after. Measure these independently.</p>
<p><strong>Reach.</strong> The trial used {s['observed_questions']}/{s['questions']} question contexts and {s['observed_links']}/{s['links']:,} links. Verify prerequisite evidence for the {s['questions']-s['reachable_from_fresh']} contexts that graph links alone cannot reach from a fresh start.</p>
<footer>Offline replay of existing AI observations. Qualification is open. These data measure neither human performance nor field outcomes.<p><a href="SCORECARD.md">Full scorecard</a> · <a href="replay/ORCIRA-11.html">Investigation records</a> · <a href="GOAL.md">Proposed goal</a> · <a href="SOURCES.md">Sources</a></p></footer></main></html>""")
(out/'index.html').write_text(''.join(page),encoding='utf-8')
