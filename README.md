# Дашборды Grafana для cherryserver

Grafana читает папку `dashboards` из ветки `main` через Git Sync примерно раз в
минуту. Доступ только на чтение: из интерфейса Grafana изменения не сохраняются.
Webhook не используется. Алерты и текст Telegram хранятся в `config-cherryserver`.

| Файл | Что показывает |
|---|---|
| `server-overview` | Общее состояние сервера |
| `containers-overview` | Контейнеры |
| `external-uptime` | Доступность сайта |
| `lewo-service` | Состояние Lewo: пробы, запросы, воркеры, ошибки |
| `server-capacity` | Диск, память, ожидание ресурсов |
| `telemetry-b2` | Loki, Tempo и запросы к Backblaze B2 |
| `backups-mail` | Бэкапы, почта, сертификаты |
| `fail2ban` | Блокировки и неудачные входы по SSH |

## Как изменить дашборд

1. Исправьте JSON в `dashboards`. Имя файла, `metadata.name` и `spec.uid` должны совпадать.
2. Запустите `python3 scripts/validate.py`.
3. Отправьте изменения в `main`.

## Что должно быть в Grafana

- Источники данных с UID `prometheus` и `lewo-loki`.
- Задания Prometheus `node_exporter`, `cadvisor`, `blackbox_http_2xx`, `lewo_*`, `mail_*`.
- Метрики `fail2ban_*`: их записывает роль `ssh_hardening` в `config-cherryserver`.
- Метки `probe="homepage"` и `probe="healthz"` у проб сайта.

Токены и адреса сайтов сюда не добавляйте.
