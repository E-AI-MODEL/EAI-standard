"""Publish an exact version-bound reference-validator bundle and recorded examples.
The browser transport is non-normative; the release source cannot be substituted.
"""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CASE_PATHS = (
    'examples/edi-2.0/guided-practice-valid.yaml',
    'examples/edi-2.0/small-closure-ai-takeover.yaml',
    'examples/pedagogical/mentor-conversation-valid.yaml',
)
EXPECTED = '0.6.0'


def git_bytes(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build_browser_validator(site, version, snapshots):
    if version != EXPECTED:
        return
    commit = snapshots.get(version)
    if not commit:
        raise ValueError('Browser validator requires an exact released source pin')
    paths = git_bytes('ls-tree', '-r', '--name-only', commit).decode().splitlines()
    selected = [p for p in paths if
        (p.startswith('standard/') and p.endswith(('.md', '.yaml'))) or
        (p.startswith('schemas/') and p.endswith('.json')) or
        (p.startswith(('registries/skills/', 'registries/microstructures/', 'registries/remediation/')) and p.endswith('.yaml')) or
        p == 'implementations/reference-validator/eai_validator.py']
    sources = []
    with tempfile.TemporaryDirectory(prefix='eai-pinned-validator-') as name:
        root = Path(name)
        for path in selected:
            raw = git_bytes('show', commit + ':' + path)
            sources.append({'path': path, 'text': raw.decode('utf-8'), 'sha256': sha(raw)})
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        bridge = (ROOT / 'implementations/browser-validator/bridge.py').read_bytes()
        sources.append({'path': 'bridge.py', 'text': bridge.decode('utf-8'), 'sha256': sha(bridge)})
        spec = importlib.util.spec_from_file_location('eai_pinned_refval', root / 'implementations/reference-validator/eai_validator.py')
        ref = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ref)
        canon = ref.Canon(root)
        assert canon.version == version
        examples = []
        for path in CASE_PATHS:
            raw = git_bytes('show', commit + ':' + path)
            case = yaml.safe_load(raw)
            result = ref.validate_case(case, 'CP-03', canon)
            examples.append({'id': case['id'], 'source_path': path, 'source_sha256': sha(raw),
                             'profile': 'CP-03', 'case': case, 'result': result})
    payload = {'standard_version': version, 'source_commit': commit, 'reference_validator_version': ref.VALIDATOR_VERSION,
               'files': sources, 'examples': examples}
    (site / 'validator-bundle.json').write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')
    for name in ('validator-worker.js', 'validator-ui.js'):
        shutil.copy2(ROOT / 'portal' / name, site / name)
    print(f'Built browser validator: {len(sources)} verified pinned files, {len(examples)} reference results')
