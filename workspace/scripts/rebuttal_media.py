"""SHA-bound local author-response illustrations for portable, offline reports."""
import copy
import hashlib
from pathlib import Path
import re

MAX_FILE = 10 * 1024 * 1024
MAX_TOTAL = 24 * 1024 * 1024


def collect(workspace, web_root):
    """Return a portable workspace, media members, and a readable case/figure page.

    Only explicitly referenced raster assets in this project's two reviewed web
    directories qualify. No file-source locators, arbitrary paths or network.
    A present URL without its byte SHA is an error, never an unverified export.
    """
    portable = copy.deepcopy(workspace)
    pid = portable.get('project_id', '')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', pid):
        raise ValueError('Invalid author-response project identity')
    web = Path(web_root).resolve()
    members = {}
    lines = ['# Reviewed author-response illustrations', '',
             'Internal report material. Case inspection and measured results retain their own scope; '
             'these files are not conference supplementary uploads.', '']

    def asset(record, field, digest_field):
        url = record.get(field)
        if not url:
            return None
        match = re.fullmatch(r'/assets/(rebuttal-cases|rebuttal-figures)/' + re.escape(pid)
                             + r'/([A-Za-z0-9_-]+\.(?:png|jpg|jpeg|webp))', url)
        sha = record.get(digest_field)
        if not match or not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha):
            raise ValueError('Reviewed media requires a bounded project URL and byte SHA')
        path = web / url.lstrip('/')
        allowed = web / 'assets' / match[1] / pid
        if not path.is_file() or path.resolve().parent != allowed or not allowed.is_relative_to(web):
            raise ValueError('Reviewed media cannot escape its project directory')
        size = path.stat().st_size
        if not 0 < size <= MAX_FILE:
            raise ValueError('Reviewed illustration exceeds its per-file bound')
        with path.open('rb') as handle:
            raw = handle.read(MAX_FILE + 1)
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError('Reviewed illustration changed; recheck its source binding')
        valid = (raw.startswith(b'\x89PNG\r\n\x1a\n') if path.suffix == '.png' else
                 raw.startswith(b'\xff\xd8\xff') if path.suffix in {'.jpg', '.jpeg'} else
                 raw.startswith(b'RIFF') and raw[8:12] == b'WEBP')
        if not valid:
            raise ValueError('Reviewed illustration is not the declared raster type')
        name = 'media/' + match[1] + '/' + match[2]
        if name not in members and sum(map(len, members.values())) + len(raw) > MAX_TOTAL:
            raise ValueError('Reviewed illustrations exceed the combined bound')
        members[name] = raw
        record[field] = name
        # Private source paths are not needed to interpret the portable picture.
        record.pop('inspection_path', None)
        return name

    gallery = portable.get('evidence_cases') or {}
    lines += [str(gallery.get('title') or 'Cases'), str(gallery.get('summary') or ''), '']
    for case in gallery.get('cases', []):
        name = asset(case, 'image_url', 'inspection_sha256')
        if not name:
            continue
        lines += ['## ' + str(case.get('case_id', 'Case')), '![](' + name + ')', '']
        for key in ['question', 'gt_answer', 'prediction', 'observation', 'limits', 'visual_audit_state']:
            if key in case:
                value = str(case[key])
                fence = '`' * max(3, 1 + max((len(x) for x in re.findall(r'`+', value)), default=0))
                lines += ['**' + key + '**', fence + 'text', value, fence, '']
    for table in portable.get('evidence_tables', []) + portable.get('presentation_assets', []):
        name = asset(table, 'figure_url', 'figure_sha256')
        if not name:
            continue
        lines += ['## ' + str(table.get('title', 'Evidence')), '![](' + name + ')',
                  str(table.get('figure_caption') or ''), str(table.get('note') or ''), '']
        columns, rows = table.get('columns', []), table.get('rows', [])
        def cell(value):
            return str(value).replace('|', '\\|').replace('\n', '<br>')
        if columns:
            lines += ['| ' + ' | '.join(map(cell, columns)) + ' |',
                      '| ' + ' | '.join('---' for _ in columns) + ' |']
            lines += ['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows]
            lines.append('')
    return portable, members, ('\n'.join(lines) + '\n').encode()
