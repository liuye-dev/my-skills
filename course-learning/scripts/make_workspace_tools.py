"""Create a self-contained task runner from reusable skill scripts; never overwrite a job."""
import argparse
import datetime
from pathlib import Path
import re
import shutil
import sys

from cache_common import sha256, write_json


def create(workspace, name, sources, renderer=None, office=None):
    workspace = Path(workspace).resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError('Workspace must be a directory.')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', name):
        raise ValueError('Use an ASCII job name containing letters, numbers, underscores or hyphens.')
    sources = [Path(p).resolve(strict=True) for p in sources]
    if not sources or any(p.suffix.lower() not in ('.pdf', '.pptx', '.ppt') or not p.is_file() for p in sources):
        raise ValueError('Sources must be existing PDF, PPTX or PPT files.')
    template_dir = Path(__file__).resolve().parent
    files = {'cache_common.py', 'run_cache.py'}
    suffixes = {p.suffix.lower() for p in sources}
    if '.pdf' in suffixes:
        files.add('cache_pdf.py')
    if suffixes & {'.ppt', '.pptx'}:
        files.update(('cache_pptx.py', 'office_cli.py'))
    for name_in_skill in files:
        if not (template_dir / name_in_skill).is_file():
            raise FileNotFoundError(template_dir / name_in_skill)
    task = workspace / 'cache' / '_tools' / name
    if not task.resolve().is_relative_to(workspace):
        raise ValueError('Task directory escapes the workspace.')
    task.mkdir(parents=True, exist_ok=False)
    copies = {}
    for file in sorted(files):
        local = 'run.py' if file == 'run_cache.py' else file
        shutil.copyfile(template_dir / file, task / local)
        copies[local] = {'template': file, 'sha256': sha256(task / local)}
    config = {'schema_version': 3, 'sources': [str(p) for p in sources],
              'renderer': renderer, 'office': office,
              'created_at': datetime.datetime.now().astimezone().isoformat()}
    write_json(task / 'job.json', config)
    write_json(task / 'template-provenance.json', {'skill': 'course-learning', 'files': copies})
    return task / 'run.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--source', type=Path, nargs='+', required=True)
    parser.add_argument('--renderer', help='Optional pdftoppm path, stored only in this job.')
    parser.add_argument('--office', help='Optional LibreOffice/soffice path, stored only in this job.')
    a = parser.parse_args()
    try:
        print(create(a.workspace, a.name, a.source, a.renderer, a.office))
        return 0
    except (OSError, ValueError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
