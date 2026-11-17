"""Учебная демонстрация RSA: число и текст в UTF-8."""

import base64
import binascii
from math import gcd, isqrt


def is_prime(number):
    if number < 2:
        return False
    return all(number % divisor for divisor in range(2, isqrt(number) + 1))


def generate_keys(p, q):
    if not is_prime(p) or not is_prime(q) or p == q:
        raise ValueError("P и Q должны быть различными простыми числами")
    n = p * q
    if n <= 255:
        raise ValueError("Произведение P и Q должно быть больше 255 для текста UTF-8")
    phi = (p - 1) * (q - 1)
    e = next(candidate for candidate in range(2, phi) if gcd(candidate, phi) == 1)
    d = pow(e, -1, phi)
    return (e, n), (d, n)


def encrypt_text(message, public_key):
    e, n = public_key
    size = (n.bit_length() + 7) // 8
    encrypted = b"".join(pow(byte, e, n).to_bytes(size, "big") for byte in message.encode("utf-8"))
    return base64.b64encode(encrypted).decode("ascii")


def decrypt_text(encoded, private_key):
    d, n = private_key
    size = (n.bit_length() + 7) // 8
    encrypted = base64.b64decode(encoded, validate=True)
    if len(encrypted) % size:
        raise ValueError("Неполный зашифрованный блок")
    blocks = (int.from_bytes(encrypted[i:i + size], "big") for i in range(0, len(encrypted), size))
    result = bytearray()
    for block in blocks:
        if block >= n:
            raise ValueError("Зашифрованный блок не меньше n")
        byte = pow(block, d, n)
        if byte > 255:
            raise ValueError("Расшифрованный блок не является байтом")
        result.append(byte)
    return result.decode("utf-8")


def main():
    try:
        p = int(input("Простое P [61]: ") or "61")
        q = int(input("Простое Q [53]: ") or "53")
        public_key, private_key = generate_keys(p, q)
        print(f"Открытый ключ (e, n): {public_key}")
        print(f"Закрытый ключ (d, n): {private_key}")

        m = int(input(f"Число m от 0 до {public_key[1] - 1} [42]: ") or "42")
        if not 0 <= m < public_key[1]:
            raise ValueError("Число m должно удовлетворять условию 0 ≤ m < n")
        encrypted_number = pow(m, *public_key)
        print(f"Зашифрованное число: {encrypted_number}")
        print(f"Расшифрованное число: {pow(encrypted_number, *private_key)}")

        message = input("Текст сообщения: ")
        encrypted = encrypt_text(message, public_key)
        decrypted = decrypt_text(encrypted, private_key)
        print(f"Зашифрованный текст (Base64): {encrypted}")
        print(f"Расшифрованный текст: {decrypted}")
        print(f"Проверка: {'успешно' if decrypted == message else 'ошибка'}")
    except (ValueError, UnicodeError, binascii.Error) as error:
        print(f"Ошибка: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
