# ARCHITECTURE_SPEC_V3.md — архитектурное ТЗ кампании fork-аудита (32 сектора, 1–32 воркера)

Дата подготовки: 2027-01-01. Статус: документ Этапа B (проектирование), не применён.
Область: `/tmp/pq-full-audit/` (вне Git-репозитория `pqreadiness`).
Все ссылки на `campaign.py` и `SCHEMA.sql` даны относительно `/tmp/pq-full-audit/`.

Этот документ заменяет:
* предположение PLAN v2 о четырёх секторах (сам `PLAN.md` не изменяется);
* проект секторной архитектуры из `STAGE_A_READONLY_AUDIT_2027-01-01.md`, раздел 7
  (в части выбора сектора и модели БД).

Документ не является разрешением на изменение кода, схемы, живой БД, PID 2104,
работающей кампании, запуск воркеров или публикацию. Любая реализация, миграция БД и
пилот требуют отдельного разрешения оператора. Отдельный аудит W-1–W-4 не входит в
этот этап и здесь не рассматривается.

---

## 0. Границы и неизменяемые условия

1. Репозиторий `pqreadiness` не изменяется: ни файлов, ни тестов, ни документов, ни
   commit/push/PR/публикации.
2. Рабочее дерево репозитория (2 изменённых tracked-файла и untracked-артефакты) не
   читается как источник кампании и не является параметром запуска.
3. Живая БД `/tmp/pq-full-audit/registry.sqlite3`, PID 2104 и текущая кампания
   `CAMP-20270101T205810` в рамках Этапа B не изменяются, не останавливаются и не
   перезапускаются.
4. Все замеры и проверки Этапа B, требующие записи, выполняются только на копиях БД и
   копиях рабочего каталога (например, `/tmp/pq-full-audit/work-copy/`), созданных
   отдельно и с отдельным именем.
5. Никакая деструктивная операция (DROP, VACUUM в рабочую БД, удаление файлов
   `raw/`, пересоздание таблиц живой БД) не выполняется без отдельного разрешения и
   подтверждённой резервной копии.
6. Данные о состоянии на 2027-01-01 21:40:11Z (read-only, `PRAGMA query_only=ON`):
   `PRAGMA user_version` = 0, `journal_mode` = wal, SQLite 3.40.1, `repos` = 84 264
   (`seed` 69 550, `discovered_bfs` 14 602, `reference_only` 111,
   `discovered_dependency` 1), `batch_items` P1 done = 4 099, `raw_responses` = 8 168,
   `checkpoints` = 163, `fork_inventory` = 4 099, `upstream_pins` = 0, `pins` = 58.
   Эти числа — снимок для описания входного состояния и проверки миграции, а не
   параметры архитектуры.

---

## 1. Требования

### 1.1 Функциональные

* Полный охват реестра и BFS-frontier без потери работы при остановке/падении воркера.
* Фиксированные 32 сектора (`sector` 0..31), без перераспределения репозиториев между
  секторами.
* Эластичное число активных воркеров 1..32; не более одного активного воркера на
  сектор; включение воркеров постепенно.
* Единая картина прогресса и покрытия из одной БД (inventory-покрытие и
  source-review-покрытие раздельно, как в PLAN v2).
* Динамический расчёт требуемой скорости по живой БД.
* Измеряемая стоимость GitHub API по типам запросов и параметр `N_tok` (число токенов),
  а не зашитая константа.
* Корректная обработка Compare-эндпоинта (включая fallback при 404/422) и
  неизменяемая фиксация upstream pins и head SHA.
* Восстановление после падения воркера, освобождение просроченных lease, отсутствие
  дублей `(campaign_id, phase, item_key)`.

### 1.2 Нефункциональные

* Целевые 2 часа на весь оставшийся объём — это SLO, а не доказательство достижимости.
  Требуемая скорость считается формулой из раздела 7; фактическая пропускная способность
  ограничена GitHub API и подтверждается замером.
* Целостность: `PRAGMA integrity_check` = ok, `PRAGMA foreign_key_check` пуст после
  каждой миграции и в контрольных точках.
* Воспроизводимость: все параметры кампании (batch_size, sector_count, salt, N_tok,
  target_minutes) фиксируются в манифесте кампании и проверяются при старте воркера.
* Наблюдаемость: прогресс, lease, ошибки, расход квоты и скорость доступны SQL-запросами
  к той же БД без разбора логов.

---

## 2. Зафиксированные решения (приняты оператором)

| # | Решение | Значение |
|---|---|---|
| D1 | Число секторов | 32 фиксированных, `0..31`; не меняется в течение кампании |
| D2 | Формула сектора | `sector = int.from_bytes(sha256(b"sector-v1:" + lower(canonical_full_name).encode("utf-8")).digest(), "big") % 32`; `repo_key` для выбора сектора не используется |
| D3 | Момент вычисления сектора | при первичной постановке репозитория в очередь; значение сохраняется в БД и неизменяемо |
| D4 | Переименования и aliases | пишутся в `repo_names` / `repo_merges`; `sector` не пересчитывается и не меняется |
| D5 | Модель БД | одна общая WAL-БД `registry.sqlite3`, короткие транзакции, один логический писатель |
| D6 | Блокировки и восстановление | `busy_timeout`, `worker_leases`, heartbeat, возврат просроченных lease |
| D7 | Альтернатива «БД на сектор» | рассматривается в сравнении (раздел 4.2), не выбирается без сравнения |
| D8 | Число токенов | `N_tok` — параметр конфигурации; диапазон 8–16 — гипотеза, не установленная потребность |
| D9 | Учёт квоты | отдельно измеряется фактическое списание квоты каждым типом запроса |
| D10 | Скорость | только динамический расчёт `outstanding_unique_items / target_minutes` по живой БД; числа из снимков 21:19 и 21:25 не являются параметрами |
| D11 | Baseline и миграция | `.backup` или `VACUUM INTO`, затем `integrity_check`, `foreign_key_check`, SHA-256, `user_version`; миграция атомарная |
| D12 | Сравнение (Compare) | реальный кейс `HackTricks-wiki/hacktricks` → `steponeerror/hacktricks`, правильный формат URL и fallback при 404/422 |
| D13 | Проверки конкурентности | дубли `item_key`, гонки записи raw-файлов, восстановление lease, checkpoint после resume, одновременные воркеры, отказ одного воркера |
| D14 | Восемь блокеров | три исходных P0 (F-01, F-02, F-03) и пять обязательных блокеров многопроцессного запуска (F-06, F-07, F-09, F-11, F-12); многопроцессный запуск запрещён до закрытия всех восьми |

---

## 3. Модель данных

### 3.1 Уровень нормализации и стратегия идентификаторов (решение database engineer)

**Нормализация.** Операционное ядро — третья нормальная форма (3NF) с историческими
append-only таблицами:

* ссылочные сущности: `repos` (идентичность репозитория), `repo_names` (все имена,
  aliases, переименования), `repo_merges`, `repo_roles`, `repo_upstream`;
* факты наблюдений: `observations`, `repo_accessibility`, `pins`, `upstream_pins`,
  `raw_responses`, `fork_listing_entries`, `fork_inventory`;
* рабочие очереди: `queue_items` (единственный источник истины о том, что осталось
  сделать);
* исполнение: `runs`, `worker_leases`, `batch_items`, `checkpoints`, `sector_counters`;
* учёт внешнего ресурса: `api_budget`, `api_calls`;
* служебное: `campaigns` (с зафиксированными параметрами), `schema_migrations`.

Денормализация допускается только как измеряемое кэширование (например, счётчики
прогресса в представлениях), не как самостоятельный источник истины. JSON-поля
(`observations.value`, `raw_responses` body) — это сырые данные наблюдения, а не
замена нормализованным атрибутам.

**Стратегия идентификаторов.**

* `repos.repo_key`: `'gh:<github_id>'`, если числовой GitHub id известен; иначе
  `'name:<lower(canonical_full_name)>'` до обогащения. После появления `github_id`
  строка `gh:<id>` становится канонической; placeholder-строка связывается через
  `repo_merges`, а не переименовывается задним числом.
* `repo_names.name_key`: `lower(full_name)` — уникальный бизнес-ключ имени на момент
  наблюдения; одна строка на имя, `kind IN ('canonical','alias','rename','case_variant')`.
* Сектор: `repos.sector INTEGER NOT NULL CHECK (sector BETWEEN 0 AND 31)` — атрибут
  репозитория, вычисляемый один раз (D2, D3) и защищённый триггером от UPDATE.
* Очередь: композитный бизнес-ключ `PRIMARY KEY (campaign_id, phase, item_key)` —
  гарантия отсутствия дублей на уровне БД, а не в коде воркера.
* Сырые ответы: `raw_responses.raw_id` сохраняет legacy-формулу текущего кода
  `fetch_store` — `sha256("raw|" + endpoint + "|" + body_sha256)` (hex; разделитель —
  `|`, без NUL-байтов). Формула не меняется и не пересчитывается ни в v1, ни в v2 —
  иначе существующие строки перестанут совпадать с дедупликационным ключом. `run_id`
  отсутствует в идентификаторе и в пути файла; тело адресуется по содержимому.
* Наблюдения: `observation_id = sha256("obs", run_id, repo_key, kind, value)`.
* Успеваемость: `access_id` должен включать монотонный/уникальный компонент, а не
  только секунду `observed_utc`, потому что `UNIQUE (run_id, name_key, observed_utc)`
  при двух записях в одну секунду даёт конфликт; в v2 `access_id` включает
  `observed_utc` с микросекундами или счётчик попытки (F-13, вне восьми блокеров).
* Служебные id: `worker_id = '<run_id>:<sector>'` (стабилен на время жизни запуска
  воркера); `lease_epoch` — увеличивающийся номер захвата для fencing.
* `AUTOINCREMENT` используется только для технических журналов (`api_calls.call_id`,
  `checkpoints.checkpoint_seq`); по этим id никогда не сопоставляются сущности.

### 3.2 Сектор: вычисление, фиксация, неизменяемость

Формула (D2):

```python
def sector_for(full_name: str, n: int = 32) -> int:
    digest = hashlib.sha256(b"sector-v1:" + full_name.lower().encode("utf-8")).digest()
    return int.from_bytes(digest, "big") % n
```

Контрольные векторы (проверены 2027-01-01):

| full_name | sector (n=32) | sha256 hex (первые 16) |
|---|---|---|
| `HackTricks-wiki/hacktricks` | 23 | `a7e4c92d65a2ae2a` |
| `steponeerror/hacktricks` | 28 | `d472eb7a5532ca60` |
| `OpenHands/OpenHands` | 24 | `da13a2388b1e6619` |
| `owner/repo` | 14 | `baef602678728791` |

Балансировка на текущем реестре (read-only, 84 264 активных репозитория): минимум
2 558, максимум 2 796, среднее 2 633,25 на сектор. Формула даёт приемлемое
распределение; пересчёт при первичной постановке в очередь фиксируется в колонке.

Правила:

1. Сектор вычисляется в момент первичной постановки репозитория в очередь (первое
   появление в `queue_items` или в `repos` как discovered). Значение записывается в
   `repos.sector` и в `queue_items.sector` (обе колонки NOT NULL после backfill).
2. Триггер запрещает изменение:

```sql
CREATE TRIGGER repos_sector_immutable
BEFORE UPDATE OF sector ON repos
WHEN NEW.sector IS NOT OLD.sector
BEGIN
  SELECT RAISE(ABORT, 'repos.sector is immutable');
END;
```

3. Переименование репозитория (`full_name` изменился) или появление alias/прежнего
   имени обновляет только `repo_names` и `repos.canonical_full_name`, но не `sector`.
   Запрос выбора работ всегда фильтрует по сохранённой колонке, а не пересчитывает
   хэш от текущего имени.
4. Если имя освободилось и его занял другой GitHub-репозиторий (новый `github_id`),
   это новая строка `gh:<new_id>` со своим сектором, вычисленным при первичной
   постановке; старая строка сохраняет свой сектор. Это ограничивает последствия
   F-10, но сам механизм adoption/`repo_merges` в восемь блокеров не входит (см.
   раздел 14).
5. Для уже существующих строк миграция v2 вычисляет `sector` один раз от
   `lower(canonical_full_name)` на момент миграции и фиксирует его; после миграции
   пересчёт запрещён. Для новых discovered-форков сектор считается от `full_name`,
   пришедшего в листинге, и фиксируется при вставке.

### 3.3 Новые и изменяемые таблицы схемы v2 (проект, не применён)

Полные DDL-скетчи; точные имена колонок уточняются при реализации, но ограничения
обязательны.

```sql
-- Версия схемы
CREATE TABLE schema_migrations (
  version       INTEGER PRIMARY KEY,
  name          TEXT NOT NULL,
  checksum      TEXT NOT NULL CHECK (length(checksum) = 64),
  applied_utc   TEXT NOT NULL
);
-- PRAGMA user_version выставляется СРАЗУ ПОСЛЕ COMMIT миграции на том же
-- соединении (внутри явной транзакции он не участвует в rollback journal);
-- идемпотентность обеспечивает проверка schema_migrations перед применением.

-- Параметры кампании (неизменяемы после старта)
CREATE TABLE campaign_params (
  campaign_id     TEXT PRIMARY KEY REFERENCES campaigns(campaign_id),
  sector_count    INTEGER NOT NULL CHECK (sector_count = 32),
  sector_salt     TEXT NOT NULL CHECK (sector_salt = 'sector-v1:'),
  batch_size      INTEGER NOT NULL CHECK (batch_size > 0),
  n_tok           INTEGER NOT NULL CHECK (n_tok >= 1),
  target_minutes  INTEGER NOT NULL CHECK (target_minutes > 0),
  lease_ttl_seconds  INTEGER NOT NULL DEFAULT 180 CHECK (lease_ttl_seconds > 0),
  heartbeat_seconds  INTEGER NOT NULL DEFAULT 30 CHECK (heartbeat_seconds > 0),
  max_attempts       INTEGER NOT NULL DEFAULT 3 CHECK (max_attempts >= 1),
  reserve_floor      INTEGER NOT NULL DEFAULT 50 CHECK (reserve_floor >= 0),
  created_utc     TEXT NOT NULL
);

-- Очередь работ: единственный источник истины о фронтьере
CREATE TABLE queue_items (
  campaign_id       TEXT NOT NULL REFERENCES campaigns(campaign_id),
  phase             TEXT NOT NULL CHECK (phase IN ('P1','P1_bfs','P1_refresh','P2','P3','P5')),
  item_key          TEXT NOT NULL,
  repo_key          TEXT NOT NULL REFERENCES repos(repo_key),
  sector            INTEGER NOT NULL CHECK (sector BETWEEN 0 AND 31),
  sector_seq        INTEGER NOT NULL CHECK (sector_seq >= 0),
  batch_no          INTEGER NOT NULL CHECK (batch_no >= 0),  -- sector_seq / batch_size
  state             TEXT NOT NULL CHECK (state IN ('pending','leased','done','failed','parked')),
  attempts          INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  leased_by         TEXT REFERENCES worker_leases(worker_id),
  lease_epoch       INTEGER NOT NULL DEFAULT 0 CHECK (lease_epoch >= 0),
  lease_expires_utc TEXT,
  last_error        TEXT,
  created_utc       TEXT NOT NULL,
  updated_utc       TEXT NOT NULL,
  PRIMARY KEY (campaign_id, phase, item_key),
  UNIQUE (campaign_id, sector, phase, sector_seq),
  CHECK ((state = 'leased') = (leased_by IS NOT NULL AND lease_expires_utc IS NOT NULL))
);
-- FK leased_by → worker_leases(worker_id): worker_leases создаётся ДО queue_items
-- (SQLite не поддерживает отложенные ограничения DEFERRABLE — проверка FK strict
-- на конце транзакции); порядок вставки внутри транзакции: сначала строка
-- worker_leases, затем claim/fинализация с leased_by; NULL допустим во всех
-- состояниях вне 'leased' (см. CHECK выше).
-- Примечание: CHECK с подзапросом в SQLite запрещён, поэтому batch_no
-- вычисляется приложением в той же транзакции, что и enqueue (из campaign_params.
-- batch_size), а инвариант batch_no = sector_seq / batch_size проверяется тестом.
-- FK leased_by → worker_leases(worker_id): worker_leases создаётся ДО queue_items;
-- leased_by не-NULL только в состоянии 'leased' (см. CHECK выше) и вставляется
-- только в активную строку worker_leases (state='active', lease не истёк);
-- NULL допустим во всех состояниях вне 'leased'.

-- Владение воркерами (один активный воркер на сектор)
CREATE TABLE worker_leases (
  worker_id         TEXT PRIMARY KEY,                 -- '<run_id>:<sector>'
  sector            INTEGER NOT NULL CHECK (sector BETWEEN 0 AND 31),
  run_id            TEXT NOT NULL REFERENCES runs(run_id),
  pid               INTEGER NOT NULL CHECK (pid > 0),
  host              TEXT NOT NULL,
  state             TEXT NOT NULL CHECK (state IN ('active','draining','expired','stopped')),
  lease_epoch       INTEGER NOT NULL DEFAULT 0,
  started_utc       TEXT NOT NULL,
  heartbeat_utc     TEXT NOT NULL,
  lease_expires_utc TEXT NOT NULL,
  stopped_utc       TEXT
);
CREATE UNIQUE INDEX uq_worker_active_sector
  ON worker_leases(sector) WHERE state IN ('active','draining');

-- Общий бюджет GitHub API по токенам (token_id — имя переменной Vault, не значение)
CREATE TABLE api_budget (
  token_id           TEXT PRIMARY KEY,
  limit_per_hour     INTEGER NOT NULL DEFAULT 5000 CHECK (limit_per_hour > 0),
  remaining          INTEGER NOT NULL CHECK (remaining >= 0),
  reset_epoch        INTEGER NOT NULL,
  pause_until_epoch  INTEGER NOT NULL DEFAULT 0,
  updated_utc        TEXT NOT NULL
);

-- Журнал вызовов для измерения стоимости квоты по типам запросов
CREATE TABLE api_calls (
  call_id        INTEGER PRIMARY KEY AUTOINCREMENT,
  token_id       TEXT NOT NULL,
  worker_id      TEXT NOT NULL,
  endpoint_class TEXT NOT NULL,   -- repo|forks|compare|commits|readme|rate_limit|other
  method         TEXT NOT NULL DEFAULT 'GET',
  conditional    INTEGER NOT NULL DEFAULT 0 CHECK (conditional IN (0,1)),
  http_status    INTEGER,
  charged        INTEGER,         -- фактическое списание, вычисленное по заголовкам
  remaining_after INTEGER,
  reset_after    INTEGER,
  called_utc     TEXT NOT NULL
);

-- Счётчик сектора: sector_seq и batch_no назначаются при enqueue
CREATE TABLE sector_counters (
  campaign_id  TEXT NOT NULL REFERENCES campaigns(campaign_id),
  sector       INTEGER NOT NULL CHECK (sector BETWEEN 0 AND 31),
  next_seq     INTEGER NOT NULL CHECK (next_seq >= 0),
  updated_utc  TEXT NOT NULL,
  PRIMARY KEY (campaign_id, sector)
);

-- Водяной знак backfill (пачки без долгого write-lock)
CREATE TABLE backfill_state (
  table_name     TEXT NOT NULL,
  watermark_key  TEXT NOT NULL,
  processed_rows INTEGER NOT NULL CHECK (processed_rows >= 0),
  updated_utc    TEXT NOT NULL,
  PRIMARY KEY (table_name, watermark_key)
);

-- Последний checkpoint по (campaign_id, phase, sector, batch_no)
CREATE VIEW v_checkpoint_latest AS
SELECT c.*
FROM checkpoints c
JOIN (
  SELECT campaign_id, phase, sector, batch_no, MAX(checkpoint_seq) AS checkpoint_seq
  FROM checkpoints
  GROUP BY campaign_id, phase, sector, batch_no
) last
  ON  last.campaign_id   = c.campaign_id
  AND last.phase         = c.phase
  AND last.sector        = c.sector
  AND last.batch_no      = c.batch_no
  AND last.checkpoint_seq = c.checkpoint_seq;
```

Изменяемые таблицы:

* `repos`: добавить `sector INTEGER NOT NULL CHECK (sector BETWEEN 0 AND 31)` и
  триггер неизменяемости (в SQLite добавление NOT NULL-колонки к непустой таблице
  требует rebuild таблицы в одной транзакции; либо `ADD COLUMN` с NULL, backfill
  пачками и rebuild/триггер — выбрать rebuild при первом применении, так как 84 тыс.
  строк мало́).
* `runs`: убрать жёсткие CHECK `worktree_status_entries = 31` и
  `worktree_diff_files = 2` (`SCHEMA.sql:33-34`), заменить на `>= 0`; добавить
  `worker_id`, `sector` (nullable для старых строк), `ended_utc` заполнять при
  остановке; исправить запись `manifest_sha256` (сейчас в `campaign.py:1020-1028`
  в эту колонку передаётся `st_sha` — хэш вывода `git status`, а не манифеста).
* `checkpoints`: перейти на append-only журнал: `checkpoint_seq INTEGER PRIMARY KEY
  AUTOINCREMENT`, `campaign_id`, `phase`, `sector`, `batch_no`, `run_id`, `worker_id`,
  `last_item_key`, `items_done`, `reason CHECK IN ('batch_end','drain',
  'lease_recovery','phase_end')`, `committed_utc`; убрать
  `UNIQUE (campaign_id, phase, batch_no)` (заменяет представление последнего
  checkpoint по `(campaign_id, phase, sector, batch_no)`).
* `batch_items`: добавить `sector`, `batch_no`, `attempt` (или ссылку на `queue_items`);
  PK `(campaign_id, phase, item_key)` сохраняется.
* Счётчики: `sector_counters` (выдаёт `sector_seq`, `batch_no` и `checkpoint_seq`
  на сектор) — уникальность с учётом сектора; таблицы `table_counters` в v2 нет.
  и запуска.
* `raw_responses`: путь хранения без `run_id`
  (`raw/<body_sha256[:2]>/<raw_id>.json.gz`); `run_id` остаётся атрибутом первой
  записи. Дедупликация — по естественному ключу
  `(campaign_id, endpoint, request_key, body_sha256)`: до вставки выполняется
  `SELECT` существующей строки, при конфликте UNIQUE — повторный `SELECT` по
  естественному ключу; `raw_id` вычисляется только по legacy-формуле из раздела 3.1
  и не пересчитывается (см. F-09).

---

## 4. Архитектура SQLite

### 4.1 Выбранная модель (D5, D6)

Одна общая БД `/tmp/pq-full-audit/registry.sqlite3`:

* `PRAGMA journal_mode=WAL` — читатели не блокируют писателя, писатель один в момент
  времени (на уровне SQLite).
* `PRAGMA synchronous=FULL` (как сейчас) — компромисс в пользу долговечности; при
  необходимости ускорения снижение до `NORMAL` рассматривается только как отдельное
  решение с замером и оценкой риска потери последних коммитов после сбоя питания.
* `PRAGMA foreign_keys=ON`.
* `PRAGMA busy_timeout=5000` (5 с) — ожидание блокировки в SQLite вместо мгновенного
  `database is locked`; поверх него — обработка `SQLITE_BUSY` с экспоненциальной
  задержкой и джиттером в коде воркера (не дольше нескольких секунд, без sleep внутри
  транзакции).
* `PRAGMA wal_autocheckpoint=1000` (страницы, ~4 МиБ при page_size 4096) и
  периодический `PRAGMA wal_checkpoint(TRUNCATE)` в простое; рост `-wal` — метрика
  здоровья (признак долгих транзакций).
* «Один логический писатель» = все изменения проходят через короткие транзакции
  `BEGIN IMMEDIATE`, сериализуемые блокировкой записи SQLite. Это не один процесс:
  воркеры выполняют сеть и git вне транзакций, а запись делают пакетами по одному
  элементу/пачке результатов. Долгие транзакции запрещены (см. F-06).
* Все транзакции записи начинаются с `BEGIN IMMEDIATE` (сразу берут write-lock, без
  апгрейда из read-транзакции, который даёт `SQLITE_BUSY_SNAPSHOT`).
* Сеть, git, файловые операции и `time.sleep` — строго вне транзакций.
* Один предмет работы = один захват lease короткой транзакцией; результат — одна или
  несколько коротких транзакций; финализация элемента и запись checkpoint — атомарно
  в одной транзакции.

### 4.2 Альтернатива: отдельная БД на сектор (D7) — сравнение

| Критерий | Одна общая WAL-БД (выбрано) | 32 отдельные БД (по сектору) |
|---|---|---|
| Конкуренция записи | Один write-lock SQLite; короткие транзакции; целевые ~11 элементов/с → ~20–40 коммитов/с; проверяется замером на копии | 32 независимых write-lock; выше потолок записи, но появляется межсекторная координация |
| BFS-frontier и дедупликация | Единый `queue_items` с PK `(campaign_id, phase, item_key)`; дубль невозможен | Нужна глобальная координация при обнаружении одного репозитория из двух секторов (иначе дубли и двойной расход квоты) |
| Общий rate limiter | Одна таблица `api_budget`, атомарный резерв | Нужна отдельная общая БД/сервис для бюджета токенов, т.е. всё равно общая БД |
| Прогресс и покрытие | Один SQL-запрос, единые представления | 32 БД + ATTACH/агрегация; риск расхождения версий схемы |
| Миграции | Одна атомарная миграция | 32 миграции; частичное применение и рассинхрон схемы |
| Резервное копирование | Один `.backup`/`VACUUM INTO` + SHA-256 | 32 согласованных снимка; согласованность между секторами не гарантируется одной транзакцией |
| Изоляция отказа | Падение воркера не ломает БД; lease истекает и работа возвращается | Падение не затрагивает чужие файлы, но повреждение одной БД теряет сектор |
| Сложность кода и эксплуатации | Ниже: один пул соединений, один монитор | Выше: маршрутизация, ATTACH, отдельные бэкапы, отдельные миграции |
| Потолок записи | Ограничен fsync и сериализацией; при 32 воркерах и 650 элементах/мин нужно доказать замером | Потенциально выше, но узкое место — всё равно GitHub API (см. раздел 6) |

**Решение:** выбрать одну общую WAL-БД. Переход к БД на сектор рассматривать только при
измеримом доказательстве, что write-path общей БД не держит требуемую скорость
(например, p99 длительности транзакции фиксации и доля `SQLITE_BUSY` превышают порог
на копии при 32 воркерах), и только после отдельного сравнения с прототипом. До такого
замера альтернатива не выбирается.

---

## 5. Очередь, lease, heartbeat и восстановление

### 5.1 Состояния элемента очереди

`pending → leased → done`
`leased → pending` (истёк lease, либо неустранимая на этом запуске ошибка
обработки, например сетевой сбой; `attempts += 1`)
`leased → pending` (secondary 403/429 или пауза лимитера; БЕЗ изменения
`attempts` — пауза по квоте попыткой не считается)
`leased → failed` (неустранимая ошибка; после очередного увеличения `attempts`,
если `attempts >= max_attempts`, например 3, элемент переводится в `failed`;
элемент остаётся видимым, покрытие не считается 100%, пока не разобран)
`pending/leased → parked` (намеренно отложен, например отсутствующий upstream pin;
виден в отчёте).

Семантика `attempts` (единая для обоих документов):

* `attempts` — число завершённых неуспешных попыток обработки элемента.
* Claim `attempts` не увеличивает; успешная обработка не увеличивает; возврат по
  secondary 403/429 или по паузе лимитера не увеличивает.
* Retryable-ошибка обработки увеличивает `attempts` ровно один раз; истечение
  lease увеличивает `attempts` ровно один раз (в reaper, защищено проверкой
  состояния и epoch — повторный проход reaper по тому же событию не увеличивает).
* После увеличения, если `attempts >= max_attempts`, состояние становится `failed`.
  При `max_attempts = 3` допускаются до трёх неуспешных попыток; на границе
  `attempts = max_attempts - 1` элемент ещё обрабатывается, `attempts =
  max_attempts` — `failed`. Отдельного счётчика `rate_retries` нет: пауза по
  квоте попытки не расходует.

### 5.2 Захват элемента (claim)

Захват выполняется одной короткой транзакцией `BEGIN IMMEDIATE`; пример для одного
элемента (для пачки — `LIMIT :n` в подзапросе и проверка числа строк):

```sql
BEGIN IMMEDIATE;
UPDATE queue_items
SET state = 'leased',
    leased_by = :worker_id,
    lease_epoch = lease_epoch + 1,
    lease_expires_utc = :now_plus_ttl,
    updated_utc = :now
WHERE campaign_id = :campaign_id
  AND sector = :sector
  AND phase = :phase
  AND rowid = (
    SELECT rowid FROM queue_items
    WHERE campaign_id = :campaign_id
      AND sector = :sector
      AND phase = :phase
      AND state = 'pending'
    ORDER BY sector_seq
    LIMIT 1
  )
RETURNING item_key, repo_key, lease_epoch, batch_no;
COMMIT;
```

* Claim выбирает **исключительно** `state='pending'`. Просроченные `leased`
  элементы захватом напрямую не берутся: их возвращает в `pending` (или `failed`)
  только reaper (5.4) — сначала reaper, потом claim; в claim SQL нет условия
  `OR (state='leased' AND lease_expires_utc < :now)`.
* Перед `UPDATE` (в той же транзакции) claim проверяет актуальность worker lease
  воркера: `SELECT ... FROM worker_leases WHERE worker_id=:worker_id AND
  state='active' AND lease_expires_utc >= :now` — 0 строк = claim отклонён
  (воркер сначала продлевает собственный lease).
* Индекс под claim — намеренный частичный
  `idx_queue_claim_pending (campaign_id, sector, phase, sector_seq)
  WHERE state='pending'`; он согласован с фильтрацией по `campaign_id`, `sector`,
  `phase` и порядком `sector_seq`. Обязательна приёмка `EXPLAIN QUERY PLAN`:
  используется `idx_queue_claim_pending`, сканирования завершённых (`done`)
  элементов нет.
* Семантика ключей: `queue_items` имеет **PK** `(campaign_id, phase, item_key)`
  (бизнес-ключ, защита от дублей постановки) и **отдельный** `UNIQUE`
  `(campaign_id, sector, phase, sector_seq)` (детерминированная нумерация в
  секторе). PK не является отдельным UNIQUE-индексом — это табличное ограничение;
  не называть PK «UNIQUE-индексом».
* `PK (campaign_id, phase, item_key)` + `WHERE rowid = (SELECT ... LIMIT 1)` под
  `BEGIN IMMEDIATE` гарантирует, что два воркера не получат один элемент.
* Если `RETURNING` вернул 0 строк — очередь сектора пуста или все элементы заняты;
  воркер ждёт (poll с интервалом 1–2 с и джиттером, без удержания транзакции).
* Порядок `ORDER BY sector_seq` детерминирован; `sector_seq` назначается при enqueue
  из счётчика сектора.
* Для `P1_bfs` и `P1_refresh` используются отдельные строки `phase`, чтобы не
  смешивать очереди и корректно считать прогресс.

### 5.3 Lease, heartbeat, fencing

* `lease_ttl_seconds`, `heartbeat_seconds`, `max_attempts`, `reserve_floor` —
  параметры кампании, фиксированные в `campaign_params` на весь срок кампании
  (изменяются только отдельным решением с новой кампанией).
* `lease_ttl_seconds` выбирается больше максимального времени одного сетевого/git-вызова
  с запасом; при `git clone` с таймаутом 900 с нужно либо увеличить TTL, либо продлевать
  lease во время долгой операции — предпочтительно разбить долгие операции на шаги с
  продлением.
* Воркер каждые `heartbeat_seconds` (TTL/3, например 15–20 с) в отдельной короткой
  транзакции обновляет `worker_leases.heartbeat_utc` и `lease_expires_utc`
  (`WHERE worker_id=? AND lease_epoch=?`); если обновлено 0 строк — lease потерян,
  воркер переходит в `draining`, прекращает брать новые элементы и не финализирует
  текущие.
* Продление lease элемента: `UPDATE queue_items SET lease_expires_utc=?
  WHERE campaign_id=? AND phase=? AND item_key=? AND leased_by=? AND lease_epoch=?`;
  0 строк = fencing-конфликт.
* Финализация элемента в одной транзакции с результатами:

```sql
BEGIN IMMEDIATE;
-- 1) fencing-проверка владения lease
SELECT lease_epoch FROM queue_items
 WHERE campaign_id=? AND phase=? AND item_key=? AND leased_by=? AND state='leased'
   AND lease_epoch=:claim_epoch;
-- если 0 строк → ROLLBACK и выход: lease потерян или удерживается другим воркером
-- 2) вставить результаты (INSERT OR IGNORE / UPSERT по PK)
-- 3) закрыть элемент и batch_item
UPDATE queue_items SET state='done', leased_by=NULL, lease_expires_utc=NULL,
       updated_utc=? WHERE ... AND lease_epoch=:claim_epoch;
INSERT OR IGNORE INTO batch_items(...) VALUES(...);
-- 4) при закрытии батча — checkpoint с items_done = COUNT(*) batch_items
COMMIT;
```

* Fencing-проверка (шаг 1) и соответствующие записи (шаги 2–4) выполняются
  атомарно в одной транзакции `BEGIN IMMEDIATE` — между проверкой и записью не
  может вклиниться другой воркер: write-lock удерживается до `COMMIT`. Обратный
  порядок (сначала запись, потом проверка) запрещён.
* Все result writes (`observations`, `repo_accessibility`, `batch_items`),
  обновления очереди, checkpoints и финализация проходят через эту fencing-проверку
  по `(leased_by, lease_epoch)`; продление lease (heartbeat) проверяет те же
  колонки.

Если lease потерян до финализации, транзакция откатывается; уже записанные
идемпотентные результаты (raw-файлы, observations) безопасны и будут переиспользованы
новым владельцем. Старый воркер не может перевести элемент в `done` (fencing по
`lease_epoch`).

### 5.4 Восстановление просроченных lease

* Любой воркер (или отдельный reaper в том же процессе, раз в `heartbeat_seconds`)
  в короткой транзакции:
  1. находит `queue_items.state='leased' AND lease_expires_utc < now` и
     `queue_items.leased_by = worker_leases.worker_id AND worker_leases.lease_expires_utc < now`
     (обе стороны — элемент и владеющий воркер — должны быть просрочены);
  2. атомарно возвращает соответствующие элементы в `pending`, либо сразу в
     `failed`, если очередной неудачей порог уже достигнут; увеличение `attempts`
     — по семантике из 5.1 (ровно один раз на событие, защита проверкой
     `lease_epoch`);
  3. переводит истёкшие `worker_leases` в `expired`, освобождая уникальный слот
     сектора.
* Если `attempts >= max_attempts` (например, 3), элемент переводится в `failed`,
  чтобы «отравленный» элемент не крутился бесконечно; такие элементы попадают в
  отчёт. До порога — обычный перевод в `pending` с одним увеличением `attempts`
  (см. 5.1).
* Новый воркер того же сектора при старте делает ту же процедуру и только потом
  вставляет свою строку `worker_leases` (уникальный частичный индекс не даст двум
  активным воркерам работать в одном секторе).
* Несколько воркеров в разных секторах могут восстанавливать lease независимо;
  конфликтов нет, так как условие `lease_expires_utc < now` и проверка epoch.

---

## 6. GitHub API: общий rate limiter, токены и измерение квоты

### 6.1 Общий межпроцессный лимитер

* Состояние по каждому токену — строка `api_budget(token_id, limit_per_hour,
  remaining, reset_epoch, pause_until_epoch, updated_utc)`. `token_id` — имя
  переменной Vault (например, `GITHUB_TOKEN_2`), само значение токена никогда не
  пишется в БД, логи или документы.
* До запроса воркер в короткой транзакции резервирует единицу:
  * резерв только при `remaining > reserve_floor`; при `remaining <= reserve_floor`
    (например, 50) — ждать до `max(pause_until_epoch, reset_epoch)`;
  * ожидание (sleep) выполняется **вне транзакции** — транзакция откатывается,
    воркер спит, затем повторяет попытку; удерживать write-lock на время сна
    запрещено;
  * иначе `UPDATE api_budget SET remaining = remaining - 1, updated_utc = ? WHERE
    token_id = ? AND remaining > reserve_floor`; 0 строк = повторить выбор.
* При достижении `reset_epoch` окно пополняется до подтверждённого сервером
  `limit_per_hour` (первая же операция после reset сверяется с `GET /rate_limit`
  или заголовками ответа; локальный счётчик — только оценка, не истина).
* После ответа воркер обновляет строку по авторитетным серверным заголовкам:
  `remaining = X-RateLimit-Remaining`, `reset_epoch = X-RateLimit-Reset`. Устаревший
  локальный резерв не перезаписывает более новое серверное значение: `UPDATE ...
  WHERE token_id = ? AND updated_utc <= :observed_utc` (compare-and-set по времени
  наблюдения); при конфликте берётся серверное значение. При `X-RateLimit-
  Remaining: 0` — `pause_until_epoch = reset + 5`; пишется строка в `api_calls`
  (класс эндпоинта, статус, условный ли запрос, заголовки, вычисленное списание).
* Лимитер различает первичный и вторичный лимит (см. ниже), учитывает и
  `Retry-After`, и `reset_epoch`; ожидание — до `max(pause_until_epoch, reset_epoch)`.
* Первичное исчерпание (`403/429` с `X-RateLimit-Remaining: 0`) — ожидание до reset
  вне транзакции, элемент возвращается в `pending` и не теряется.
* Вторичный лимит (`403/429` с `Retry-After` или сообщением про secondary rate
  limit/abuse) — записывается `pause_until_epoch = now + max(Retry-After, 60) +
  random(0..30)`; элемент возвращается в `pending`, `attempts` НЕ увеличивается
  (отдельного счётчика `rate_retries` нет), процесс НЕ падает. Это исправляет
  текущее поведение `probe_handler` (`campaign.py:454-461`), которое превращает
  такой 403 в `RuntimeError("transient 403")` и завершает run. Требование
  формулируется для всех воркеров: завершение run по secondary 403/429 запрещено;
  элемент после паузы подхватывает тот же или другой воркер.
* Выбор токена: среди настроенных токенов с `now >= pause_until_epoch` и
  `now >= reset_epoch | remaining максимален` (при равных — round-robin); один токен
  = один аккаунт, никакого шаринга между аккаунтами.
* `git ls-remote` и локальные git-операции не расходуют REST-квоту и выполняются без
  резервирования REST-единицы (но с общим ограничением параллелизма на хост).
* Условные запросы `If-None-Match` (304) и GraphQL с points — допустимые способы
  снижения расхода; целесообразность подтверждается замером (раздел 6.2), а не
  принимается на веру.
* Запрещены: несколько личных аккаунтов ради обхода лимита; обход через relay/прокси.

### 6.2 `N_tok` и измерение фактического списания (D8, D9)

* `N_tok` — параметр `campaign_params.n_tok` и CLI/конфига; старт воркера проверяет,
  что в Vault доступно не меньше `N_tok` токенов с разными именами; при нехватке —
  явная ошибка запуска (не тихий переход на один токен и не угадывание).
* Текущий инвентарь Vault: `$GITHUB_TOKEN_2` задан; `$GITHUB_TOKEN` не задан. При
  `N_tok > 1` нужно добавить остальные токены в Vault (каждый — отдельный аккаунт или
  GitHub App installation token; один аккаунт — один токен).
* Диапазон 8–16 — **гипотеза**, а не установленная потребность. Он не закладывается в
  архитектуру как факт и не используется в расчётах без замера.
* Методика измерения (отдельный шаг плана, на тестовом/рабочем токене, read-only
  запросы, учёт каждого вызова):
  1. Для каждого класса запроса (`GET /repos/{o}/{r}`, `GET /repos/{o}/{r}/forks?
     per_page=100&page=1`, `GET /repos/{o}/{r}/compare/...`, `GET /repos/{o}/{r}/
     commits/{sha}` или listing, `GET /repos/{o}/{r}/readme`, `GET /rate_limit`,
     условный запрос с `If-None-Match` → 304, запрос с 404, `git ls-remote`)
     выполнить N≥3 последовательных вызова и сравнить `X-RateLimit-Used` до/после
     каждого (или `remaining`), а также `X-RateLimit-Resource`. Записать в `api_calls`
     фактическое `charged`.
  2. Посчитать стоимость одного элемента P1 = фактическая сумма по реально
     выполняемым запросам с учётом оптимизации `forks_count == 0` (не запрашивать
     `/forks` для репозиториев без форков), пагинации и retry.
  3. Для каждого этапа (P1/BFS-листинг, P2, P3, P5) получить измеренный расход на
     элемент. `N_tok` вычисляется как `ceil(peak_requests_per_hour / 5000)` с запасом
     на ретраи/пагинацию; значение пересматривается после пилота.
  4. В отчёте фиксировать: число токенов, измеренное списание по классам, фактический
     расход на элемент, запас. Нельзя писать «требуется 14–16 токенов», пока это не
     следует из замера.

---

## 7. Динамический расчёт скорости и прогноза (D10)

Никакие числа из снимков 21:19/21:25 (`67 073`, `78 101`, `559`, `651`) не являются
параметрами. Определения:

```sql
-- Уникальные незавершённые элементы; уникальность обеспечена PK queue_items
CREATE VIEW v_outstanding_items AS
SELECT campaign_id,
       phase,
       COUNT(*) AS outstanding
FROM queue_items
WHERE state IN ('pending','leased','failed')
GROUP BY campaign_id, phase;

CREATE VIEW v_outstanding_total AS
SELECT campaign_id, SUM(outstanding) AS outstanding_unique_items
FROM v_outstanding_items
GROUP BY campaign_id;
```

Формулы (выполняются запросом к живой БД в момент отчёта):

* `required_rate_per_min = outstanding_unique_items / target_minutes`.
  `target_minutes` — параметр оператора (например, 120; хранится в
  `campaign_params`/передаётся в отчёте, не хардкодится в коде).
* `actual_rate_per_min = done_in_window / window_minutes`, где `done_in_window` =
  число `queue_items`, перешедших в `done` за последние `window_minutes` (по
  `batch_items.processed_utc` или `queue_items.updated_utc`), по всем секторам или по
  выбранному этапу.
* `projected_minutes = outstanding_unique_items / actual_rate_per_min` (если
  `actual_rate_per_min > 0`, иначе NULL).
* `workers_needed_at_measured_rate = ceil(required_rate_per_min /
  measured_rate_per_worker)` — оценка после пилота; не заменяет измерение.

Представления и запросы должны использовать индексы из раздела 10; проверка планов —
через `EXPLAIN QUERY PLAN` на копии БД.

---

## 8. Compare и фиксация SHA

### 8.1 Compare URL

Основной запрос для fork-репозитория (fork сети upstream):

```
GET /repos/{up_owner}/{up_repo}/compare/{up_default}...{fork_head_spec}
```

* `up_default` берётся из `observations.kind='fork_meta'` корня сети
  (`default_branch`), а не из захардкоженного `'main'`;
* `fork_default_branch` берётся из `fork_meta` самого форка (например, `master`);
* `fork_head_spec` — допустимый формат head-части GitHub Compare:
  * для форка с тем же именем репозитория: `{fork_owner}:{fork_default_branch}`;
  * для репозитория с другим именем (общий случай, не только форки):
    `{fork_owner}:{fork_repo}:{fork_default_branch}` — форма `owner/repo` в head
    НЕ поддерживается GitHub Compare и даёт 404/422;
  * реальный кейс приёмки: `HackTricks-wiki/hacktricks` (default `master`) →
    `steponeerror/hacktricks` — имена репозиториев совпадают, поэтому рабочая
    форма — `owner:branch`:
    `GET /repos/HackTricks-wiki/hacktricks/compare/master...steponeerror:master` → 200
    (наблюдение 2027-01-01: `ahead_by` 1, `behind_by` 5832, `total_commits` 1);
    форма `owner/repo` (`...master...steponeerror/hacktricks`) даёт 404, а
    `owner:repo:branch` нужен только когда имя форка отличается от upstream;
  * текущая ошибка `campaign.py:718-724`:
    `f"/repos/{parent}/compare/{up_default or 'main'}...{name}"`, где `name` —
    `owner/repo`, что даёт 404 — исправляется в F-02;
* refs кодируются как сегменты пути (owner/repo — percent-encoding, двоеточие —
  разделитель, ветка с `/` — с корректным кодированием; проверить тестом на ветке с
  `/`).

### 8.2 Fallback при 404/422

1. При 404/422 сначала проверить формат head-части (раздел 8.1): если использовалась
   форма `{owner}:{branch}`, повторить с `{owner}:{repo}:{branch}`; затем проверить,
   что upstream pin известен (раздел 8.3); если нет — получить pin (см. F-03) и
   повторить сравнение от SHA:
   `GET /repos/{up_owner}/{up_repo}/compare/{up_sha}...{fork_head_spec}`.
2. Если и это 404/422 (например, нет общего предка, ветка переименована/удалена):
   * получить head форка (`git ls-remote` или `GET /repos/{fork_owner}/{fork_repo}/
     commits/{fork_default_branch}?per_page=100`);
   * выполнить локальный bare-clone/fetch обеих сторон и посчитать
     `git merge-base`, `git rev-list --left-right --count` (или `git log`), не
     выдавая отсутствие результата за «0 уникальных коммитов»;
   * записать `observations` с kind `fork_meta` (CHECK на `observations.kind`
     расширять не требуется) и JSON-ключом `compare_fallback` со полями
     `{method, http_status, reason, ahead_by, behind_by, captured_utc}`.
3. Если ни один способ не дал результата — элемент получает `failed`/`parked` с
   причиной; покрытие не объявляется 100%, пока элемент не разобран.
4. Ответ 422 не должен приводить к падению воркера; 5xx — retry с backoff.

### 8.3 Upstream pins и head SHA

* `upstream_pins` (`SCHEMA.sql:149-155`) заполняется один раз на корень сети:
  `sha` 40 hex, `captured_utc`, `source` (`ls-remote`/`api`), `locator` (ветка/URL).
  Вставка только `INSERT ... ON CONFLICT(repo_key) DO NOTHING`; существующий pin
  никогда не перезаписывается.
* `pins` для head форков: `sha` + `role` + `source` + `locator`, уникальность уже
  есть (`SCHEMA.sql:157-164`).
* Head SHA получаются через `git ls-remote --refs <url> refs/heads/<branch>`
  (квота REST не тратится) либо `GET /repos/{o}/{r}/commits/{branch}` (1 запрос) с
  записью `observations` kind `upstream_head`/`fork_head` и значением
  `{branch, sha}`.
* При `P1_refresh` сравнение наблюдаемого upstream head с замороженным pin пишется в
  append-only журнал `pin_reuse_log.jsonl` (вне БД или в отдельной таблице), pin не
  меняется. Current наблюдение по `probe_handler` (`campaign.py:420-470`) и
  `p2_handler` (`campaign.py:488-517`) не пишет `upstream_pins` и ищет несуществующие
  поля `default_branch_head_sha`/`head_sha` — это исправляется в F-03.

---

## 9. Baseline, миграции, порядок и простой (решение database engineer)

### 9.1 Baseline (WAL-safe)

Перед любой миграцией (в будущем, по отдельному разрешению):

```bash
# 1. Снимок (читать можно при работающем писателе; .backup использует online backup API)
sqlite3 /tmp/pq-full-audit/registry.sqlite3 \
  ".backup '/tmp/pq-full-audit/backups/registry_baseline_2027-01-01T2140Z.sqlite3'"
# или:
sqlite3 /tmp/pq-full-audit/registry.sqlite3 \
  "VACUUM INTO '/tmp/pq-full-audit/backups/registry_baseline_2027-01-01T2140Z.sqlite3';"

# 2. Проверки снимка (не живой БД)
sqlite3 backups/registry_baseline_2027-01-01T2140Z.sqlite3 "PRAGMA integrity_check;"
sqlite3 backups/registry_baseline_2027-01-01T2140Z.sqlite3 "PRAGMA foreign_key_check;"
sha256sum backups/registry_baseline_2027-01-01T2140Z.sqlite3
sqlite3 backups/registry_baseline_2027-01-01T2140Z.sqlite3 "PRAGMA user_version;"
```

* Условия приёмки снимка: `integrity_check` = `ok` (полная проверка, не `quick_check`),
  `foreign_key_check` пуст, SHA-256 зафиксирован в отчёте, `user_version` записан
  (сейчас 0; после миграции — новая версия, например 3).
* Для финальной миграции живой БД: писатели останавливаются/дожидаются дренажа,
  выполняется `PRAGMA wal_checkpoint(TRUNCATE)`, только затем свежий `.backup`/
  `VACUUM INTO` и миграция; иначе снимок может не совпасть с моментом применения.
* Старые `storage_path` в `raw_responses` не переписываются; новые записи используют
  канонический путь без `run_id`.

### 9.2 Миграция

* Каждая миграция — отдельный обратимый SQL-файл (up/down) с номером версии и
  SHA-256; применяется одной транзакцией: `BEGIN IMMEDIATE; ... DDL/DML ...;
  INSERT INTO schema_migrations(...); COMMIT;` и затем (после COMMIT)
  `PRAGMA user_version = <N>;`.
* SQLite DDL транзакционен; НО `PRAGMA user_version` в SQLite является no-op
  внутри явной транзакции и не участвует в rollback journal для изменений внутри
  неё — поэтому он выполняется сразу после COMMIT; при сбое между COMMIT и
  `PRAGMA user_version` миграция повторяется идемпотентно (проверка
  `schema_migrations` перед применением). `PRAGMA foreign_keys` вообще не
  изменяется внутри транзакции (см. ниже).
* `PRAGMA foreign_keys=OFF` перед rebuild-миграциями выполняется на выделенном
  соединении ДО `BEGIN` — внутри активной транзакции это заявление не отключает
  FK enforcement. Порядок: новое соединение → `PRAGMA foreign_keys=OFF;` →
  `BEGIN IMMEDIATE;` → rebuild (создать новую таблицу, скопировать
  `INSERT INTO ... SELECT`, дропнуть старую, переименовать) → `COMMIT;` →
  `PRAGMA foreign_keys=ON;` → `PRAGMA foreign_key_check;` на этом же соединении.
* После COMMIT: `PRAGMA integrity_check`, `PRAGMA foreign_key_check` (на
  соединении с `foreign_keys=ON`), проверка `user_version`, повторный SHA-256
  снимка до/после (для отчёта).
* Обратимость: down-миграция возвращает схему v1, проверяется на свежей копии
  baseline; после появления новых данных между up и down откат выполняется
  восстановлением baseline-снимка, а не down-скриптом (это фиксируется в инструкции).
* Точный down-порядок для каждого изменённого объекта (применяется в обратном
  порядке относительно up):
  1. Отключить приём новых задач; дождаться дренажа/остановки воркеров.
  2. Новое соединение → `PRAGMA foreign_keys=OFF;` → `BEGIN IMMEDIATE;`.
  3. Удалить объекты, созданные в up, в порядке «сначала зависимые»: view
     `v_checkpoint_latest` → view-зависимости → индексы, созданные в up
     (`idx_queue_claim_pending`, `uq_worker_active_sector` остаётся из v1) →
     триггеры (если появятся в up) → таблицы, созданные в up: `sector_counters`,
     `backfill_state` (порядок между ними не важен — взаимных FK нет; обе ссылаются
     только на `campaigns`).
  4. Rebuild-таблицы, изменённые в up (родительские и дочерние), возвращаются к
     схеме v1 стандартным rebuild-циклом: создать v1-таблицу под временным именем →
     `INSERT INTO ... SELECT` сохраняемых колонок (данные, добавленные в up,
     отбрасываются осознанно: это колонки v2) → дропнуть v2-таблицу →
     переименовать. Порядок rebuild — сначала родитель (`worker_leases`,
     `campaign_params`, `runs`, `repos`), затем дочерние (`observations`,
     `raw_responses`, `repo_accessibility`, `pins`, `upstream_pins`,
     `checkpoints`, `batch_items`, `queue_items`, `api_budget`, `api_calls`).
  5. Восстановить индексы/ограничения v1, удалённые ради rebuild.
  6. `INSERT INTO schema_migrations` записи down; `COMMIT;`;
     `PRAGMA foreign_keys=ON;`.
  7. Проверки: `PRAGMA foreign_key_check` (пусто), `PRAGMA integrity_check` (=ok),
     `PRAGMA user_version` — восстановить исходное значение v1 (сейчас 0);
     сверить SHA-256 и row counts ключевых таблиц с baseline.
  8. При любом нарушении — восстановить baseline-снимок целиком (копия файла при
     остановленных писателях, удаление парных `-wal`/`-shm`), а не доводить down
     до конца.
* Backfill больших таблиц (например, заполнение `queue_items` для ~84 тыс. репозиториев
  и discovered_bfs): пачками по 1 000–5 000 строк в отдельных коротких транзакциях с
  фиксацией водяного знака (`backfill_state`), чтобы не держать write-lock; `CREATE
  INDEX` в SQLite не имеет `CONCURRENTLY` — индексы строятся либо в окне с
  остановленными писателями, либо на копии с последующей заменой файла в окне
  обслуживания; время измеряется на копии.
* Восстановление из WAL-safe baseline: копия снимка кладётся на место БД при
  остановленных писателях; удаляются/переименовываются парные `-wal`/`-shm` (только
  после остановки всех соединений и только в копии/окне обслуживания).

### 9.3 Порядок и план простоя

1. Репетиция на копии baseline (без живой БД): применить v2, проверить checks,
   прогнать rollback, замерить длительность DDL/backfill/индексов, прогнать
   конкурентные тесты и бенчмарк claim/expiry.
2. Согласование окна обслуживания (отдельное разрешение оператора).
3. В окне: остановить/дождаться дренажа единственного писателя (PID 2104 или его
   преемника), `wal_checkpoint(TRUNCATE)`, свежий `.backup`/`VACUUM INTO`, проверки.
4. Применить миграцию одной транзакцией, проверить `integrity_check`,
   `foreign_key_check`, `user_version`, SHA-256.
5. Запустить 1 воркер на 1 секторе (soak), проверить lease/heartbeat/checkpoint/raw
   dedupe, затем 2 → 4 → … до 32 по результатам замера скорости и ошибок.
6. Простой оценивается как сумма: время дренажа + checkpoint + backup + миграция +
   проверки; до репетиции цифра не фиксируется. Если простой недопустим, миграция
   выполняется на копии с последующей атомарной заменой файла (rename) в окне —
   тот же порядок проверок, но без DDL на живой БД.
7. Ни одна деструктивная операция не выполняется без подтверждённой резервной копии
   и отдельного разрешения.

---

## 10. Набор индексов и компромисс с ценой записи (решение database engineer)

### 10.1 Обязательные индексы для конкурентной очереди и мониторинга

| Индекс | Назначение | Цена записи |
|---|---|---|
| `queue_items` PK `(campaign_id, phase, item_key)` | дедупликация и точечные выборки | обязателен, уникальность |
| `idx_queue_claim_pending (campaign_id, sector, phase, sector_seq) WHERE state='pending'` | захват следующего элемента сектора | частичный: обновляется только при входе/выходе из `pending` |
| `idx_queue_lease_expiry (lease_expires_utc) WHERE state='leased'` | поиск просроченных lease | частичный: только `leased` |
| `idx_queue_progress (campaign_id, phase, sector, state)` | динамический расчёт outstanding/скорости | обновляется при смене состояния |
| `uq_worker_active_sector (sector) WHERE state IN ('active','draining')` | один активный воркер на сектор | одна строка на сектор |
| `batch_items` индекс `(campaign_id, phase, sector, batch_no, status)` | подсчёт `items_done` для checkpoint в той же транзакции | зависит от числа строк batch |
| `api_calls (worker_id, called_utc)` и `(endpoint_class, called_utc)` | измерение стоимости квоты и окна скорости | журнал append-only, два индекса; допустимо, если замер покажет, что не тормозит |
| `repos (sector) WHERE merged_into IS NULL` | выборка репозиториев сектора для отчётов | опционально: включать только если `EXPLAIN QUERY PLAN` без него показывает scan; очередь уже несёт `sector` |

Существующие уникальные ограничения (`repos(name_key)`, `repos(github_id)`,
`repo_names(name_key)`, `raw_responses` уникальности, `observations` и др.) сохраняются;
новые индексы не дублируют уже покрытые префиксы.

### 10.2 Компромисс

* Каждый дополнительный индекс увеличивает WAL-трафик и работу на коммит; при
  `synchronous=FULL` доминирует fsync, но накладные расходы на индексы растут с числом
  строк. Поэтому:
  * частичные индексы для `pending`/`leased` (малая доля строк) вместо полного
    индекса по `state`;
  * не индексировать большие текстовые поля (`observations.value` уже входит в
    `UNIQUE`; при доказанной дороговизне заменить уникальность на `observation_id`+
    хэш значения — отдельным решением с замером);
  * не добавлять индекс «на всякий случай» без `EXPLAIN QUERY PLAN` до/после.
* Доказательство: на копии БД с representative row counts (текущие 84 тыс. repos +
  синтетический `queue_items` на 500 тыс. строк) прогнать `EXPLAIN QUERY PLAN` для:
  claim, lease expiry, progress, checkpoint count; замерить `.timer on` до/после
  добавления/удаления индекса; зафиксировать план и время. Индекс, не используемый
  планом, удаляется.
* Индексы на живой БД не создаются в рамках Этапа B; все замеры — на копии.

---

## 11. Хранение, архивирование и партиционирование (решение database engineer)

* **Сырые ответы.** `raw/` — контентно-адресуемые файлы
  `raw/<body_sha256[:2]>/<raw_id>.json.gz`; дедупликация по естественному ключу
  `(campaign_id, endpoint, request_key, body_sha256)` — сначала `SELECT`, затем
  запись файла и вставка (см. F-09 и раздел 3.1: `raw_id` по legacy-формуле, без
  пересчёта); запись атомарная (временный файл в том же каталоге → fsync →
  `os.replace` → проверка существования). `raw_responses` — append-only; не удалять
  строки, на которые ссылаются `observations.raw_id` / `repo_accessibility.raw_id`.
* **Срок хранения.** Все данные кампании хранятся до публикации отчёта и отдельного
  решения оператора; после публикации допускается архивирование кампании целиком
  (`VACUUM INTO archive/registry-<campaign>-<date>.sqlite3` + tar `raw/`), но не
  выборочное удаление доказательств.
* **Рост БД и WAL.** Метрики: размер `registry.sqlite3`, размер `-wal`, число строк
  `raw_responses`, `commits`, `patches`, `file_changes`, `conflict_hunks`. При
  превышении порога (например, 10 ГиБ или свободное место < 20%) — остановка приёма
  новых элементов, архивная копия и отдельное решение; удаление файлов без
  разрешения запрещено. WAL-файл ограничивается `wal_autocheckpoint` и короткими
  транзакциями; `PRAGMA wal_checkpoint(TRUNCATE)` — в простое.
* **Партиционирование.** SQLite не поддерживает физическое партиционирование;
  логическое разделение — колонка `sector` и частичные индексы. После завершения
  кампании возможны отдельные архивные БД на сектор (только для чтения/анализа) как
  альтернатива единой БД — это не меняет рабочую модель (D5).
* **VACUUM и автоочистка.** `PRAGMA auto_vacuum=INCREMENTAL` требует установки до
  создания таблиц или полного `VACUUM` (переписывает файл, требует места и
  write-lock) — только в окне обслуживания после `.backup`/`VACUUM INTO`. Без
  смены режима периодически делается `VACUUM INTO` снимок; рабочий файл не
  переписывается на месте.
* **Служебные журналы.** `checkpoints` и `sector_counters` — append-only/служебные; после
  кампании архивируются вместе с основной БД; `api_calls` можно агрегировать
  (сводка по классам/часам) после завершения кампании, сохраняя сырые данные до
  публикации.

---

## 12. Проверки конкурентности и критерии приёмки (D13)

Все проверки — на копиях БД/каталога и с тестовыми/мок-токенами; живая БД и PID 2104
не используются.

| # | Сценарий | Ожидаемый результат |
|---|---|---|
| T1 | Дубликат `item_key`: два воркера одновременно ставят/обрабатывают один `(campaign_id, phase, item_key)` | В БД ровно одна строка `queue_items`, один `batch_items`; второй получает 0 строк при claim или `INSERT OR IGNORE`; `SELECT COUNT(*) ... GROUP BY ... HAVING COUNT(*)>1` пуст |
| T2 | Гонка записи raw-файлов: N параллельных процессов вызывают `fetch_store` для одного endpoint/body | Ровно один файл и одна строка `raw_responses`; файл читается, gzip валиден, SHA-256 тела совпадает; нет исключений PK/UNIQUE; временные `.tmp` не остаются |
| T3 | Восстановление lease: воркер захватил элемент и «умер» (kill -9 / остановлен heartbeat) | После истечения TTL другой воркер возвращает элемент в `pending`, `attempts` увеличивается, элемент обрабатывается и становится `done`; старый воркер (если ожил) не может записать `done` (fencing) |
| T4 | Checkpoint после resume: остановка в середине батча, перезапуск | `v_checkpoint_latest.items_done` = `COUNT(*)` завершённых `batch_items` этого батча; старые строки checkpoint не перезаписаны; повторный resume не меняет число `done`; новый `run_id` виден |
| T5 | Одновременные воркеры: 2, 4, затем до 32 на разных секторах, общий rate limiter | Нет дублей `item_key`, нет `database is locked` сверх retry-политики, суммарные вызовы API не превышают бюджет токенов, каждый элемент принадлежит ровно одному сектору, прогресс монотонен |
| T6 | Отказ одного воркера (kill -9) при работающих остальных | Остальные продолжают; сектор отказавшего освобождается после TTL; кампания не завершается с ошибкой; в отчёте — инцидент и число потребованных retry |
| T7 | Два воркера пытаются занять один сектор | Уникальный частичный индекс не даёт вставить второй активный lease; второй воркер завершается с понятной ошибкой (или ждёт) |
| T8 | Гонка `raw_responses` с унаследованным путём (старый `run_id` в пути) | Существующая строка не дублируется; новый путь не ломает старую; проверка файла проходит |
| T9 | Вторичный 403/429 от GitHub (мок) | Процесс не падает; `pause_until_epoch` записан; элемент возвращён в `pending`; `attempts` не изменён; после паузы продолжает работу |
| T10 | Проверка Compare fallback (мок 404/422 и реальный кейс) | 200 → фиксируется `ahead_by/behind_by`; 404/422 → повтор с формой `owner:repo:branch`, затем fallback; наблюдение `fork_meta` с JSON-ключом `compare_fallback` (`method`, `http_status`, `reason`, `ahead_by`, `behind_by`, `captured_utc`); нет молчаливого «0 коммитов» |
| T11 | Миграция v2 на копии baseline: up → проверки → down/restore | `integrity_check=ok`, `foreign_key_check` пуст, `user_version` соответствует; down выполняется в точном порядке раздела 9.3; данные не теряются |
| T12 | Границы `attempts` (max_attempts=3): первый и второй retryable-сбои; третий | После первого и второго сбоя `attempts=1/2`, состояние `pending`; после третьего `attempts=3=max_attempts`, состояние `failed`; secondary 403/429 между ними не увеличивает `attempts` |
| T13 | Зомби-воркер: владелец lease «оживает» после истечения и переобработки элемента другим воркером | Финализация зомби отклонена (0 строк по fencing `leased_by + lease_epoch`); результаты нового владельца записаны атомарно; дублей `batch_items`/`observations` нет |

Критерий приёмки всего многопроцессного запуска: закрыты все восемь пунктов
`P0_REMEDIATION_PLAN.md`, пройдены T1–T13, на копии с representative row counts
получены планы и тайминги `EXPLAIN QUERY PLAN`, выполнен пилот 2 → 4 воркеров с
измерением скорости, ошибок, расхода квоты и целостности БД.

---

## 13. Отказы и восстановление

| Отказ | Обнаружение | Реакция |
|---|---|---|
| Падение воркера / kill -9 | heartbeat не обновляется; lease просрочен | Reaper возвращает элементы в `pending`, помечает lease `expired`; новый воркер сектора подхватывает |
| Зависший сетевой вызов | превышение таймаута запроса (60 с) / отсутствие heartbeat | Запрос завершается по таймауту; при долгом git — разбить на шаги/продлевать lease; lease истекает, элемент переобрабатывается |
| `SQLITE_BUSY` | код ошибки | Повтор с backoff/джиттером; `busy_timeout=5000`; отсутствие sleep внутри транзакции |
| Рост WAL | размер `-wal` выше порога | Найти долгую транзакцию/читателя; `wal_checkpoint(TRUNCATE)` в простое; при переполнении — остановить приём и разобрать |
| Переполнение диска | свободное место ниже порога | Остановить claim новых элементов, освободить место по разрешению; не удалять raw-доказательства |
| Исчерпание квоты | `remaining` близко к 0 / 403 | Пауза до `reset_epoch`; элементы ждут в очереди, не теряются |
| Вторичный лимит | 403/429 с `Retry-After`/сообщением | Общая пауза `pause_until_epoch`; элемент в очередь; процесс жив |
| Повреждение БД | `integrity_check != ok` | Остановить всех писателей; восстановить из последнего WAL-safe baseline/снимка; зафиксировать инцидент |
| Конфликт миграции | `user_version` не совпадает / ошибка DDL | Миграция в транзакции откатывается целиком; восстановить baseline-снимок; разобрать причину |

---

## 14. Вне области этого этапа

* W-1–W-4 и отдельный аудит тестов/документов — отдельный трек, не смешивается.
* F-04, F-05, F-08, F-13 из Stage A не входят в восемь блокеров Этапа B; их
  исправления планируются отдельно. Влияние на конкурентность минимально: F-13
  (коллизия `repo_accessibility` в одну секунду) устраняется в схеме v2 при
  необходимости, но не является условием допуска воркеров; F-10 (adoption имени)
  ограничивается неизменяемостью сектора (D4), полный механизм — отдельным решением.
* Изменение кода, тестов, `SCHEMA.sql`, `campaign.py`, живой БД, PID 2104,
  остановка/перезапуск кампании, запуск воркеров и пилот, commit/push/публикация —
  запрещены без отдельного разрешения.

---

## 15. Открытые вопросы и пробелы (с предлагаемым значением по умолчанию)

| Вопрос | Предлагаемое значение по умолчанию |
|---|---|
| Точное значение `lease_ttl_seconds` и `heartbeat_seconds` при `git clone` с таймаутом 900 с | TTL 180 с, heartbeat 30 с для шагов с git; для сетевых шагов — TTL 90 с, heartbeat 15 с; продление lease в цикле git-операции. Уточнить замером на копии |
| `max_attempts` до перевода в `failed` | 3; `parked` для отсутствующего upstream pin — отдельно, без сжигания попыток |
| `target_minutes` по умолчанию | 120 (параметр CLI/отчёта, не константа в коде) |
| `batch_size` | Зафиксировать в `campaign_params` (например, 25 как сейчас) и запретить его изменение после старта; точное значение выбрать по замеру размера транзакции |
| `N_tok` | Начать с 1 (фактически доступен только `$GITHUB_TOKEN_2`); после измерения списания и добавления токенов в Vault пересчитать по формуле; 8–16 не считать потребностью |
| Нужны ли GraphQL и `If-None-Match` | Включить в измерение как кандидатов; применять только при подтверждённом снижении фактического списания |
| Реализация `sector_seq` и `batch_no` | Счётчик на сектор в таблице `sector_counters` (обновляется в той же транзакции, что и enqueue); `batch_no = sector_seq // batch_size`; тест на неизменность при resume |
| Судьба `manifest_sha256` в `runs` | Исправить в рамках F-12: писать реальный SHA-256 файла `manifests/<run_id>.txt` (и создавать файл) вместо хэша `git status`; старые строки не переписывать |
| Момент остановки PID 2104 и окно миграции | Только по отдельному разрешению оператора; до него кампания продолжает работу, миграция и пилот не запускаются |
| Восстановление после потери питания при `synchronous=NORMAL` | Остаться на `synchronous=FULL`; переход на `NORMAL` — отдельное решение с оценкой риска и замером |
