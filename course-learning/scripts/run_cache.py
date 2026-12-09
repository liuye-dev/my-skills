"""Workspace runner template; instantiate as cache/_tools/<job>/run.py."""
import argparse
import datetime
import json
from pathlib import Path
import sys

from cache_common import copy_source, load_manifest, sha256, write_json


def convert_ppt(source, output, config):
    import office_cli
    office_cli.convert_legacy(source, output, config.get('office'))
    return 'LibreOffice headless conversion to Open XML presentation'


def render_pptx(cache, config):
    import office_cli
    office_cli.render(cache, config.get('office'), config.get('renderer'))


def find_original_ppt(cache_root, digest):
    for d in sorted(cache_root.iterdir()):
        if d.is_dir() and d.name != '_tools':
            try:
                if load_manifest(d).get('original_source', {}).get('sha256') == digest:
                    return d
            except (OSError, ValueError):
                pass
    return None


def process(source, config, task_dir, cache_root, extract_only):
    source = Path(source).expanduser()
    if not source.is_absolute():
        source = task_dir / source
    source = source.resolve(strict=True)
    suffix = source.suffix.lower()
    if suffix == '.pdf':
        import cache_pdf
        result = cache_pdf.extract(source, cache_root)
        cache = Path(result['cache'])
        report = cache_pdf.check(cache, True) if extract_only else cache_pdf.render(cache, config.get('renderer'))
    elif suffix in ('.ppt', '.pptx'):
        import cache_pptx
        digest = sha256(source)
        cache = find_original_ppt(cache_root, digest) if suffix == '.ppt' else None
        if cache:
            cache_pptx.check(cache, True)
        else:
            converted = source
            conversion_method = None
            if suffix == '.ppt':
                converted = task_dir / 'converted' / digest[:12] / (source.stem + '.pptx')
                provenance = converted.parent / 'conversion.json'
                if converted.exists():
                    record = json.loads(provenance.read_text(encoding='utf-8'))
                    if record['original_sha256'] != digest or record['converted_sha256'] != sha256(converted):
                        raise ValueError('Conversion fingerprint mismatch; inspect the task conversion directory.')
                    conversion_method = record.get('method', 'Recorded legacy-PPT conversion')
                else:
                    conversion_method = convert_ppt(source, converted, config)
                    write_json(provenance, {'original_sha256': digest, 'converted_sha256': sha256(converted),
                                            'method': conversion_method})
            result = cache_pptx.extract(converted, cache_root)
            cache = Path(result['cache'])
            if suffix == '.ppt':
                m = load_manifest(cache)
                if (cache / 'source.ppt').exists():
                    if sha256(cache / 'source.ppt') != digest:
                        raise ValueError('Original PPT copy conflict.')
                else:
                    copy_source(source, cache / 'source.ppt', digest)
                m['original_source'] = {'location': str(source), 'copy': 'source.ppt', 'sha256': digest,
                                        'conversion': conversion_method,
                                        'converted_copy': 'source.pptx', 'converted_sha256': m['sha256']}
                write_json(cache / 'manifest.json', m)
                readme = cache / 'README.md'
                note = '\n原始旧版文件：[source.ppt](source.ppt)。`source.pptx` 是用于提取与渲染的转换副本，转换来源和哈希见清单。\n'
                text = readme.read_text(encoding='utf-8')
                if note not in text:
                    readme.write_text(text + note, encoding='utf-8')
        if not extract_only:
            render_pptx(cache, config)
        report = cache_pptx.check(cache, extract_only)
    else:
        raise ValueError(f'Unsupported source format: {suffix}')
    return {'source': str(source), 'cache': str(cache), 'verification': report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract-only', action='store_true', help='Leave page rendering for a later run.')
    args = parser.parse_args()
    task_dir = Path(__file__).resolve().parent
    # Generated jobs live exactly at <workspace>/cache/_tools/<job>/run.py.
    cache_root = task_dir.parent.parent
    if task_dir.parent.name != '_tools' or cache_root.name != 'cache':
        parser.error('Create a workspace job with make_workspace_tools.py before running this template.')
    config = json.loads((task_dir / 'job.json').read_text(encoding='utf-8'))
    results, failed = [], False
    for source in config['sources']:
        print(f'Processing: {source}', flush=True)
        try:
            result = process(source, config, task_dir, cache_root, args.extract_only)
        except Exception as error:
            result = {'source': source, 'error': str(error)}
            failed = True
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        write_json(task_dir / 'results.json', {'last_run': datetime.datetime.now().astimezone().isoformat(), 'results': results})
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
