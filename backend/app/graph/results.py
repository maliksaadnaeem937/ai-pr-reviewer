"""Normalize provider output and keep coverage separate from findings."""
import json
import re


def normalize(filename, content):
    if isinstance(content, list):
        content = "".join(b if isinstance(b,str) else b.get("text","") for b in content if isinstance(b,(str,dict)))
    try:
        raw = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", content, flags=re.I)
        issues = json.loads(raw)["issues"]
        if isinstance(issues, list) and all(
            isinstance(i,dict) and i.get("severity") in ("low","medium","high")
            and isinstance(i.get("comment"),str) and i["comment"].strip()
            for i in issues
        ):
            return {"filename":filename,"issues":issues}
    except (ValueError,KeyError,TypeError):
        pass
    return {"filename":filename,"issues":[],"skipped":"Invalid model response"}


def summarize_files(reviews):
    files = sorted(reviews, key=lambda r:r["filename"])
    skipped = sum(bool(r.get("skipped")) for r in files)
    return dict(file_reviews=files, files_reviewed=len(files)-skipped,
                files_skipped=skipped, total_issues=sum(len(r["issues"]) for r in files))
