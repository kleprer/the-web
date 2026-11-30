# Архитектура сценария US-10 / CR-1

```mermaid
flowchart TD
    U["Журналист: /boards"] --> P["BoardSelection: список и действия"]
    P --> C["apiService: запросы"]
    C --> R["FastAPI: investigations"]
    R --> A["get_current_user: владелец"]
    R --> D["Session: запрос и commit"]
    D --> I["SQLite: Investigation.is_archived и board_data"]
```

| Компонент | Реальный код | Изменение по CR-1 |
|---|---|---|
| Страница | [BoardSelection.tsx](../frontend/src/pages/BoardSelection.tsx), changeArchiveState | Переключатель, кнопки, обновление списка, обработка ошибок; все записи вместо первых пяти |
| Клиент | [api.tsx](../frontend/src/services/api.tsx), getArchivedInvestigations, archiveInvestigation, restoreInvestigation | Новые методы; общий механизм Authorization прежний |
| HTTP | [investigation.py](../backend/app/api/investigation.py), list_investigations | Добавлен archived=false; фильтр владельца сохранён |
| Изменение состояния | Тот же файл, archive_investigation / restore_investigation | Используются существующие обработчики без изменения |
| Авторизация | [auth.py](../backend/app/dependencies/auth.py), get_current_user | Без изменения |
| Хранение | [models.py](../backend/app/models/models.py), Investigation; [database.py](../backend/app/database.py) | Без миграции; меняется только is_archived |

Связи с файлами, заметками и событиями сохраняются: запись не удаляется и её ID
не меняется. Двоичные файлы остаются в MinIO; архивирование его не вызывает.
[Обоснование выбора](02-validation.md).
