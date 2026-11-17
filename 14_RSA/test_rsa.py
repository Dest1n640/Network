import unittest

from rsa import decrypt_text, encrypt_text, generate_keys, is_prime


class RSATest(unittest.TestCase):
    def test_primes_and_invalid_keys(self):
        self.assertFalse(is_prime(-1))
        self.assertFalse(is_prime(1))
        self.assertFalse(is_prime(49))
        self.assertTrue(is_prime(61))
        for p, q in [(4, 53), (61, 61), (3, 5)]:
            with self.assertRaises(ValueError):
                generate_keys(p, q)

    def test_number_and_text_round_trip(self):
        public, private = generate_keys(61, 53)
        self.assertEqual(public, (7, 3233))
        self.assertEqual(private, (1783, 3233))
        for number in (0, 42, 61, 3232):
            self.assertEqual(pow(pow(number, *public), *private), number)
        for message in ("", "Привет, RSA! 🔐", "\x00"):
            self.assertEqual(decrypt_text(encrypt_text(message, public), private), message)

    def test_invalid_ciphertext(self):
        _, private = generate_keys(61, 53)
        for encoded in ("!!", "AA==", "//8="):
            with self.assertRaises(ValueError):
                decrypt_text(encoded, private)


if __name__ == "__main__":
    unittest.main()
