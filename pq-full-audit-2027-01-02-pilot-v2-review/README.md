# pq-full-audit 2027-01-02 — пакет для независимого аудита pilot-v2

Назначение — передать материалы для самостоятельной проверки без доступа к
машине, где делался пилот:
1) актуальный архив исходников и артефактов `/tmp/pq-full-audit/pilot-v2`;
2) копии четырёх спорных файлов (`base`, `current`, диффы) и их контрактный
   контекст;
3) read-only свидетельства `verify`/`status` по копии БД пилота.

Экспорт: 2027-01-02 ~15:13 UTC. Основной репозиторий (`/vercel/sandbox/repo`,
HEAD `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`), live-БД
(`/tmp/pq-full-audit/registry.sqlite3`) и старая кампания при экспорте не
изменялись (в репозиторий писались только read-only копии; состояние
зафиксировано в `disputed-four/repo-state-at-export.txt` и
`evidence/db-sha256-before.txt` / `db-sha256-after.txt`).

## Состав

```
pilot-v2/
  pilot-v2-sources-2027-01-02.tar.gz   архив pilot-v2 (94 файла, без db/ и raw/)
  pilot-v2-sources-2027-01-02.tar.gz.sha256
  pilot-v2-files.txt                   полный список файлов архива
evidence/
  verify-pilot-v2-one.json             полный JSON verify кампании pilot-v2-one (rc=0, 16/16)
  verify-pilot-v2-two.json             полный JSON verify кампании pilot-v2-two (rc=0, 16/16)
  status-pilot-v2-one.json             полный JSON status кампании pilot-v2-one
  status-pilot-v2-two.json             полный JSON status кампании pilot-v2-two
  verify-summary.txt                   сводка verify + PRAGMA + хэши БД
  pilot-v2-db-summary.json             read-only SQL-выжимка по БД пилота
  data-inventory.txt                   размеры/хэши db/ и raw/
  db-sha256-before.txt, db-sha256-after.txt
  check-commands.txt                   список выполненных команд
disputed-four/
  README.md                            опись и пояснения к четырём файлам
  base/                                версии до спорных правок (4 файла)
  current/                             версии из рабочего дерева на 2027-01-02 (4 файла)
  diffs/                               патчи по коммитам и общий diff base -> current
  contract/                            architecture-contract, CONVENTIONS, README, conftest, выдержки
  COMMITS.txt                          история коммитов и --stat
  repo-state-at-export.txt             HEAD / git status / git diff --stat на момент экспорта
SHA256SUMS.txt                         контрольные суммы всех файлов пакета
```

## pilot-v2: что вошло в архив и что не вошло

Архив `pilot-v2/pilot-v2-sources-2027-01-02.tar.gz` (SHA-256
`56749cbfa3468f7b290903b19d99d9ca94f649db5b35513f4ea9c94bdd48b1fd`)
содержит 94 файла: `campaign.py`, `migrate.py`, `p0v2/` (12 модулей),
`schema/`, `tests/`, `baseline-v1/`, `snapshot/` (включая
`p0-v2-PASS-2792dbd.tar.gz`), `manifests/`, `logs/`, `workers/`.
Распаковка: `tar -xzf pilot-v2-sources-2027-01-02.tar.gz` (корень — `pilot-v2/`).
Список файлов — `pilot-v2/pilot-v2-files.txt`.

В архив **не вошли** данные (слишком велики для GitHub-раздачи, см.
`evidence/data-inventory.txt`):

- `pilot-v2/db/` — 546 MB, два файла SQLite по 286 027 776 байт:
  `registry.sqlite3` (sha256 `23cdae299aa7c26c1898118857feec06493ecd78b9451662b70c089db01062cc`),
  `migration-test.sqlite3` (sha256 `4276dc4f7930a1795bb40ca82667188347e03feb8d7f52ce44f1b0e6384eaac3`);
- `pilot-v2/raw/` — 137 MB, 58 403 файла сырых ответов GitHub API.

Их содержимое в части, нужной для проверки, отражено в `evidence/`:
`verify-pilot-v2-one.json` / `verify-pilot-v2-two.json` (по 16 проверок, все
`true`), `status-*.json`, `pilot-v2-db-summary.json` (полные строки `runs` и
`worker_leases` пилотных кампаний, раскладка `queue_items` по фазам/секторам/
состояниям, счётчики `checkpoints`, `api_calls`, `observations`, `raw_responses`).
Если для аудита потребуются сами `db/` и `raw/`, их можно передать отдельно.

## Что важно учесть при чтении evidence

- `verify` и `status` запускались на копии БД пилота
  `/tmp/pq-full-audit/pilot-v2/db/registry.sqlite3` (read-only соединение
  `file:...?mode=ro`). Хэши БД до и после совпали (см. `db-sha256-*.txt`).
- `verify` обеих кампаний: rc=0, `ok=true`, `pass=true`, 16/16 проверок.
  `PRAGMA integrity_check` = `ok`, `foreign_key_check` пуст, `user_version=2`.
- `runs.ended_utc IS NULL`: **0** в пилотных кампаниях `pilot-v2-one` (3 runs) и
  `pilot-v2-two` (8 runs); **17** строк с NULL относятся к
  `baseline-2027-01-01` (загрузка реестра, не пилотная кампания). Прошлая
  формулировка «0 rows with NULL ended_utc remain» верна только для пилотных
  кампаний — здесь это зафиксировано явно.
- `p5_excluded` = true, `queue_items` с `phase='P5'` — 0: P5 в пилот не входил.
- Секторов в реестре: 32 (`SELECT COUNT(DISTINCT sector) FROM repos`); в
  `queue_items` пилота задействованы 3 сектора (`pilot-v2-one`) и 8
  (`pilot-v2-two`) — пилот работал по части реестра, как и задумано.
- Тесты в рамках этого экспорта не запускались (проверка — только `verify`/
  `status` и read-only SQL). Результаты тестового прогона в этот пакет не
  входят и не заявляются.

## Четыре спорных файла

Подробности — в `disputed-four/README.md`. Кратко: `base` = версия до спорных
правок (`eb87228^` для трёх файлов, `HEAD` для `tests/test_llm.py`),
`current` = рабочее дерево на 2027-01-02 (включая незакоммиченную правку
`tests/test_llm.py`), `diffs/` — патчи по коммитам и общий diff. Контрактный
контекст: `docs/architecture-contract.md` (§2.4, §2.7) и `.mlai/CONVENTIONS.md`,
в версиях HEAD и рабочего дерева (там есть незакоммиченные правки,
сделанные до экспорта, — сохранены как есть), плюс `README_HEAD.md`,
`tests_conftest_HEAD.py` и `contract_excerpts.md`.

## Проверка целостности пакета

Из корня каталога пакета:

```
sha256sum -c SHA256SUMS.txt
```

## Границы

Пакет не содержит: файлов `db/` и `raw/` пилота (см. выше), live-БД
`/tmp/pq-full-audit/registry.sqlite3`, старой кампании
`/tmp/pq-full-audit/campaign.py` (её состояние не менялось), а также самого
рабочего дерева основного репозитория (приложены только копии четырёх
файлов и контрактных документов).
