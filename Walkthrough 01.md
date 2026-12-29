# Walkthrough 01: Webhook оплаты (идея -> спека -> код -> аудит -> DEC)

Короткий сквозной пример работы 4 инженерных скиллов подряд.

## 0. Сырой запрос

> "Сделай приём вебхука оплаты, чтобы баланс пользователя пополнялся и не начислялся дважды при повторе запроса."

## 1. `spec-before-build`

- **Цель:** принять `POST`-вебхук оплаты с `event_id`, `user_id`, `amount_cents` и начислить баланс ровно один раз на `event_id`.
- **Не-цели:** UI, возвраты (refunds), мультивалютность, подписки.
- **Контракт:**
  - Вход: `{"event_id": str, "user_id": int, "amount_cents": int}` (целые копейки/центы, `> 0`).
  - Выход: `applied` (первый вызов) или `duplicate` (повторный `event_id`).
  - Состояние: таблица `processed_events(event_id PRIMARY KEY)` + `users(id, balance_cents)`.
- **Критерии приёмки:**
  - [ ] Повтор одного и того же `event_id` не меняет `balance_cents` и возвращает `duplicate`.
  - [ ] Отрицательный или нулевой `amount_cents` отклоняется с `ValueError`.
- **Статус:** `Ready for senior-operator`.

## 2. `senior-operator`

Минимальный срез на Python + `sqlite3` (без заглушек `TODO`/`pass`):

```python
import sqlite3


def apply_payment(conn: sqlite3.Connection, event_id: str, user_id: int, amount_cents: int) -> str:
    if not event_id or amount_cents <= 0:
        raise ValueError("event_id must be non-empty and amount_cents > 0")

    try:
        with conn:
            conn.execute("INSERT INTO processed_events (event_id) VALUES (?)", (event_id,))
            cur = conn.execute(
                "UPDATE users SET balance_cents = balance_cents + ? WHERE id = ?",
                (amount_cents, user_id),
            )
            if cur.rowcount != 1:
                raise LookupError(f"user {user_id} not found")
        return "applied"
    except sqlite3.IntegrityError:
        return "duplicate"
```

*Статус проверки: `Not verified at runtime` (код в этом примере приведён как статический срез).*

## 3. `adversarial-audit`

### Verdict: Conditional Pass

#### [High] Перехват `sqlite3.IntegrityError` скрывает чужие ошибки целостности
- **Место:** `except sqlite3.IntegrityError:`
- **Почему сломается:** если `IntegrityError` вылетит из-за другой колонки/ограничения (`NOT NULL`, `FOREIGN KEY`, `CHECK`), функция молча вернёт `"duplicate"` и потеряет платёж.
- **Минимальный фикс:** проверять вставку через `INSERT OR IGNORE INTO processed_events (event_id) VALUES (?)` и `if cur.rowcount == 0: return "duplicate"`, не ловя широкий `IntegrityError`.

#### [Medium] Неявный `user_id` тип / проверка подписи вебхука вне функции
- **Место:** сигнатура `apply_payment(...)`
- **Почему сломается:** функция не проверяет HMAC-подпись провайдера; при открытом HTTP-эндпоинте любой клиент сможет начислить баланс.
- **Минимальный фикс:** вынести верификацию подписи в обязательный middleware до вызова `apply_payment`.

### Не проверенные зоны (Blind Spots)
- Схема БД, индексы, уровень изоляции транзакций при высокой конкурентности SQLite (`database is locked`).
- `Not verified at runtime`.

### Итог
`Найдено: 0 Blocker / 1 High / 1 Medium`

## 4. `decision-log`

### DEC-20261229-01 | 2026-12-29 | Идемпотентность вебхуков через PK `processed_events` в SQLite
- **Статус:** `Active` | **Supersedes:** `-`
- **Решение:** использовать `INSERT OR IGNORE` в таблицу `processed_events(event_id PRIMARY KEY)` внутри одной транзакции с `UPDATE users`.
- **Контекст и отвергнутые альтернативы:**
  - *Контекст:* MVP с низкой нагрузкой, важно не допустить двойных начислений при ретраях.
  - *Отвергли:* внешний Redis для ключей идемпотентности (лишняя инфраструктура и риск рассинхрона с БД).
- **Ключевые допущения:** одиночный инстанс сервиса и низкая конкурентность записи.
- **Kill Criterion (триггер пересмотра):** ошибки `SQLITE_BUSY` > 0.1% или > 50 одновременных писателей -> переезд на PostgreSQL.

- **Decisions index:** `Active [DEC-20261229-01] | Revisit [-] | Last superseded: -`
- **Last locked/changed:** `DEC-20261229-01 [Active]: idempotency via processed_events PK in SQLite (revisit if: SQLITE_BUSY > 0.1% or >50 writers)`
