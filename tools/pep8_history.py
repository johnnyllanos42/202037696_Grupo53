"""Run flake8 on every commit of a branch and write a PEP 8 history log.

Usage:
    python tools/pep8_history.py [branch] [out_dir]

Defaults: branch ``main``, out_dir ``docs``. Writes:
    pep8-history.md   summary per commit, findings introduced and fixed
                      per commit, and the current state
    pep8-history.csv  one row per finding per commit

Each commit's tree is checked with the same rule
(``flake8 --isolated --max-line-length=79``), so counts are comparable
even for commits made before ``setup.cfg`` existed. Requires git and
flake8.
"""

import collections
import csv
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

FLAKE8_ARGS = ["--isolated", "--max-line-length=79",
               "--format=%(path)s\t%(row)d\t%(col)d\t%(code)s\t%(text)s"]
LOG_FORMAT = "%H%x09%h%x09%ad%x09%an%x09%P%x09%s"


def git(*args):
    """Run a git command in the current repository and return stdout."""
    return subprocess.run(["git", *args], check=True,
                          capture_output=True).stdout.decode("utf-8")


def extract_tree(sha, dest):
    """Extract the files of commit `sha` into the `dest` directory."""
    data = subprocess.run(["git", "archive", sha], check=True,
                          capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        try:
            tar.extractall(dest, filter="data")
        except TypeError:  # Python without extraction filters
            tar.extractall(dest)


def flake8_at(sha):
    """Return flake8 findings on the tree of `sha` as tuples."""
    with tempfile.TemporaryDirectory() as tmp:
        extract_tree(sha, tmp)
        if not any(Path(tmp).rglob("*.py")):
            return []
        result = subprocess.run(
            [sys.executable, "-m", "flake8", *FLAKE8_ARGS, "."],
            cwd=tmp, capture_output=True,
        )
    findings = []
    for line in result.stdout.decode("utf-8").splitlines():
        path, row, col, code, text = line.split("\t", 4)
        path = path.replace("\\", "/").removeprefix("./")
        findings.append((path, int(row), int(col), code, text))
    return findings


def load_commits(branch):
    """Return the commits of `branch`, oldest first, with their findings."""
    log = git("log", "--reverse", "--topo-order", f"--format={LOG_FORMAT}",
              "--date=short", branch)
    commits = []
    for line in log.splitlines():
        sha, short, date, author, parents, subject = line.split("\t", 5)
        parents = parents.split()
        commits.append({
            "sha": sha, "short": short, "date": date, "author": author,
            "subject": subject, "parent": parents[0] if parents else None,
            "merge": len(parents) > 1, "findings": flake8_at(sha),
        })
    return commits


def write_csv(commits, path):
    """Write one row per finding per commit."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["commit", "date", "author", "subject", "file",
                         "line", "col", "code", "message"])
        for c in commits:
            for finding in c["findings"]:
                writer.writerow([c["short"], c["date"], c["author"],
                                 c["subject"], *finding])


def summary_section(commits):
    """Return the per-commit summary table as Markdown lines."""
    lines = ["## Summary", "",
             "| # | Commit | Date | Subject | Total | By code | Change |",
             "|---|--------|------|---------|------:|---------|-------:|"]
    previous = None
    for i, c in enumerate(commits, 1):
        codes = collections.Counter(f[3] for f in c["findings"])
        by_code = ", ".join(f"{k}×{v}" for k, v in sorted(codes.items()))
        total = len(c["findings"])
        change = "" if previous is None else f"{total - previous:+d}"
        subject = c["subject"].replace("|", "\\|")
        if c["merge"]:
            subject = f"*{subject}*"
        lines.append(f"| {i} | `{c['short']}` | {c['date']} | {subject} | "
                     f"{total} | {by_code or '-'} | {change} |")
        previous = total
    return lines


def changes_section(commits):
    """Return the findings introduced and fixed by each commit."""
    lines = ["## Introduced and fixed per commit", "",
             "Compared against the first parent. Findings are matched by "
             "file, code and message, so moved lines do not count as "
             "changes. Merge commits are skipped.", ""]
    by_sha = {c["sha"]: c for c in commits}

    def key(finding):
        return finding[0], finding[3], finding[4]

    for c in commits:
        if c["merge"]:
            continue
        parent = by_sha.get(c["parent"])
        before = collections.Counter(
            map(key, parent["findings"] if parent else []))
        after = collections.Counter(map(key, c["findings"]))
        introduced, fixed = after - before, before - after
        if not introduced and not fixed:
            continue
        lines += [f"### `{c['short']}` {c['subject']}", ""]
        for label, counter in (("Introduced", introduced), ("Fixed", fixed)):
            if not counter:
                continue
            lines += [f"**{label}** ({sum(counter.values())}):", ""]
            for (path, code, text), n in sorted(counter.items()):
                times = f" ×{n}" if n > 1 else ""
                lines.append(f"- `{path}` {code} {text}{times}")
            lines.append("")
    return lines


def write_markdown(commits, branch, path):
    """Write the Markdown report."""
    last = commits[-1]
    lines = ["# PEP 8 history log", "",
             f"Branch `{branch}` up to `{last['short']}` ({last['date']}), "
             f"{len(commits)} commits, oldest first. Each commit's tree is "
             "checked with `flake8 --isolated --max-line-length=79`, the "
             "same rule for every commit, so counts are comparable.", "",
             "Regenerate with `python tools/pep8_history.py`.", ""]
    lines += summary_section(commits)
    lines += [""] + changes_section(commits)
    lines += ["## Current state", "",
              f"`{last['short']}`: {len(last['findings'])} findings."]
    lines += [f"- `{f[0]}:{f[1]}:{f[2]}` {f[3]} {f[4]}"
              for f in last["findings"]]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    """Generate the PEP 8 history log for a branch."""
    args = sys.argv[1:] if argv is None else argv
    branch = args[0] if len(args) > 0 else "main"
    out_dir = Path(args[1] if len(args) > 1 else "docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    commits = load_commits(branch)
    write_csv(commits, out_dir / "pep8-history.csv")
    write_markdown(commits, branch, out_dir / "pep8-history.md")
    print(f"{len(commits)} commits analyzed -> {out_dir}/pep8-history.md, "
          f"{out_dir}/pep8-history.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
