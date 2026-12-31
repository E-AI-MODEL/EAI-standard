"""Publish immutable version tags from the same pin map as the schema site.

Run only in the main-branch release job after validation. Never move a tag.
"""
import json
import os
import re
import subprocess
from build_schema_site import ROOT, VERSION, SHA
from build_portal import git, tag_for
import yaml


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def release_status(version):
    """Use only the version's declared SemVer suffix, never a global flag."""
    if not VERSION.fullmatch(version):
        raise ValueError(f"Invalid release version: {version}")
    return {"tagName": "v" + version, "isPrerelease": "-" in version, "isDraft": False}


def release_create_command(version, repo, notes):
    status = release_status(version)
    args = ["gh", "release", "create", status["tagName"], "--repo", repo, "--verify-tag"]
    if status["isPrerelease"]:
        args.append("--prerelease")
    return args + ["--title", "EAI Standard " + version, "--notes", notes]


def main():
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise ValueError("Release publication is restricted to main")
    pins = json.loads((ROOT / "schema-snapshots.json").read_text())
    run("git", "fetch", "--tags", "origin")
    run("git", "config", "user.name", "github-actions[bot]")
    run("git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for version, commit in sorted(pins.items()):
        if not VERSION.fullmatch(version) or not SHA.fullmatch(commit):
            raise ValueError(f"Invalid release pin: {version}")
        run("git", "merge-base", "--is-ancestor", commit, "HEAD")
        if yaml.safe_load(git("show", f"{commit}:standard/public-interface.yaml"))["standard_version"] != version:
            raise ValueError(f"Incorrect source version: {version}")
        tag = "v" + version
        if not tag_for(version, commit):
            run("git", "tag", "-a", tag, commit, "-m", "EAI Standard " + version)
            run("git", "push", "origin", "refs/tags/" + tag)
        # Fetch again and verify the actual remote tag after any creation.
        run("git", "fetch", "--tags", "origin")
        if tag_for(version, commit) != tag:
            raise ValueError(f"Release tag missing: {tag}")
        repo = os.environ["GITHUB_REPOSITORY"]
        existing = subprocess.run(["gh", "release", "view", tag, "--repo", repo, "--json", "tagName,isPrerelease,isDraft"], capture_output=True, text=True)
        if existing.returncode:
            match = re.search(r"^## " + re.escape(version) + r"[^\n]*\n([\s\S]*?)(?=^## |\Z)", changelog, re.M)
            label = "Candidate specification" if release_status(version)["isPrerelease"] else "Published standard"
            notes = f"{label} (pre-1.0). Source commit: {commit}. This release does not certify implementations or educational effectiveness.\n\n"
            if match:
                notes += match.group(1).strip()
            run(*release_create_command(version, repo, notes))
        info = json.loads(subprocess.check_output(["gh", "release", "view", tag, "--repo", repo, "--json", "tagName,isPrerelease,isDraft"], text=True))
        if info != release_status(version):
            raise ValueError(f"Unexpected release metadata: {info}")
        print(f"Verified release {tag} at {commit}")


if __name__ == "__main__":
    main()
