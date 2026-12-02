#!/usr/bin/env python3
"""Local, content-addressed reusable figure assets; never fetch on page load."""
import argparse
import fcntl
import hashlib
import json
import os
import re
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / 'private' / 'figure_assets'
CATEGORIES = {'status': '状态与评价', 'agents': '模型与智能体', 'perception': '视觉与证据',
              'embodied': '具身与交互', 'navigation': '导航与空间', 'general': '通用图形'}
MIMES = {'png': 'image/png', 'jpg': 'image/jpeg', 'webp': 'image/webp'}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def read_catalog():
    path = STORE / 'catalog.json'
    value = json.loads(path.read_text()) if path.exists() else {'schema_version': 1, 'updated_at': None, 'items': []}
    if value.get('schema_version') != 1 or not isinstance(value.get('items'), list):
        raise ValueError('素材目录版本无效')
    ids = set()
    for item in value['items']:
        if not re.fullmatch(r'icon-[a-f0-9]{16}', item.get('id', '')) or item['id'] in ids:
            raise ValueError('素材标识无效或重复')
        ids.add(item['id'])
        if (not re.fullmatch(r'[a-f0-9]{64}', item.get('sha256', '')) or
                item.get('format') not in MIMES or item.get('category') not in CATEGORIES):
            raise ValueError('素材记录不完整')
    return value


@contextmanager
def locked():
    STORE.mkdir(parents=True, exist_ok=True)
    with (STORE / '.catalog.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield
        fcntl.flock(stream, fcntl.LOCK_UN)


def safe_url(value):
    return value if re.match(r'^https?://[^\s]+$', value or '') else None


def register(file, name, category='general', tags=(), source_kind='user-supplied', source_url='',
             creator='', license_label='待核实', license_status='unknown', license_url='',
             attribution='', usage='', source_reference=''):
    if category not in CATEGORIES or source_kind not in {'generated', 'external', 'user-supplied', 'native'}:
        raise ValueError('素材类别或来源类型无效')
    if license_status not in {'documented', 'unknown'}:
        raise ValueError('许可状态无效')
    file = Path(file).resolve()
    blob = file.read_bytes()
    if len(blob) > 20 * 1024 * 1024:
        raise ValueError('单个素材最多20MiB')
    if blob.startswith(b'\x89PNG\r\n\x1a\n'):
        fmt = 'png'
    elif blob.startswith(b'\xff\xd8\xff'):
        fmt = 'jpg'
    elif blob[:4] == b'RIFF' and blob[8:12] == b'WEBP':
        fmt = 'webp'
    else:
        raise ValueError('当前支持PNG、JPEG和WebP；不接收活动文档')
    sha = hashlib.sha256(blob).hexdigest()
    origin = {'kind': source_kind, 'url': safe_url(source_url), 'creator': creator,
              'license': {'label': license_label, 'status': license_status, 'url': safe_url(license_url),
                          'attribution': attribution}, 'registered_at': stamp()}
    with locked():
        catalog = read_catalog()
        item = next((x for x in catalog['items'] if x['sha256'] == sha), None)
        if item is None:
            item = {'id': 'icon-' + sha[:16], 'name': name[:160], 'category': category, 'tags': [],
                    'sha256': sha, 'format': fmt, 'bytes': len(blob), 'created_at': stamp(),
                    'origins': [], 'usages': [], 'source_references': []}
            catalog['items'].append(item)
        item['tags'] = sorted(set(item['tags']) | {str(t)[:100] for t in tags})
        signature = lambda o: (o['kind'], o['url'], o['creator'], json.dumps(o['license'], sort_keys=True))
        if not any(signature(o) == signature(origin) for o in item['origins']):
            item['origins'].append(origin)
        if usage and usage not in item['usages']:
            item['usages'].append(usage[:240])
        if source_reference and source_reference not in item['source_references']:
            item['source_references'].append(source_reference)
        target = STORE / 'files' / (sha + '.' + fmt)
        target.parent.mkdir(exist_ok=True)
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != sha:
            raise ValueError('已有素材校验失败，不覆盖')
        if not target.exists():
            target.write_bytes(blob)
        catalog['updated_at'] = stamp()
        temporary = STORE / 'catalog.json.tmp'
        temporary.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
        os.replace(temporary, STORE / 'catalog.json')
    return item['id']


def response(query):
    if any(len(v) != 1 for v in query.values()) or set(query) - {'asset', 'download'}:
        raise ValueError('素材查询无效')
    catalog = read_catalog()
    ident = query.get('asset', [None])[0]
    if ident is None:
        items = []
        for item in catalog['items']:
            row = {k: v for k, v in item.items() if k != 'source_references'}
            row['preview_url'] = '/api/figure-assets?asset=' + row['id']
            row['download_url'] = row['preview_url'] + '&download=1'
            row['category_label'] = CATEGORIES[row['category']]
            items.append(row)
        body = {'schema_version': 1, 'updated_at': catalog['updated_at'], 'items': items,
                'categories': [{'id': k, 'name': v} for k, v in CATEGORIES.items()]}
        return json.dumps(body, ensure_ascii=False).encode(), 'application/json; charset=utf-8', None
    if not re.fullmatch(r'icon-[a-f0-9]{16}', ident):
        raise KeyError(ident)
    item = next((v for v in catalog['items'] if v['id'] == ident), None)
    if item is None:
        raise KeyError(ident)
    folder = (STORE / 'files').resolve()
    path = (folder / (item['sha256'] + '.' + item['format'])).resolve()
    if path.parent != folder:
        raise ValueError('素材文件边界无效')
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != item['sha256']:
        raise ValueError('素材内容与登记校验不符')
    filename = ident + '.' + item['format'] if query.get('download') == ['1'] else None
    return blob, MIMES[item['format']], filename


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('register', help='显式登记本地已获得的素材；相同SHA自动合并使用记录')
    p.add_argument('--file', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--category', choices=CATEGORIES, default='general')
    p.add_argument('--tag', action='append', default=[])
    p.add_argument('--source-kind', choices=['generated', 'external', 'user-supplied', 'native'], default='user-supplied')
    for name in ['source-url', 'creator', 'license-url', 'attribution', 'usage', 'source-reference']:
        p.add_argument('--' + name, default='')
    p.add_argument('--license-label', default='待核实')
    p.add_argument('--license-status', choices=['documented', 'unknown'], default='unknown')
    sub.add_parser('list')
    args = vars(parser.parse_args())
    command = args.pop('command')
    if command == 'list':
        print(response({})[0].decode())
    else:
        args['tags'] = args.pop('tag')
        print(register(**args))


if __name__ == '__main__':
    main()
