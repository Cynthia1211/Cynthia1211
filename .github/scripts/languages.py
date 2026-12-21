#!/usr/bin/env python3
"""Render a compact language chart from public, non-fork GitHub repositories."""
import html
import json
import os
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

USER = 'Cynthia1211'
COLORS = {'JavaScript': '#f1e05a', 'Python': '#3572A5', 'Swift': '#F05138',
          'CSS': '#663399', 'C++': '#f34b7d', 'HTML': '#e34c26'}


def fetch(url):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-languages-chart'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def render(languages):
    total = sum(value for _, value in languages)
    x = 0
    segments = []
    labels = []
    for index, (name, value) in enumerate(languages):
        color = COLORS.get(name, '#6e7781')
        width = 800 * value / total
        segments.append(f'<rect x="{x:.2f}" width="{width:.2f}" height="9" fill="{color}"/>')
        x += width
        label_x = index * (800 / len(languages))
        label = html.escape(f'{name} {value / total * 100:.2f}%')
        labels.append(f'<circle cx="{label_x + 5:.2f}" cy="38" r="5" fill="{color}"/><text x="{label_x + 15:.2f}" y="43">{label}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="55" viewBox="0 0 800 55" role="img" aria-label="Most used languages">'
            '<clipPath id="bar"><rect width="800" height="9" rx="4.5"/></clipPath>'
            '<g clip-path="url(#bar)">' + ''.join(segments) + '</g>'
            '<g fill="#3d4856" font-family="Arial, sans-serif" font-size="12">' + ''.join(labels) + '</g></svg>\n')


def main():
    totals = Counter()
    page = 1
    while True:
        repos = fetch(f'https://api.github.com/users/{USER}/repos?per_page=100&page={page}')
        for repo in repos:
            if not repo['fork']:
                totals.update(fetch(repo['languages_url']))
        if len(repos) < 100:
            break
        page += 1
    languages = totals.most_common(6)
    if not languages:
        raise RuntimeError('No public repository language data returned')
    Path('assets/languages.svg').write_text(render(languages))


if __name__ == '__main__':
    main()
