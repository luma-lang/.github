"""Read public PR metadata and reviews. Never check out or run the patch."""
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

# GitHub.com account for copilot-pull-request-reviewer[bot]. Its display name can change.
COPILOT_ID = 175728472


def request(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def pages(endpoint):
    page = 1
    while True:
        items = request(f"{endpoint}?per_page=100&page={page}")
        yield from items
        if len(items) < 100:
            return
        page += 1


def current(endpoint, head):
    pr = request(endpoint)
    if pr["head"]["sha"] != head:
        raise SystemExit("The PR has changed. Use the checks for the latest commit.")
    return pr


def preview(files, count, head):
    if len(files) != count or len({item["filename"] for item in files}) != count:
        raise SystemExit("Incomplete file list. Check this revision or split the PR.")
    total = sum(item["additions"] for item in files)
    removed = sum(item["deletions"] for item in files)
    lines = [f"## PR preview for `{head[:12]}`", "",
             f"{count} files, +{total} / −{removed}.", "", "<pre>"]
    markers = missing = 0
    for i, item in enumerate(files):
        patch = item.get("patch")
        marker = bool(patch and re.search(r"^\+(?:<{7} |>{7} )", patch, re.M))
        missing += not patch
        markers += marker
        if i < 100:
            # Escape control characters, markup and newlines in Git paths.
            path = html.escape(ascii(item["filename"])[1:-1][:300])
            note = " [possible conflict]" if marker else "" if patch else " [no patch]"
            lines.append(f"{item['status']:9} +{item['additions']} -{item['deletions']}  {path}{note}")
    lines.append("</pre>")
    if count > 100:
        lines.append("Showing 100 paths. Open Files changed for the complete list.")
    if missing:
        lines.append(f"GitHub omitted patches for {missing} files. Review them manually.")
    if markers:
        lines.append(f"Check {markers} files for unresolved merge conflicts.")
    return "\n".join(lines), markers


# Copilot also submits COMMENTED reviews when it cannot analyze a PR.
FAILED_REVIEW = re.compile(
    r"\bcopilot (?:encountered an error|(?:was )?unable to review|could not review|"
    r"couldn't review|wasn't able to review|was not able to review|reviewed (?:0|no) files?\b|"
    r"reviewed 0 out of|found no (?:reviewable )?files)",
    re.IGNORECASE,
)


def reviewed(reviews, head):
    for review in reviews:
        user = review.get("user") or {}
        body = (review.get("body") or "").strip().replace("’", "'")
        if not body or FAILED_REVIEW.search(body):
            continue
        if (user.get("id") == COPILOT_ID and user.get("type") == "Bot"
                and review.get("commit_id") == head and review.get("submitted_at")
                and review.get("state") in {"COMMENTED", "CHANGES_REQUESTED", "APPROVED"}):
            return int(review["id"])
    return None


def summary(message):
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as out:
        print(message, file=out)


def main(mode):
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    head = event["pull_request"]["head"]["sha"]
    repo = os.environ["GITHUB_REPOSITORY"]
    number = int(event["number"])
    endpoint = f"repos/{repo}/pulls/{number}"
    if mode == "preview":
        files = list(pages(f"{endpoint}/files"))
        pr = current(endpoint, head)
        report, markers = preview(files, pr["changed_files"], head)
        summary(report)
        if markers:
            raise SystemExit("Possible merge conflict markers in the patch.")
        return
    if mode != "copilot":
        raise SystemExit("Expected preview or copilot")
    # The repository ruleset requests reviews asynchronously on each push.
    for attempt in range(21):
        if attempt:
            time.sleep(30)
        current(endpoint, head)
        review = reviewed(pages(f"{endpoint}/reviews"), head)
        if review:
            current(endpoint, head)
            url = f"https://github.com/{repo}/pull/{number}#pullrequestreview-{review}"
            summary(f"[Copilot review for `{head[:12]}`]({url}) submitted. "
                    "Check its findings and any skipped files. A review is not an approval.")
            return
    summary("**No completed Copilot review for this commit.** Check the automatic review ruleset, "
            "eligibility and available credits. Rerun this job once the review is submitted.")
    raise SystemExit("No completed Copilot review for this commit after ten minutes.")


if __name__ == "__main__":
    main(sys.argv[1])
