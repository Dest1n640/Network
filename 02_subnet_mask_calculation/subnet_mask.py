try:
    p = int(input("Введите префикс (0-32): "))
except ValueError:
    raise SystemExit("Ошибка: нужно ввести целое число от 0 до 32")

if not 0 <= p <= 32:
    raise SystemExit("Ошибка: значение должно быть в диапазоне от 0 до 32")

bits = "1" * p + "0" * (32 - p)
o = [str(int(bits[i : i + 8], 2)) for i in range(0, 32, 8)]
print("Маска подсети:", ".".join(o))
