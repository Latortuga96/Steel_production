"""Reproduce results from archived source in a temporary, empty working directory."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

import pandas as pd


TABLES = [
    'data_inventory.csv', 'observations.csv', 'monthly_activity.csv',
    'monthly_production.csv', 'coverage.csv', 'monthly_production_estimates.csv',
    'inferred_states.csv', 'model_comparison.csv', 'spatial_separability.csv',
    'feature_ablation.csv', 'uncertainty_propagation.csv',
]


def reproduce(archive, data):
    """Extract source only, run the CLI, compare tables, then remove temporary files."""
    with tempfile.TemporaryDirectory(prefix='qairbon-repro-') as directory:
        clean = Path(directory).resolve()
        # Establish the deletion boundary before TemporaryDirectory cleans up.
        if clean.parent != Path(tempfile.gettempdir()).resolve():
            raise ValueError('Unexpected reproduction directory')
        with ZipFile(archive) as bundle:
            for entry in bundle.infolist():
                target = (clean / entry.filename).resolve()
                if not target.is_relative_to(clean):
                    raise ValueError(f'Unsafe archive entry: {entry.filename}')
                if not entry.filename.startswith('outputs/'):
                    bundle.extract(entry, clean)

        probe = subprocess.check_output(
            [sys.executable, '-c',
             'from pathlib import Path; import qairbon_steel; print(Path(qairbon_steel.__file__).resolve())'],
            cwd=clean, text=True,
        ).strip()
        if not Path(probe).is_relative_to(clean):
            raise RuntimeError(f'Imported source outside reproduction directory: {probe}')
        if (clean / 'outputs').exists():
            raise RuntimeError('Reproduction must start without precomputed results')

        command = [sys.executable, '-m', 'qairbon_steel.cli', 'all',
                   '--config', 'config.example.yaml', '--data', str(data)]
        result = subprocess.run(command, cwd=clean, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f'Reproduction failed:\n{result.stdout}\n{result.stderr}')
        for name in TABLES:
            original = pd.read_csv(archive.parent / name)
            rebuilt = pd.read_csv(clean / 'outputs' / name)
            pd.testing.assert_frame_equal(
                original, rebuilt, check_exact=False, rtol=1e-12, atol=1e-12,
            )
        check = json.loads((clean / 'outputs/verification.json').read_text(encoding='utf-8'))
        code_hashes = {
            str(path.relative_to(clean)).replace('\\', '/'):
                hashlib.sha256(path.read_bytes()).hexdigest()
            for folder in ['qairbon_steel', 'tests', 'scripts']
            for path in sorted((clean / folder).rglob('*.py'))
        }
        evidence = {
            'status': 'passed',
            'environment': 'same dependency environment; isolated archived source',
            'source_import_verified': True,
            'started_without_outputs': True,
            'temporary_directory_removed': True,
            'source_code_sha256': code_hashes,
            'compared_tables': TABLES,
            'numeric_relative_tolerance': 1e-12,
            'tests_passed': check['tests_passed'],
            'report_pages': check['report_pages'],
        }
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=Path('outputs/submission.zip'))
    parser.add_argument('--data', type=Path, default=Path('data'))
    args = parser.parse_args()
    archive = args.archive.resolve()
    evidence = reproduce(archive, args.data.resolve())
    (archive.parent / 'clean_reproduction.json').write_text(
        json.dumps(evidence, indent=2), encoding='utf-8',
    )
    print(f"Reproduction passed: {len(TABLES)} tables, "
          f"{evidence['tests_passed']} tests, {evidence['report_pages']}-page report.")


if __name__ == '__main__':
    main()
