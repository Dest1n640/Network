import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from main import hostname, url_lists, rdap


class Tests(unittest.TestCase):
    def test_hostname(self):
        self.assertEqual(hostname('https://WWW.Example.com:443/a?q=1'), 'www.example.com')
        self.assertEqual(hostname('https://пример.рф/'), 'xn--e1afmkfd.xn--p1ai')
        for url in ('http://example.com', 'https://127.0.0.1/', 'https://[::1]/', 'https://bad_domain.com', 'https:///x'):
            self.assertIsNone(hostname(url))

    def test_stream(self):
        payload = '{"padding":"' + 'x' * 65500 + '","urls": ["https://example.com/a]b", "http://x.ru"],"urls": []}'
        self.assertEqual(list(url_lists(io.StringIO(payload))), ['https://example.com/a]b', 'http://x.ru'])
        with self.assertRaises(ValueError):
            list(url_lists(io.StringIO('{"urls": ["unfinished')))

    def test_rdap_errors(self):
        for code, body, expected in ((404, b'{"errorCode":404}', 'not_found'), (429, b'{}', 'unknown'), (404, b'<html>error</html>', 'unknown')):
            error = HTTPError('https://rdap.example', code, 'error', {}, io.BytesIO(body))
            with patch('main.urlopen', side_effect=error):
                self.assertEqual(rdap('example.com')['status'], expected)


if __name__ == '__main__':
    unittest.main()
