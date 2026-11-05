"""Проверка настоящего перезапуска и SMTP-доставки; запускать в контейнере."""
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from send_mail import main as send_mail


def get(url):
    with urlopen(url, timeout=5) as response:
        return response.read()


def messages():
    return json.loads(get("http://mailpit:8025/api/v1/messages"))["messages"]


def wait_for(check):
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        result = check()
        if result:
            return result
        time.sleep(1)
    raise AssertionError("Проверка не завершилась за 60 секунд")


def main():
    print("UTC:", datetime.now(timezone.utc).isoformat(), flush=True)
    subprocess.run(["monit", "-t"], check=True)
    subprocess.run(["nginx", "-t"], check=True)
    pidfile = Path("/run/nginx.pid")
    wait_for(pidfile.exists)
    assert b"Welcome to nginx" in get("http://127.0.0.1")
    # Дождаться первого успешного цикла до имитации нового сбоя.
    time.sleep(7)
    before_manual = {m["ID"] for m in messages()}
    send_mail()
    manual = wait_for(lambda: next((m for m in messages()
        if m["ID"] not in before_manual
        and m["Subject"] == "Manual notification test"), None))
    print("Ручное письмо доставлено:", json.dumps(manual, ensure_ascii=False), flush=True)

    old_pid = pidfile.read_text().strip()
    log = Path("/var/log/monit.log")
    offset = len(log.read_text())
    before_failure = {m["ID"] for m in messages()}
    print("PID nginx до остановки:", old_pid, flush=True)
    # Останавливаем nginx напрямую: monit stop отключил бы мониторинг.
    subprocess.run(["nginx", "-s", "stop"], check=True)
    new_pid = wait_for(lambda: pidfile.read_text().strip()
        if pidfile.exists() and pidfile.read_text().strip() != old_pid else None)
    wait_for(lambda: "process is running" in log.read_text()[offset:])
    assert b"Welcome to nginx" in get("http://127.0.0.1")
    alert = wait_for(lambda: next((m for m in messages()
        if m["ID"] not in before_failure and "nginx" in m["Subject"]
        and "does not exist" in m["Subject"].lower()), None))
    print("PID nginx после восстановления:", new_pid)
    print("HTTP nginx после восстановления: 200 OK")
    print("Лог Monit после остановки:\n" + log.read_text()[offset:])
    print("Автоматическое письмо:", json.dumps(alert, ensure_ascii=False))
    detail = json.loads(get("http://mailpit:8025/api/v1/message/" + alert["ID"]))
    print("Текст автоматического письма:\n" + detail["Text"])
    print("PASS: nginx восстановлен Monit, ручное и автоматическое письма доставлены")


if __name__ == "__main__":
    main()
