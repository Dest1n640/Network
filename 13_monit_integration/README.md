# Задание 13. Monit и уведомления

Реализованы автоматическое восстановление nginx и почтовые уведомления.
Стенд работает в Debian 12 в Docker: это позволяет выполнить Linux-задание на macOS.
Monit и nginx установлены через `apt-get install`, как в [инструкции задания](https://sheensay.ru/monit).
Готовая запись реального прогона находится в [demonstration.txt](demonstration.txt).

## Запуск

Из этой папки, при запущенном Docker:

```sh
docker compose up -d --build
```

На macOS с Colima сначала выполните `colima start`.
Если активен другой Docker context, используйте `docker --context colima compose …`.

- nginx: <http://localhost:8180>.
- Почтовый ящик Mailpit: <http://localhost:8025>.

Порты опубликованы только на loopback. Monit проверяет nginx каждые 5 секунд.
Файл [monitrc](monitrc) устанавливается как `/etc/monit/monitrc` с правами `600`.
Исходный `monitrc.txt` оставлен как предоставленный шаблон и в стенде не используется.
`init: true` нужен для корректного удаления завершённых дочерних процессов в контейнере.

## Демонстрация перезапуска nginx

```sh
docker compose exec nginx-monit monit -t
docker compose exec nginx-monit cat /run/nginx.pid
docker compose exec nginx-monit nginx -s stop
# Подождать около 10 секунд — два цикла проверки.
docker compose exec nginx-monit cat /run/nginx.pid
docker compose exec nginx-monit tail -20 /var/log/monit.log
```

Новый PID, успешное открытие страницы nginx и записи `process is not running`,
`trying to restart`, `start: '/usr/sbin/nginx'`, `process is running with pid …`
подтверждают восстановление. Нельзя останавливать службу командой `monit stop nginx`:
она также отключает её мониторинг.

## Демонстрация отправки сообщения

```sh
docker compose exec nginx-monit python3 /usr/local/bin/send_mail.py
```

Откройте Mailpit: появится письмо `Manual notification test` на `admin@localhost`.
Это реальная SMTP-доставка в локальный тестовый почтовый ящик; внешняя почта не используется.

## Интеграция

Ручной скрипт использует стандартные `smtplib` и `email` Python.
Monit отправляет уведомления самостоятельно через тот же SMTP-сервер:

```monit
set mailserver mailpit port 1025
set alert admin@localhost
```

`check process nginx` следит за PID в `/run/nginx.pid`. При отсутствии процесса
Monit выполняет `restart`, запускающий `/usr/sbin/nginx`. Дополнительно проверяется HTTP.
Письмо `Monit: nginx — Does not exist` сообщает об остановке; `Monit: nginx — Exists`
сообщает о восстановлении. В теле указаны хост, служба, время, действие и описание.
Таким образом администратор получает сообщение вне журнала; сам журнал сохранён
для диагностики и демонстрации, поскольку это требуется в первой части задания.
Очередь событий позволяет повторить отправку при временной недоступности SMTP.

Mailpit выбран как локальный почтовый сервер с веб-интерфейсом: не нужны пароли,
бот или внешний аккаунт. Для реального сервера потребуется заменить его на внешний
SMTP с TLS и авторизацией и указать настоящий адрес администратора.

## Повтор всей проверки

```sh
docker compose exec -T nginx-monit python3 -u /usr/local/bin/demo.py > demonstration.txt 2>&1
```

Проверка завершится ошибкой, если за 60 секунд не появятся новый PID, запись
о восстановлении или письма в Mailpit. Также проверяются синтаксис конфигураций
и HTTP-ответ nginx. В записи приведены реальные PID, время и идентификаторы писем.
Для сдачи можно приложить `demonstration.txt`, этот README и скриншоты двух писем
из Mailpit.

Остановить стенд:

```sh
docker compose down
```

Почта и журналы хранятся в контейнерах и теряются при их удалении или пересоздании;
сохранённая запись демонстрации остаётся в папке задания.

Источники: [инструкция Sheensay](https://sheensay.ru/monit),
[документация Monit](https://mmonit.com/monit/documentation/monit.html),
[Mailpit в Docker](https://mailpit.axllent.org/docs/install/docker/).
Видео занятия по предоставленной ссылке недоступно для чтения в этой среде.
