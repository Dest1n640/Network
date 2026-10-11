from pathlib import Path

mac = input("Введите MAC-адрес (например F0-79-59-70-A7-20): ")
prefix = mac.strip().upper().replace("-", "")[:6]

with open(Path(__file__).with_name("mac-vendor.txt"), encoding="utf-8") as f:
    vendors = dict(line.rstrip("\n").split("\t", 1) for line in f if "\t" in line)

print("Производитель:", vendors.get(prefix, "не найден"))
