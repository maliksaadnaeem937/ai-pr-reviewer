"""Render a local review summary. No model calls or GitHub writes."""
from pathlib import Path
from html import escape
import argparse
import json
from app.graph.results import summarize_files

def render(summary):
    totals = summarize_files(summary["file_reviews"])
    rows = []
    for row in totals["file_reviews"]:
        issues = "".join(f'<p><b>{escape(i["severity"].upper())}</b> {escape(i["comment"])}</p>' for i in row["issues"])
        status = "Skipped" if row.get("skipped") else "Reviewed"
        detail = escape(row["skipped"]) if row.get("skipped") else issues or "No issues found."
        rows.append(f'<article><span>{status}</span><strong>{escape(row["filename"])}</strong><div>{detail}</div></article>')
    counters = "".join(f'<section>{totals[key]} <small>{name}</small></section>' for key,name in
                       [("files_reviewed","Reviewed"),("files_skipped","Skipped"),("total_issues","Findings")])
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>AI Pull Request Reviewer</title><style>
body{{background:#111b2c;color:#eef5ff;font:18px/1.55 system-ui;margin:5% auto;max-width:920px;padding:0 5%}}
header,span{{color:#72e3ce;font:bold 15px monospace;letter-spacing:1px}}h1{{font-size:clamp(28px,4vw,44px);line-height:1.2}}
main{{display:flex;gap:12px;margin:28px 0}}section,article{{background:#1a283f;padding:20px;border-radius:14px;border:1px solid #31415a}}
section{{flex:1;font-size:32px}}small{{font-size:16px;color:#acbfd9}}article{{margin:12px 0}}span{{float:right}}
strong{{font-family:monospace}}div{{color:#bdcee5;margin-top:10px}}p{{margin:0}}b{{color:#ffcb88}}@media(max-width:560px){{main{{display:block}}article{{overflow-wrap:anywhere}}span{{float:none;display:block}}}}
</style><header>AI PULL REQUEST REVIEWER &nbsp; / &nbsp; PR #{int(summary["pr_number"])}</header>
<h1>{escape(summary["intent"])}</h1><main>{counters}</main>{"".join(rows)}"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.source.read_text(encoding="utf8"))),encoding="utf8")
