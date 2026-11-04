"""Проверки запускаются командой python3 -m unittest -v."""
import ipaddress
import socket
import tempfile
import unittest
from pathlib import Path

from main import check_site, load_registry, parse_url


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        path = Path(self.temp.name) / 'register.txt'
        path.write_text(
            '2017-11-01;http://bad.test/a;b,http://other.test/;bad.test,other.test;192.0.2.1\n'
            '2017-11-02;;;198.51.100.0/24,2001:db8::1\n'
            '2017-11-03;;domain.test;\n', encoding='utf-8')
        self.registry = load_registry(path)

    def test_url_with_semicolon_and_multiple_values(self):
        result = check_site('http://bad.test/a;b', self.registry, lambda _: set())
        self.assertTrue(result['url_match'])
        self.assertTrue(result['domain_match'])
        self.assertIn('http://other.test/', self.registry[0])
        self.assertEqual(self.registry[4], 3)

    def test_domain_and_empty_fields(self):
        result = check_site('https://DOMAIN.test./page', self.registry, lambda _: set())
        self.assertFalse(result['url_match'])
        self.assertTrue(result['domain_match'])

    def test_all_ips_and_subnet(self):
        addresses = {ipaddress.ip_address(ip) for ip in
                     ['192.0.2.1', '198.51.100.42', '2001:db8::1', '203.0.113.1']}
        result = check_site('https://clean.test', self.registry, lambda _: addresses)
        self.assertEqual(len(result['blocked_ips']), 3)
        self.assertEqual(len(result['ips']), 4)

    def test_no_match(self):
        result = check_site('clean.test', self.registry,
                            lambda _: {ipaddress.ip_address('203.0.113.1')})
        self.assertFalse(result['url_match'] or result['domain_match'] or result['blocked_ips'])

    def test_dns_error_keeps_other_results(self):
        def fail(_):
            raise socket.gaierror('DNS unavailable')
        result = check_site('http://bad.test/a;b', self.registry, fail)
        self.assertTrue(result['url_match'])
        self.assertIsNotNone(result['dns_error'])

    def test_invalid_url_and_idn(self):
        for value in ['', 'ftp://example.org', 'http://', 'http://a:abc', 'bad host', 'http://-bad.org']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_url(value)
        self.assertEqual(parse_url('https://пример.рф/')[1], 'xn--e1afmkfd.xn--p1ai')
        self.assertEqual(parse_url('http://[2001:db8::1]/')[1], '2001:db8::1')


if __name__ == '__main__':
    unittest.main()
