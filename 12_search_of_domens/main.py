"""Извлечение HTTPS-доменов из snapshot и проверка .com через RDAP. Python 3.9+."""
import argparse
import csv
import gzip
import ipaddress
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def hostname(url):
    try:
        parsed = urlsplit(url)
        if parsed.scheme.lower() != 'https' or not parsed.hostname:
            return None
        domain = parsed.hostname.rstrip('.').encode('idna').decode().lower()
        try:
            ipaddress.ip_address(domain)
            return None
        except ValueError:
            pass
        if len(domain) > 253 or not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', p) for p in domain.split('.')):
            return None
        return domain if '.' in domain else None
    except (ValueError, UnicodeError):
        return None


def url_lists(source):
    """Читаем только поля urls, не загружая гигабайтный JSON целиком."""
    buffer = ''
    decoder = json.JSONDecoder()
    marker = re.compile(r'"urls"\s*:\s*')
    while True:
        chunk = source.read(65536)
        buffer += chunk
        while True:
            match = marker.search(buffer)
            if not match:
                buffer = buffer[-32:]
                break
            try:
                values, end = decoder.raw_decode(buffer, match.end())
            except json.JSONDecodeError:
                buffer = buffer[match.start():]
                if not chunk:
                    raise ValueError('Оборванное поле urls')
                break
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                raise ValueError('Поле urls должно быть списком строк')
            yield from values
            buffer = buffer[end:]
        if not chunk:
            return


def rdap(domain):
    url = 'https://rdap.verisign.com/com/v1/domain/' + domain
    http_status = None
    try:
        with urlopen(Request(url, headers={'User-Agent': 'Network-course/1.0'}), timeout=20) as response:
            http_status = response.status
            raw = response.read().decode()
        data = json.loads(raw)
        status = 'registered' if data.get('objectClassName') == 'domain' else 'unknown'
    except HTTPError as exc:
        http_status = exc.code
        raw = exc.read().decode(errors='replace')
        try:
            data = json.loads(raw)
        except ValueError:
            data = {}
        status = 'not_found' if exc.code == 404 and (not raw or data.get('errorCode') == 404) else 'unknown'
    except (OSError, URLError, ValueError) as exc:
        raw, status = str(exc), 'unknown'
    return {'domain': domain, 'status': status, 'http_status': http_status, 'checked_at': datetime.now(timezone.utc).isoformat(), 'url': url, 'response': raw}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, default=ROOT / 'data/snapshot.json.gz')
    parser.add_argument('--check', type=int, default=0, help='число .com для RDAP; 0 — только извлечение')
    args = parser.parse_args()
    output = ROOT / 'results'
    output.mkdir(exist_ok=True)
    examples = {}
    count = 0
    opener = gzip.open if args.registry.suffix == '.gz' else open
    with opener(args.registry, 'rt', encoding='utf-8') as source:
        for url in url_lists(source):
            count += 1
            domain = hostname(url)
            if domain:
                examples.setdefault(domain, url)
    with (output / 'https_domains.csv').open('w', encoding='utf-8', newline='') as target:
        writer = csv.writer(target)
        writer.writerow(['domain', 'source_https_url'])
        writer.writerows(sorted(examples.items()))
    # shortcut: проверяем только имена второго уровня .com, для других зон нужен их RDAP/WHOIS.
    candidates = sorted(d for d in examples if d.endswith('.com') and d.count('.') == 1)
    print(f'URL: {count}; HTTPS-доменов: {len(examples)}; доменов второго уровня .com: {len(candidates)}', flush=True)
    with (output / 'rdap.jsonl').open('a', encoding='utf-8') as target:
        for domain in candidates[:args.check]:
            result = rdap(domain)
            result['source_https_url'] = examples[domain]
            target.write(json.dumps(result, ensure_ascii=False) + '\n')
            target.flush()
            print(domain, result['status'], flush=True)
            time.sleep(0.3)


if __name__ == '__main__':
    main()
