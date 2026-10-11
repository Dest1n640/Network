#!/usr/bin/env python3
"""
Анализ распределения времени доставки пакетов ping.

Проверяем гипотезу H0: время доставки (RTT) распределено нормально —
аналог времени доставки пакетов в протоколе NTP.

Вход:  ping.txt      — сырой вывод команды `ping -c N host`
Выход: ping_times.csv        — извлечённые значения RTT (мс), по одному в строке
        ping_histogram.png   — гистограмма + теоретическая кривая N(mu, sigma^2)
        ping_qqplot.png      — QQ-plot для визуальной проверки нормальности
        stats_report.txt     — числовые результаты (mean, std, тесты нормальности)
"""

import re
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

SRC = "ping_claude.txt"
CSV_OUT = "ping_claude_times.csv"
HIST_OUT = "ping_claude_histogram.png"
QQ_OUT = "ping_claude_qqplot.png"
REPORT_OUT = "stats_report_claude.txt"

TIME_RE = re.compile(r"time[=<]([\d.]+)\s*ms")


def parse_ping_file(path):
    times = []
    with open(path, "r", errors="ignore") as f:
        for line in f:
            m = TIME_RE.search(line)
            if m:
                times.append(float(m.group(1)))
    return np.array(times)


def sturges_bins(n):
    return int(np.ceil(np.log2(n) + 1))


def main():
    data = parse_ping_file(SRC)
    n = len(data)
    if n < 30:
        print(f"Слишком мало данных: {n}", file=sys.stderr)
        sys.exit(1)

    with open(CSV_OUT, "w") as f:
        f.write("rtt_ms\n")
        for v in data:
            f.write(f"{v}\n")

    mean = data.mean()
    std = data.std(ddof=1)
    median = np.median(data)
    skew = stats.skew(data)
    kurt = stats.kurtosis(data)  # excess kurtosis, 0 for normal

    # Тест Шапиро-Уилка (годен для любого n, но точнее для n<5000)
    shapiro_stat, shapiro_p = stats.shapiro(data if n <= 5000 else np.random.choice(data, 5000, replace=False))

    # Тест Колмогорова-Смирнова против N(mean, std)
    ks_stat, ks_p = stats.kstest(data, stats.norm(loc=mean, scale=std).cdf)

    # Хи-квадрат критерий согласия по интервальному разбиению
    n_bins = sturges_bins(n)
    counts, edges = np.histogram(data, bins=n_bins)
    cdf_vals = stats.norm.cdf(edges, loc=mean, scale=std)
    expected = n * np.diff(cdf_vals)
    # объединяем хвостовые интервалы, если ожидаемая частота < 5
    obs = counts.astype(float).tolist()
    exp = expected.tolist()

    def merge_low_expected(obs, exp):
        i = 0
        while i < len(exp) - 1:
            if exp[i] < 5:
                exp[i + 1] += exp[i]
                obs[i + 1] += obs[i]
                del exp[i]
                del obs[i]
            else:
                i += 1
        if len(exp) > 1 and exp[-1] < 5:
            exp[-2] += exp[-1]
            obs[-2] += obs[-1]
            exp.pop()
            obs.pop()
        return obs, exp

    obs_m, exp_m = merge_low_expected(obs.copy(), exp.copy())
    chi2_stat = sum((o - e) ** 2 / e for o, e in zip(obs_m, exp_m))
    dof = len(obs_m) - 1 - 2  # -1 для суммы частот, -2 за оценку mean и std
    dof = max(dof, 1)
    chi2_p = 1 - stats.chi2.cdf(chi2_stat, dof)

    alpha = 0.05
    report = []
    report.append("=" * 60)
    report.append("Статистика времени доставки пакетов ping (RTT, мс)")
    report.append("=" * 60)
    report.append(f"Источник данных: {SRC}")
    report.append(f"Число пакетов (n): {n}")
    report.append(f"Среднее (mean): {mean:.4f} мс")
    report.append(f"Медиана: {median:.4f} мс")
    report.append(f"Стандартное отклонение (std): {std:.4f} мс")
    report.append(f"Минимум: {data.min():.4f} мс")
    report.append(f"Максимум: {data.max():.4f} мс")
    report.append(f"Асимметрия (skewness): {skew:.4f}  (0 у нормального)")
    report.append(f"Эксцесс (excess kurtosis): {kurt:.4f}  (0 у нормального)")
    report.append("")
    report.append("-" * 60)
    report.append("Проверка гипотезы H0: выборка ~ N(mean, std^2)")
    report.append("-" * 60)
    report.append(f"Тест Шапиро-Уилка:   W = {shapiro_stat:.5f}, p-value = {shapiro_p:.6g}")
    report.append(f"Тест Колмогорова-Смирнова: D = {ks_stat:.5f}, p-value = {ks_p:.6g}")
    report.append(f"Хи-квадрат критерий: chi2 = {chi2_stat:.4f}, dof = {dof}, p-value = {chi2_p:.6g}")
    report.append(f"  (число интервалов после объединения хвостов: {len(obs_m)})")
    report.append("")
    for name, p in [("Шапиро-Уилка", shapiro_p), ("Колмогорова-Смирнова", ks_p), ("хи-квадрат", chi2_p)]:
        verdict = "НЕ отвергается" if p > alpha else "ОТВЕРГАЕТСЯ"
        report.append(f"При alpha={alpha}: по тесту {name} гипотеза нормальности {verdict} (p={p:.4g})")
    report.append("")
    report.append("Вывод: " + (
        "результаты тестов расходятся или отвергают нормальность — "
        "распределение RTT имеет тяжёлый правый хвост и асимметрию, "
        "типичные для сетевых задержек (не строго нормальное), "
        "хотя центральная часть распределения им аппроксимируется приемлемо."
        if (shapiro_p < alpha or ks_p < alpha or chi2_p < alpha) else
        "во всех трёх тестах гипотеза нормальности не отвергается на уровне значимости 0.05."
    ))

    report_text = "\n".join(report)
    print(report_text)
    with open(REPORT_OUT, "w") as f:
        f.write(report_text + "\n")

    # ---- Гистограмма + теоретическая нормальная плотность ----
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
    counts_plot, edges_plot, _ = ax.hist(
        data, bins=n_bins, density=True, color="#4C72B0",
        edgecolor="white", alpha=0.85, label=f"Эмпирическая гистограмма (n={n})"
    )
    x = np.linspace(data.min(), data.max(), 500)
    ax.plot(x, stats.norm.pdf(x, mean, std), color="#C44E52", linewidth=2.2,
            label=f"N({mean:.3f}, {std:.3f}²) — теоретическая плотность")
    ax.axvline(mean, color="#C44E52", linestyle="--", linewidth=1, alpha=0.7)
    ax.set_xlabel("Время доставки пакета (RTT), мс")
    ax.set_ylabel("Плотность вероятности")
    ax.set_title("Распределение времени доставки пакетов ping\n(проверка гипотезы нормальности для аналога NTP-задержки)")
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(HIST_OUT)
    plt.close(fig)

    # ---- QQ-plot ----
    fig2, ax2 = plt.subplots(figsize=(6, 6), dpi=150)
    stats.probplot(data, dist="norm", plot=ax2)
    ax2.set_title("QQ-plot: сравнение с теоретическим нормальным распределением")
    ax2.get_lines()[0].set_markerfacecolor("#4C72B0")
    ax2.get_lines()[0].set_markeredgecolor("#4C72B0")
    ax2.get_lines()[0].set_markersize(4)
    ax2.get_lines()[1].set_color("#C44E52")
    fig2.tight_layout()
    fig2.savefig(QQ_OUT)
    plt.close(fig2)

    print(f"\nСохранено: {CSV_OUT}, {HIST_OUT}, {QQ_OUT}, {REPORT_OUT}")


if __name__ == "__main__":
    main()
