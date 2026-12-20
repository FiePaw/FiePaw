#!/usr/bin/env python3
"""Perbarui tabel "Popular Repos" di README.md berdasarkan jumlah bintang terbaru."""

import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("GH_USER", "FiePaw")
TOP_N = int(os.environ.get("TOP_N", "5"))
README = os.environ.get("README_PATH", "README.md")
EXCLUDE = {USER.lower()}  # repo profil sendiri (FiePaw/FiePaw)

START = "<!-- POPULAR-REPOS:START -->"
END = "<!-- POPULAR-REPOS:END -->"


def fetch_repos():
    repos, page = [], 1
    while True:
        url = (
            f"https://api.github.com/users/{USER}/repos"
            f"?type=owner&per_page=100&page={page}"
        )
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{USER}-profile-updater",
        })
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req, timeout=30) as resp:
            batch = json.load(resp)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def build_table(repos):
    items = [
        r for r in repos
        if not r["fork"]
        and not r["archived"]
        and not r["private"]
        and r["name"].lower() not in EXCLUDE
    ]
    items.sort(key=lambda r: (-r["stargazers_count"], r["name"].lower()))
    rows = [
        "| Repo | Lang | Stars |",
        "|------|------|-------|",
    ]
    for r in items[:TOP_N]:
        lang = r["language"] or "-"
        rows.append(
            f"| [{r['name']}]({r['html_url']}) | {lang} | ⭐ {r['stargazers_count']} |"
        )
    return "\n".join(rows)


def main():
    with open(README, encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(content):
        sys.exit(f"Penanda {START} / {END} tidak ditemukan di {README}")

    table = build_table(fetch_repos())
    block = f"{START}\n{table}\n{END}"
    new_content = pattern.sub(lambda _: block, content)

    if new_content == content:
        print("Tidak ada perubahan.")
        return

    with open(README, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("README diperbarui:\n" + table)


if __name__ == "__main__":
    main()
