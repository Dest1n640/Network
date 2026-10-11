#!/usr/bin/env python3
"""
Расчёт объёма адресного пространства IPv4, попавшего в списки блокировки.

Для каждой подсети вида a.b.c.d/N размер вычисляется как 2^(32-N)
(32 бита адреса минус N бит маски = число варьируемых бит хоста).

Скрипт считает:
  1) "Номинальную" сумму размеров всех подсетей из файла (простое
     сложение 2^(32-N) по каждой строке, без учёта пересечений).
  2) "Уникальный" объём адресного пространства — объединение всех
     диапазонов с устранением пересечений/вложенных подсетей, так как
     в реальных списках блокировки одни подсети нередко являются
     частью других (более крупных) подсетей, и наивное суммирование
     задвоило бы такие адреса.

Использует только стандартную библиотеку Python (модуль ipaddress).
"""

import ipaddress
from collections import Counter
from pathlib import Path

INPUT_FILE = "/mnt/user-data/uploads/blocked-networks.txt"


def load_networks(path: str):
    """Читает файл со списком подсетей (по одной на строку), пропуская
    пустые строки и убирая посторонние пробельные символы (в т.ч. \r)."""
    networks = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                net = ipaddress.ip_network(line, strict=False)
            except ValueError as exc:
                raise ValueError(f"Некорректная строка {lineno}: {line!r} ({exc})")
            networks.append(net)
    return networks


def main():
    networks = load_networks(INPUT_FILE)
    total_entries = len(networks)

    # --- 1. Номинальная сумма (без учёта пересечений) -------------------
    nominal_total = sum(net.num_addresses for net in networks)

    # Распределение по размерам маски /N — сколько подсетей и адресов
    # приходится на каждую длину префикса
    by_prefix = Counter()
    addrs_by_prefix = Counter()
    for net in networks:
        by_prefix[net.prefixlen] += 1
        addrs_by_prefix[net.prefixlen] += net.num_addresses

    # --- 2. Объединение диапазонов (устранение пересечений/вложенности) -
    collapsed = list(ipaddress.collapse_addresses(networks))
    unique_total = sum(net.num_addresses for net in collapsed)

    overlap_addresses = nominal_total - unique_total

    # ---------------------------------------------------------------
    print(f"Прочитано подсетей из файла:              {total_entries}")
    print()
    print("Распределение по маскам (/N: количество подсетей -> адресов):")
    for prefix in sorted(by_prefix):
        print(f"  /{prefix:<2d}: {by_prefix[prefix]:>5d} подсетей -> "
              f"{addrs_by_prefix[prefix]:>12,d} адресов".replace(",", " "))
    print()
    print(f"Номинальная сумма адресов (просто сложить 2^(32-N)):")
    print(f"    {nominal_total:,} адресов".replace(",", " "))
    print()
    print(f"После объединения пересекающихся/вложенных подсетей "
          f"осталось {len(collapsed)} непересекающихся блоков.")
    print(f"Уникальный (реальный) объём адресного пространства:")
    print(f"    {unique_total:,} адресов".replace(",", " "))
    print()
    if overlap_addresses:
        print(f"Разница (адреса, учтённые более одного раза из-за "
              f"пересечений/вложенности): {overlap_addresses:,} адресов".replace(",", " "))
    else:
        print("Пересечений между подсетями не обнаружено — обе суммы совпадают.")

    print()
    print("Для сравнения:")
    print(f"    Всё адресное пространство IPv4 (2^32):      {2**32:,} адресов".replace(",", " "))
    print(f"    Доля от всего IPv4-пространства (уникальная): "
          f"{unique_total / 2**32 * 100:.4f}%")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Расчёт объёма адресного пространства IPv4, попавшего в списки блокировки.

Для каждой подсети вида a.b.c.d/N размер вычисляется как 2^(32-N)
(32 бита адреса минус N бит маски = число варьируемых бит хоста).
"""

import ipaddress
from collections import Counter

INPUT_FILE = "blocked-networks.txt"


def load_networks(path: str):
    """Читает файл со списком подсетей (по одной на строку)."""
    networks = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                net = ipaddress.ip_network(line, strict=False)
            except ValueError as exc:
                raise ValueError(f"Некорректная строка {lineno}: {line!r} ({exc})")
            networks.append(net)
    return networks


def main():
    networks = load_networks(INPUT_FILE)
    total_entries = len(networks)

    # Номинальная сумма (простое сложение 2^(32-N) по каждой строке)
    nominal_total = sum(net.num_addresses for net in networks)

    # Распределение по маскам /N
    by_prefix = Counter()
    addrs_by_prefix = Counter()
    for net in networks:
        by_prefix[net.prefixlen] += 1
        addrs_by_prefix[net.prefixlen] += net.num_addresses

    # Объединение пересекающихся/вложенных подсетей (на случай дублей)
    collapsed = list(ipaddress.collapse_addresses(networks))
    unique_total = sum(net.num_addresses for net in collapsed)

    print(f"Прочитано подсетей: {total_entries}")
    print()
    for prefix in sorted(by_prefix):
        print(f"/{prefix}: {by_prefix[prefix]} подсетей -> {addrs_by_prefix[prefix]} адресов")
    print()
    print(f"Номинальная сумма адресов: {nominal_total}")
    print(f"После устранения пересечений (уникальных блоков: {len(collapsed)}): {unique_total}")
    print(f"Доля от всего IPv4 (2^32): {unique_total / 2**32 * 100:.4f}%")


if __name__ == "__main__":
    main()