"""Проверка URL, домена и IP по текстовому реестру. Python 3.9+."""
import argparse
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_REGISTRY = Path(__file__).resolve().parent / 'data' / 'register.txt'


def normalize_domain(value):
    return value.strip().rstrip('.').encode('idna').decode('ascii').lower()


def parse_url(value):
    """Разобрать HTTP(S) URL; адрес без схемы считается HTTP."""
    value = value.strip()
    if not value or any(c.isspace() for c in value):
        raise ValueError('Введите URL без пробелов, например https://example.org/page')
    if '://' not in value:
        value = 'http://' + value
    try:
        parsed = urlsplit(value)
        if parsed.scheme.lower() not in ('http', 'https') or not parsed.hostname:
            raise ValueError('Нужен HTTP или HTTPS URL с доменом.')
        if parsed.username is not None or parsed.password is not None:
            raise ValueError('Введите URL без логина и пароля.')
        parsed.port  # Проверяем корректность порта.
        domain = normalize_domain(parsed.hostname)
        try:
            ipaddress.ip_address(domain)
        except ValueError:
            labels = domain.split('.')
            if len(domain) > 253 or any(
                not label or len(label) > 63 or label.startswith('-')
                or label.endswith('-')
                or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in label)
                for label in labels
            ):
                raise ValueError('Некорректное имя домена.')
    except (ValueError, UnicodeError) as exc:
        raise ValueError('Некорректный URL: ' + str(exc)) from exc
    return value, domain


def load_registry(path):
    urls, domains, ips, networks = set(), set(), set(), set()
    rows = 0
    with Path(path).open(encoding='utf-8-sig') as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                # URL сам может содержать ';': дата слева, домены и IP справа.
                date, tail = line.rstrip('\r\n').split(';', 1)
                url_field, domain_field, ip_field = tail.rsplit(';', 2)
                urls.update(v.strip() for v in url_field.split(',') if v.strip())
                domains.update(normalize_domain(v) for v in domain_field.split(',') if v.strip())
                for value in ip_field.split(','):
                    value = value.strip()
                    if not value:
                        continue
                    if '/' in value:
                        networks.add(ipaddress.ip_network(value, strict=False))
                    else:
                        ips.add(ipaddress.ip_address(value))
                rows += 1
            except (ValueError, UnicodeError) as exc:
                raise ValueError(f'Ошибка в строке {number} реестра: {exc}') from exc
    return urls, domains, ips, networks, rows


def resolve_ips(domain):
    """Получить все адреса IPv4 и IPv6, возвращённые системным DNS."""
    return {
        ipaddress.ip_address(item[4][0])
        for item in socket.getaddrinfo(domain, None, type=socket.SOCK_STREAM)
    }


def check_site(value, registry, resolver=resolve_ips):
    url, domain = parse_url(value)
    urls, domains, ips, networks, _ = registry
    result = {'url': url, 'domain': domain, 'url_match': url in urls,
              'domain_match': domain in domains, 'ips': [], 'blocked_ips': [],
              'dns_error': None}
    try:
        addresses = sorted(resolver(domain), key=lambda ip: (ip.version, int(ip)))
        result['ips'] = [str(ip) for ip in addresses]
        result['blocked_ips'] = [str(ip) for ip in addresses if ip in ips or any(
            ip.version == network.version and ip in network for network in networks
        )]
    except OSError as exc:
        result['dns_error'] = str(exc)
    return result


def print_result(result):
    print('\nПроверяемый URL:', result['url'])
    print('1. URL:', 'НАЙДЕН в реестре' if result['url_match'] else 'не найден')
    print('   Домен:', result['domain'])
    print('2. Домен:', 'НАЙДЕН в реестре' if result['domain_match'] else 'не найден')
    if result['dns_error']:
        print('3. IP: проверить не удалось. Ошибка DNS:', result['dns_error'])
    else:
        print('3. Полученные IP:', ', '.join(result['ips']) or 'нет адресов')
        print('   Совпадения IP:', ', '.join(result['blocked_ips']) or 'не найдены')
    if result['url_match'] or result['domain_match'] or result['blocked_ips']:
        print('ИТОГ: найдено совпадение с запрещённым реестром.')
    elif result['dns_error'] or not result['ips']:
        print('ИТОГ: URL и домен не найдены; проверка IP не завершена.')
    else:
        print('ИТОГ: совпадений в реестре не найдено.')
    print('Результат относится к загруженному реестру, а не к доступности сайта сейчас.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', help='URL для проверки; без аргумента — ввод с клавиатуры')
    parser.add_argument('--registry', type=Path, default=DEFAULT_REGISTRY, help='путь к реестру UTF-8')
    args = parser.parse_args()
    try:
        registry = load_registry(args.registry)
        print(f'Загружено строк реестра: {registry[4]}')
        value = args.url if args.url is not None else input('Введите URL сайта: ')
        print_result(check_site(value, registry))
    except (OSError, ValueError, EOFError) as exc:
        parser.exit(1, f'Ошибка: {exc}\n')
    except KeyboardInterrupt:
        parser.exit(130, '\nПроверка отменена.\n')


if __name__ == '__main__':
    main()
