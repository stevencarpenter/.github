#!/usr/bin/env python3
"""List candidate manifest directories or render a reviewed selection to stdout."""

import argparse
import json
from pathlib import Path, PurePosixPath
import subprocess

TEMPLATE = Path(__file__).with_name('template.yml')
MANIFESTS = {
    'Cargo.toml': 'cargo', 'go.mod': 'gomod', 'package.json': 'npm',
    'uv.lock': 'uv', 'requirements.txt': 'pip', 'Dockerfile': 'docker',
    'compose.yml': 'docker-compose', 'compose.yaml': 'docker-compose',
    'docker-compose.yml': 'docker-compose', 'docker-compose.yaml': 'docker-compose',
    'Package.swift': 'swift', 'Gemfile': 'bundler', 'build.gradle': 'gradle',
    'build.gradle.kts': 'gradle', 'pom.xml': 'maven',
}


def candidates(paths):
    entries = set()
    for path in map(PurePosixPath, paths):
        ecosystem = MANIFESTS.get(path.name)
        if path.suffix == '.tf':
            ecosystem = 'terraform'
        if path.parent == PurePosixPath('.github/workflows') and path.suffix in ('.yml', '.yaml'):
            entries.add(('github-actions', '/'))
        if ecosystem:
            entries.add((ecosystem, str(PurePosixPath('/') / path.parent)))
    return entries


def render(entries):
    blocks = []
    for ecosystem, directory in sorted(set(entries)):
        blocks.append(f'  - package-ecosystem: {ecosystem}\n'
                      f'    directory: {json.dumps(directory)}\n'
                      '    patterns: ["*"]\n'
                      '    multi-ecosystem-group: dependencies\n'
                      '    ignore:\n'
                      '      - dependency-name: "*"\n'
                      '        update-types: ["version-update:semver-major"]')
    return TEMPLATE.read_text().replace('{{entries}}', '\n'.join(blocks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path, help='local git checkout')
    parser.add_argument('--ref', default='HEAD', help='commit or branch to inspect')
    parser.add_argument('--entry', action='append', default=[], metavar='ECOSYSTEM:/DIR')
    args = parser.parse_args()
    raw = subprocess.check_output(['git', '-C', args.repo, 'ls-tree', '-rz', '--name-only', args.ref, '--'])
    found = candidates(raw.decode().split('\0')[:-1])
    if not args.entry:
        for ecosystem, directory in sorted(found):
            print(f'{ecosystem}:{directory}')
        return
    selected = {tuple(item.split(':', 1)) for item in args.entry}
    if not selected <= found:
        parser.error('no matching manifest for: ' + ', '.join(':'.join(e) for e in sorted(selected - found)))
    print(render(selected), end='')


if __name__ == '__main__':
    main()
