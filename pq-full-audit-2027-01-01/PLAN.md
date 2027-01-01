# PLAN.md — Полномасштабный аудит форков (fork campaign) + отдельный трек N-3 (версия 2)

Статус: план исправлен по результатам независимой проверки (5 пунктов, 7 дефектов v1);
подготовительные шаги 1–5 выполнены (фиксация состояния, входной манифест, seed-реестр
SQLite, офлайн-preflight — PASS 103/103). **Запуск кампании не начат и ждёт отдельного
разрешения оператора.** Дата: 2027-01-01. Документ самодостаточен и живёт вне
репозитория; исходная версия сохранена как `inputs/plans/PLAN_v1_2027-01-01.md`.

---

## 0. Границы и запреты (действуют на весь план)

* Ничего не менять в репозитории pqreadiness: без commit, push, PR, merge, публикации.
* Все исследовательские данные — только вне репозитория: `/tmp/pq-full-audit/`.
* Текущее рабочее дерево (2 изменённых файла + untracked-артефакты) **исключено** из любых
  операций кампании: не читать как источник для кампании, не перемещать, не удалять,
  не откатывать. Коммиты не являются условием запуска read-only исследования.
* Не смешивать трек N-3 и кампанию: одна задача не блокирует и не загрязняет другую.
* Запрещено объявлять аудит закрытым формулировками «проверено 69 тысяч форков» или
  «проверены все доступные форки», если SQLite-реестр не подтверждает это по каждому узлу
  и каждой сети (запрос + SHA реестра называются вместе с числом).
* Две отдельные метрики покрытия, не заменяющие друг друга:
  inventory-покрытие (100% узлов реестра имеют достоверный статус и полный листинг форков)
  ≠ source-review-покрытие (100% уникальных изменений прочитаны или обоснованно
  помечены not_read). Числа берутся только из SQLite-представлений раздела 5.

---

## 1. Фиксация исходного состояния (выполнено 2027-01-01)

* HEAD: `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`, ветка `feat/stage6-dependency-reporting`.
* Изменённые файлы (tracked): `.mlai/CONVENTIONS.md`, `tests/test_llm.py`.
* Untracked: `benchmark/bounty-2026-12/stage-6-results/{cosmos-sdk,sp1}/report.pdf`,
  `docs/ai-audit-2026-12/`, `docs/audit-safe-2026-12-30.md`, `examples/pqreadiness-out/`.
* Контрольные хеши всех 31 файла (изменённые + untracked): `SHA256_WORKTREE_2027-01-01.txt`
  (SHA-256 самого манифеста: `a11b0e8e3fab4f6b3aa4dfb0e068b1840b16a0f6396b0c68f84c7486b521a38a`).
  Снимок текста состояния: `STATE_2027-01-01.txt`.
* Входной манифест данных кампании `SHA256_INPUTS_2027-01-01.txt`: 1037 файлов,
  160 650 598 байт, SHA-256 `d191abe24435c3e8aad2959d28f3eaa3f147a9aba815371e9785473481091cda`.
  Состав: `inputs/` 39 файлов (контракт, docs-snapshot, планы, review, worktree-files),
  `/tmp/ai-audit` 167 файлов (71 087 693 байт), `/tmp/stage6` 831 файл (86 059 522 байт).
* Перед каждым этапом кампании сверять: `git rev-parse HEAD`, `SHA256_WORKTREE_2027-01-01.txt`
  и `SHA256_INPUTS_2027-01-01.txt`. Любое расхождение — чужая работа: не трогать и
  остановиться до решения оператора.

## 2. Источники задания (что объединено в этот план)

1. Основной план кампании P0–P9 и его предполётная проверка (приложения 3/4 из переписки).
2. Дифференциальная методика «fork differential audit» с P0.5 (приложение 5).
3. Дополнительная выборка проектов и критерии приёмки (приложение 5, разделы 3–4).
4. Уточнения агента: pinning upstream SHA, patch-id, детерминированный приоритет,
   статус 404, офлайн-тест BFS, resume.
5. Решение оператора: типизированная классификация для N-3 — отдельным треком после
   отдельного разрешения; процессные запреты раздела 0.
6. Независимая проверка PLAN v1 по 5 пунктам (полнота входов; дедупликация без потери
   альтернатив; merge/dependency bumps/новые файлы; checkpoint/resume; защита от изменения
   репозитория) и 7 дефектов, исправленных в этой версии:
   * неполнота списка входов (не учтены `/tmp/stage6` и часть `/tmp/ai-audit`, не учтены
     документы Stage 1–6) → раздел 3 и P0.5;
   * дедупликация по `repo.id` невыполнима на старых данных (поля `id` нет) → P0;
   * нет ключа дедупликации механизмов и карты старых ID → P0.5 и P7;
   * merge-коммиты сравнены обобщённо, без правил diff по родителям → P3;
   * классы generated/vendor/binary/lock/docs/fixtures и подклассы dependency bumps не
     закреплены как обязательные правила → P4;
   * seed-лист P8 неполон (Wave A/B, PQC 12+2, 42 поисковых, 16 residual и др.) → P8;
   * checkpoint/resume был только заявлен, без доказательства → «Preflight» и раздел 7;
   * «100%» не были привязаны к реестрам и проверяемым SHA → раздел 5.

## 3. Ресурсы и полный состав входных данных

### 3.1 Закреплённые входные данные (только они читаются кампанией)

Все входы перечислены в `SHA256_INPUTS_2027-01-01.txt`; пути в манифесте относительны
`/tmp/pq-full-audit/` (`inputs/…`, `../ai-audit/…`, `../stage6/…`).

**`inputs/` (39 файлов, неизменяемая копия, 3 503 383 байт):**
`contract/` (`HEAD.txt`, `git_status_untracked.txt`, `git_diff_names.txt`, `worktree.diff`,
`git_log_60.txt`, `W-1.diff`…`W-4.diff`), `docs-snapshot/` (копия документов и JSON из
`docs/ai-audit-2026-12/`), `plans/PLAN_v1_2027-01-01.md`, `review/REVIEW_2027-01-01.txt`,
`worktree-files/{CONVENTIONS.md,test_llm.py}`.

**`/tmp/ai-audit/` (167 файлов, 71 087 693 байт) — первичный сбор, использовать как есть:**
* `forks/*.jsonl` — 25 файлов, 69 008 записей (только прямые форки; строки с
  отсутствующим `id` не выдумываются); `forks.log`, `fork_triage.json` (39 записей),
  `triage_table.txt`, `frag_*.md`, `appendix_c.md`.
* `catalog.json` (26 проектов; списки форков есть для 25, у `Autumn-27/ARTEX` списка нет),
  `cache.json` (44,5 МБ — сохранённые ответы API, в т. ч. репозитории с числовым `id`),
  `head_commits.json` (12), `compare/` (25 файлов, 744 сравнения), `compare_summary.txt`.
* `trees/` (снимки деревьев), `files/` (25 каталогов), `level3-compare-2026-12-31.json`
  (1,5 МБ), `level3-summary-2026-12-31.json`, `source-review-screening.json`,
  `source-review-diffs.json`, `source-review-dedupe.json`, `tier3_shortlist.json`/`.txt`
  (138 записей), `advisories.json`, `advisories-artex.json`, `advisories-artex-full.json`,
  `advisories-artex-classified.json`, `artex_classes.txt`, `frag_adv_ids.md`,
  а также скрипты сбора (`gh.py`, `forks.py`, `compare.py`, `trees.py`, `tier1.py`).

**`/tmp/stage6/` (831 файл, 86 059 522 байт) — живой срез 2027-01-01:**
`search_live.json` (6 запросов, 42 уникальных репозитория, суммарный `total_count` 513,
по 10 позиций на запрос при обрезанной выдаче — `page_capped_at_10=1` для 4 запросов),
`residual_candidates.json` (80 записей, 16 форков, 4 upstream), `residual_commit_details.json`,
`residual_licenses.json`, `capped_live.json` (9), `ahead_live.json` (138), `pinned_live.json`,
`owners_live.json` (477 репозиториев владельцев), `err404_live.json` (37),
`catalog_live.json` (26), `rows3060.json`, `forks_agg.json`, `live_cache.json` (64,6 МБ),
`vigilo-chk/` и `vigilo.tar.gz` (исходники `certeu/vigilo`).
По `evidence/METHODS_NOTE.md` эти live-файлы намеренно не копировались в evidence, поэтому
их перенос в реестр — обязательный шаг P0 (иначе P8 повторит уже сделанный поиск).

**Документы Stage 1–6 (в `inputs/docs-snapshot/`, источник — `docs/ai-audit-2026-12/`):**
`FORK_RANKING_AND_SELECTION.md`, `FORK_ARCHITECTURE_REVIEWS.md`,
`SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md`, `UNIFIED_ARCHITECTURE_MATRIX.md`,
`INTEGRATION_PLAN.md`, `SOURCE_REVIEW_CHANGE_FAMILIES.md`,
`AI_AUDIT_RUNTIME_ARCHITECTURE_SPEC.md`, `AI_AUDIT_ECOSYSTEM_REVIEW.md` (§4.8, строки
138–148 — сводная таблица 8 механизмов ядра: `envelope`, `nonce`, `BudgetLedger`,
`EffectiveBudget` и др.; в матрице из 49 строк их нет), `AI_AUDIT_ARCHITECTURE_DECISIONS.md`
(AD-01…AD-13), `AUDIT_STAGE_2_5_RESULTS_2026-12-31.md`, `audit-safe-2026-12-30.md`,
`evidence/METHODS_NOTE.md`, `evidence/README.md`, `evidence/SHA256SUMS.txt` и все
evidence-JSON (`fork-triage`, `fork-compare`, `fork-compare-ahead`, `level3-compare`,
`level3-summary`, `source-review-screening`, `source-review-diffs`, `source-review-dedupe`,
`catalog`, `head-commits`, `advisories-artex`, `advisories-other-repos`).

### 3.2 Seed-реестр (подготовлен, `seed_registry.sqlite3`)

SQLite (WAL, `integrity_check` ok, `foreign_key_check` 0; SHA-256
`4b55c492151fbfb6cd6240a6f54d031686c6fc9020ce5b64018fa083a34e42b7`) собран по
`SCHEMA.sql` (SHA-256 `e0aeaadfa0968195647c31b7275ebc8f2568da768ca3a1a0ac1257eebee0c4f8`).
Содержимое: `repos` 69 662, `repo_names` 69 663, `repo_roles` 70 965, `repo_upstream`
69 662, `occurrences` 71 257, `pins` 58, `mechanisms` 57, `mechanism_legacy_ids` 57,
`change_families` 10, `decisions` 13, `papers` 1, `search_queries` 6, `input_manifest` 1037.
Роли: `direct_fork` 69 008, `compared` 744, `owner_repo` 477, `tier3_shortlist` 138, `ahead_live` 138,
`referenced_in_evidence` 111, `search_hit` 42,
`err404_live` 37, `catalog_project` 26, `catalog_live` 26, `fork_network_upstream` 25,
`fork_triage_upstream` 25, `source_review_screened` 18,
`residual_candidate` 16, `stage1_selected` 15, `pinned_s2` 15, `pinned_s3` 15,
`pqc_candidate` 12, `head_commits_snapshot` 12, `stage1_reserve` 10, `capped_live` 9,
`pinned_family` 9, `source_review_diffed` 9, `stage3_wave_b` 8, `stage3_wave_a` 7,
`out_of_saved_selection` 5, `residual_upstream` 4, `pqc_adjacent` 2,
`discovered_dependency` 1, `excluded_candidate` 1 (`joemiller/pqaudit` — исключён решением
от 2026-12-31). `seed_class`: `seed` 69 550,
`reference_only` 111, `discovered_dependency` 1.
Независимая проверка 2027-01-01 (пересчёт из исходных файлов, без использования кода
сборщика) подтвердила объединение: сырой union JSON-источников 69 542 имени + doc-токены;
`fork_triage.json` содержит только 25 upstream-имён и счётчики (`per_repo`, `total`),
которые в реестр не попадают (версия сборщика до исправления ошибочно превращала 14
ключей-счётчиков в фиктивные repos — исправлено, реестр пересобран: 69 676 → 69 662).
Кампания стартует с копии `seed_registry.sqlite3` → `/tmp/pq-full-audit/registry.sqlite3`
(пересборка допустима только командой `load_seed_registry.py` при неизменном `SCHEMA.sql`).

### 3.3 Прочие ресурсы

* Токен `GITHUB_TOKEN_2`: core 5 000/ч, graphql 5 000 points/ч, search 30/мин,
  code_search 10/мин. Анонимный `git ls-remote` по публичным репозиториям REST-квоту
  не расходует — основа массового сбора refs (P2).
* Пагинация проверена вживую: `per_page=100`, страницы за пределами 10 000 отдаются
  (пример: 22 000 записей), `Link: rel="last"` корректен.
* Машина: 16 CPU, 12 ГБ RAM, 817 ГиБ свободно в `/tmp`.

---

## 4. Этапы кампании

### P0 — Реестр и перенос старых данных (seed выполнен)
SQLite-база `/tmp/pq-full-audit/registry.sqlite3` (WAL, транзакции по батчам, checkpoint,
идемпотентный resume). Перенос старых данных из `/tmp/ai-audit/` и `/tmp/stage6/` с
сохранением provenance (`source`, `locator`, `run_id`); каждый входной файл — строка
`input_manifest` с SHA-256.

**Правило идентичности репозитория (исправлено):** числового `repo.id` в старых данных
нет (поля `full_name, created_at, pushed_at, stars, default_branch, size, archived,
disabled`). Поэтому:
1. Ключ строки — `repo_key`: `gh:<github_id>` при известном id, иначе временный
   `name:<lower(full_name)>`.
2. Старые записи вливаются по `lower(full_name)` в `repo_names`; если тот же репозиторий
   встречается в `cache.json` / `stage6/live_cache.json` / `owners_live.json` с числовым
   `id`, строка `name:…` сливается с `gh:<id>`: `repo_merges(merged_from, merged_into,
   reason, evidence)`, `repos.merged_into = gh:<id>`, имя становится `alias`.
   Выдумывать id запрещено; слияние только по документированному id из API-ответа.
3. `merged_into IS NOT NULL` строки исключены из всех знаменателей покрытия.
4. Переименование (`rename`) фиксируется только по авторитетному ответу `/repos`; листинг
   форков и алиасные запросы регистрируют `alias` и никогда не меняют `canonical_full_name`.
5. 404 не различает deleted/private — запись `not_found` с формулировкой
   «deleted or private (indistinguishable)».
6. `input_manifest` и `observations` — append-only (триггеры на UPDATE/DELETE);
   `runs.worktree_status_entries = 31` (CHECK) защищает от использования изменённого дерева.

### P0.5 — Нормализация известных механизмов Stage 1–6 (seed выполнен)
Загружаются ВСЕ перечисленные в 3.1 документы и evidence-JSON. Seed содержит:
57 механизмов (8 ECO-01…ECO-08 из `AI_AUDIT_ECOSYSTEM_REVIEW.md` §4.8 + 49 S2-01…S2-15 и
S3-01…S3-34 из `UNIFIED_ARCHITECTURE_MATRIX.md`), 10 семейств изменений F1–F10
(`SOURCE_REVIEW_CHANGE_FAMILIES.md`), 13 решений AD-01…AD-13
(`AI_AUDIT_ARCHITECTURE_DECISIONS.md`), 1 публикация (Chai, arXiv:2606.26933v1), 6 запросов
поиска.
**Ключ и правило ID:**
* `mechanism_key = 'mk:' || first16hex(sha256(title_norm))`; `mechanisms.title_norm` UNIQUE
  (нормализованный заголовок без регистра/пунктуации/пробелов).
* Старые ID сохраняются в `mechanism_legacy_ids(legacy_id, mechanism_key, origin_set)`
  и не переименовываются; отчёт строится по карте `legacy_id → mechanism_key`.
* При совпадении нового механизма по `title_norm` новый ID **запрещён**: используется
  существующий `mechanism_key`, найденный legacy ID добавляется в отчёт.
* Одинаковое назначение ≠ одинаковый механизм: контейнерный sandbox, процесс с
  syscall-ограничениями и удалённая среда — три реализации. Похожий, но другой механизм
  не сливается, а получает связь `mechanism_variants(from_key, to_key, relation, rationale,
  source, locator)` с одной из меток: `duplicate` / `same_implementation` /
  `alternative_implementation` / `extension` / `new` / `needs_validation`.
* Неоднозначное совпадение не решается молча: метка `needs_validation`, кандидат
  записывается в отчёт, а не объединяется с существующим.

### Preflight — офлайн-проверка пайплайна (выполнено, PASS)
`preflight.py` (SHA-256 `1bef7ad022360e055d0992f295dec396d23e251fa23d022f36f1c194252d6b40`)
на синтетической сети под `/tmp/pq-full-audit/preflight/`. Результат:
`PREFLIGHT_REPORT.md` (SHA-256 `8cad8db269c69052005257eb0f1a61cecf3216be1edd76e72999e37256fb2e32`),
`PREFLIGHT_REPORT.json` (`30fdcf38949f59811c58592c4c0e0d9950509c80ea1cfa3be9f9f16978e67949`),
БД `preflight/preflight.sqlite3` (`6f3241e16648c1afc42aa0a4307a3ee1de3e7f509f4f6f996a80bd69e0d5213e`).
**Итог: 103 проверки, 0 провалено** (`verdict: PASS`), длительность 1.1 с.

Сценарий: 14 узлов реестра (up1 `gh:100` с 7 форками, merge-коммитом, страницей-алиасом
и name-only плейсхолдером `org/up1-old`; up2 `gh:200`; `gh:300` появляется только в run2;
переименование `bob/f2 → bob/f2-renamed`; 404 для `eve/x1` и `ghost/absent`);
17 коммитов, 20 patch-единиц, 19 patch-групп. Три запуска воркера: run1 (`P1` 15, `P2`
падает `os._exit(137)` на batch 1 после 1 item), run2 (`P1_refresh` 14, `P2` 12, `P3`
падает на batch 1), run3 (resume: `P3` 12, `P6` 17 ревью, exit 0); ~32 негативных теста.

Что доказано (все числа — из отчёта, сверены SQL-запросами по БД):
* WAL переживает оба краша; у упавших батчей нет checkpoint; `batch_log.jsonl` содержит
  маркеры крашей `[("run1","P2"),("run2","P3")]`.
* Не вошедшие в закрытый batch строки точно учтены (run1: `raw_responses` 1, `batch_items`
  1; run2: `raw_responses` 3, `batch_items` 1, `commits` 1, `patches` 1, `patch_groups` 1,
  `patch_group_members` 1, `file_changes` 1, `conflict_hunks` 0) и сходятся с итоговыми
  счётчиками таблиц (`v_table_counter_deltas` + `batch_log` = фактические строки).
* Повторный запуск не дублирует: `batch_items` 70, `checkpoints` 36, `repos` 15,
  `repo_names` 17, `repo_merges` 1, `raw_responses` 80 (reuse: run2 26, run3 9), `commits`
  17, `patches` 20, `patch_groups` 19, `patch_group_members` 20, `conflict_hunks` 1,
  `file_changes` 17, `dependency_changes` 2, `patch_reviews` 19, `commit_reviews` 17,
  `not_read_reasons` 15, `fork_listing_entries` 11, `fork_inventory` 14, `observations` 23,
  `repo_accessibility` 29, `upstream_pins` 1, `pins` 0.
* Дедупликация: переименование `gh:102` даёт ровно 1 `fork_meta`-наблюдение; алиас
  `alice/f1-new` регистрируется как `alias` и не переименовывает canonical; слияние
  `org/up1-old → gh:100` одно и исключает плейсхолдер из знаменателей.
* Пин upstream (`a`×40) не изменяется в run2, хотя head стал `b`×40: `pin_reuse_log.jsonl`
  фиксирует расхождение (run1 `matches=true`, run2 `matches=false`), `pin_row_frozen`
  выполняется.
* Формулы покрытия совпадают с ручным расчётом: commit {eligible 17, reviewed 11, allowed
  not_read 4, unclassified 1, pending 1, coverage 0.882353, strict 0.647059}; patch-группы
  {19, 13, 4, 2, 0.894737, 0.684211}; patch-occurrences {20, 14, 4, 0.9}; availability
  {universe 14, accessible 12, inaccessible 2, incomplete_fork_inventories 2,
  incomplete_upstreams_unknown 2, possibly_unenumerated_forks 0, gate 0}; по upstream:
  gh:100 {12, 8, 3, 0.916667}, gh:200 {3, 1, 1, 0.666667}, gh:300 {2, 2, 0, 1.0}.
* Все CHECK/UNIQUE/триггеры (31 негативный тест) действительно отклоняют нарушения.

Найдено и исправлено самим preflight: (1) в `v_table_counter_deltas` не было `run_id` —
добавлен; (2) счётчики `after_batch` писались до вставки checkpoint — исправлено в
прототипе: checkpoint вставляется первым, затем снимаются счётчики; (3) листинг форков
переименовывал canonical — исправлено: переименование только по `/repos` metadata;
(4) очередь проб повторно ставила уже известный alias в refresh-запуске — исправлено:
проба нового написания выполняется один раз за кампанию (по `repo_names`).

**Чего preflight НЕ доказывает:** работу живого GitHub API и лимитов, полноту выдач
GitHub Search, качество source-level ревью, поведение на реальных 69 тыс. форков и
производительность; ограничения перечислены в `REMAINING_LIMITATIONS.md` и
`CONTRACT_RISKS.md`.

### P1 — Полный сбор fork networks (BFS)
Каждый upstream из seed-реестра и его форки обходятся BFS: `GET /repos/{owner}/{repo}`,
`/forks` с полной пагинацией (`per_page=100`, до `Link rel="last"` и пустой страницы),
`/repos/{fork}` для потомков. Правила:
* Проба каждого НОВОГО написания `full_name` выполняется один раз за кампанию (проверка по
  `repo_names`); refresh-запуск не повторяет уже опрошенные написания.
* Canonical-имя меняется только по ответу `/repos` (authoritative), листинг — нет.
* `fork_inventory`: `listing_status = complete` только если `saw_empty` или
  `forks_listed >= declared_forks_count`; иначе `incomplete_*`, неполнота попадает в
  `v_availability` и запрещает «100%».
* Наблюдения `observations` append-only: `upstream_head`, `fork_head`, `fork_meta`
  (переименование), `not_found`.
* 429/5xx — backoff по `Retry-After`, запись `rate_limited` (disallowed-reason) без
  потери item.

### P2 — Refs и SHA (один раз на репозиторий за кампанию)
`git ls-remote` по доступным репозиториям: все branches и tags; для каждого — SHA.
P2-item выполняется один раз на репозиторий за кампанию (`batch_items` с ключом
`P2:<repo_key>`), уже выполненный item пропускается при resume. Upstream pin замораживается
на момент снимка (`upstream_pins`, `pins`): при каждом refresh-запуске P1 наблюдённый
`upstream_head` сравнивается с замороженным SHA, и расхождение пишется в
`pin_reuse_log.jsonl` (`matches: false`), само значение pin не переписывается.

### P3 — Сравнение деревьев, коммитов, файлов
Сравниваются upstream SHA (закреплённый) и fork SHA; коммиты, деревья, файлы, строки,
размеры. Три независимых идентификатора: `commit_key = repo_key@sha`, `patch_key`,
`patch_group_id`; `file_changes` по каждой паре (commit, path, change_kind) с blob SHA.
**Merge-коммиты (обязательные правила):**
* `git diff <merge>^1 <merge>` — diff к первому родителю (единица для source review по
  умолчанию) — `diff_kind = 'first_parent'`;
* `git diff-tree -m <merge>` — отдельная diff-единица к КАЖДОМУ родителю —
  `diff_kind = 'vs_parent'`, `parent_sha = …`;
* `git diff-tree -c/--cc <merge>` — combined diff — `diff_kind = 'combined'`;
* ханки, внесённые разрешением конфликтов (отличаются от обоих родителей), отдельно
  записываются в `conflict_hunks(merge_commit_key, parent_sha, path, hunk_header, ...)`
  и требуют чтения: коммит с непустыми `conflict_hunks` не может быть `not_read` с
  allowed-причиной;
* `git patch-id --stable` для merge-коммита по combined diff нестабилен/пуст и для
  группировки не используется: merge-diff-единицы получают собственные `patch_key` с
  `patch_id_stable = 0` и не объединяются по patch-id. Для обычных коммитов patch-id
  считается, но тождественность `patch_id` означает совпадение diff-текста, а не
  поведения; `patch_groups` — единица покрытия, поведение подтверждается в P6/P7.
* Root-коммит (`parents = []`) — одна единица `root` (diff с пустым деревом).
* Новые файлы (`A`) проходят отдельный обязательный проход: каждый новый файл получает
  `file_class` и статус чтения.

### P4 — Классификация файлов, приоритеты, dependency bumps
Классы файлов (`file_changes.file_class`): `source`, `generated`, `vendor`, `binary`,
`lockfile`, `minified`, `docs`, `fixtures`, `other`.
* Ни один класс не выбрасывается из ledger: запись `file_changes` остаётся всегда; если
  файл не читается на уровне исходников, ставится `read_status = 'not_read'` с причиной из
  `not_read_reasons` (`generated_only`, `vendor_only`, `binary_only`, `lockfile_only`,
  `minified_only`, `docs_only`, `fixtures_only`, `empty_diff` — allowed; `upstream_unreachable`,
  `rate_limited`, `timeout`, `parse_error`, `tool_error`, `unknown` — disallowed).
* `not_read` разрешён только если ВСЕ изменённые файлы коммита входят в перечисленные
  классы и среди изменений нет нового/изменённого исходника
  (`v_commit_not_read_allowed`).
* **Dependency bumps** классифицируются отдельно (`dependency_changes`): `ecosystem`,
  `package`, `old_version`, `new_version`, `manifest_path`, `bump_subclass ∈ {manifest,
  lockfile, vendored}`, `is_crypto` (0/1), `must_read` (0/1).
  Правило: если в bump появляется/меняется крипто-зависимость (новый пакет или смена
  версии crypto-библиотеки) → `must_read = 1`, коммит обязан быть прочитан на уровне
  исходников (метаданные пакета, changelog, используемый API). Non-crypto bump без
  изменений исходников может быть `not_read` с причиной `dependency_bump_non_crypto`.
* Детерминированный приоритет обработки (SQL-функция от весов):
  источник+крипто > merge/conflict hunks > dependency bump must_read=1 > новый файл >
  generated/vendor/docs/lock; при равенстве — `repo_key`, затем `sha` (порядок в BFS/очереди
  детерминирован и воспроизводим при resume).

### P5 — README, описания, заявленные изменения
Проверять заявления форков против фактических отличий; фиксировать неподтверждённые.
(P5 — документальная сверка, отдельных API-вызовов не требует.)

### P6 — Source-level review
Читать исходники только реальных отличий, но каждое уникальное изменение — либо
просмотрено на уровне исходников, либо явно числится непрочитанным с причиной. Item —
`P6:<commit_key>` (17 в preflight), результат — `commit_reviews` (reviewed / not_read /
pending) и `patch_reviews` по каждому `patch_key`. Для каждого изменения: прочитанные
строки, контекст, вызывающие функции, проверенные тесты, статус подтверждения механизма.
Правило must-read: `v_commit_not_read_allowed` исключает из allowed-not_read любой коммит
с `must_read = 1` или источником вне разрешённых классов; такой not_read идёт в
`unclassified_or_disallowed_commits` и не входит в покрытие. `pending` не входит в
покрытие. Объединение 20 коммитов в один механизм не означает автопроверку всех 20.

### P7 — Дедупликация и сопоставление с реестром механизмов
Каждый найденный механизм: `mechanism_key` (правило P0.5), проект и форк, upstream SHA
и fork SHA, путь и строки, описание, назначение, реализация, отличие от оригинала и от
известных механизмов PQReadiness; тип отношения `duplicate` / `alternative_implementation`
/ `extension` / `new`; ограничения; лицензия; доказательства; рекомендация
ADOPT / ADAPT / INSPIRE / DUPLICATE / REJECT / NEEDS_VALIDATION.
* Совпадение по `title_norm` → существующий `mechanism_key`, новый ID не создаётся.
* Альтернативная реализация того же назначения → новая запись + `mechanism_variants`
  (`alternative_implementation`, обоснование и доказательство обязательны).
* Старые ID (`ECO-01…08`, `S2-01…15`, `S3-01…34`, `F1…F10`, `AD-01…13`) сохраняются и
  выводятся в отчёте рядом с новыми ключами; удаление/переименование запрещено.
* `mechanism_instances` привязывает к `mechanism_key` конкретные (репо, commit, path,
  lines, evidence). Неуверенное отношение — `needs_validation`, без слияния.

### P8 — Поиск новых проектов (полный seed-лист)
Отдельный реестр обнаружения с причинами для каждого кандидата: GitHub Search,
README/документация, зависимости и manifests, ссылки в исходниках, issues/discussions,
ссылки на форки. Для каждого запроса фиксируется: текст, дата, `total_count`, фактически
получено, ограничение выдачи, фильтры, причина исключения. Ограничения неполноты GitHub
Search фиксируются явно (поиск видит только публичные репозитории и индексирует не всё).
Уже известные и найденные ранее кандидаты — обязательная часть seed-реестра (дедуп по
`repo_key`; при появлении числового id — слияние `name:… → gh:<id>`):
* **Wave A** (`stage3_wave_a`, 7 репозиториев): `certeu/vigilo`, `Ashishkaus04/PQC-Sentinel`,
  `trailofbits/cryptogrep`, `jimbo111/open-quantum-secure`, `bloriner/plysec`,
  `Haoyi-Zhang/ConstantGuard`, `C2SP/wycheproof`; плюс публикация Chai
  (arXiv:2606.26933v1) в `papers`.
* **Wave B** (`stage3_wave_b`, 8): `BeyondShor/ShorSight`, `Kalmantic/kalpqc`,
  `techwithshadab/pqaudit`, `pqready/pqready` (MCP), `humoge7502/q-trust`,
  `csnp/qramm`, `PQCWorld/pqaudit`, `Hopline-AI/pqready`.
* **PQC-выборка** (`pqc_candidate`, 12): `shorstophq/shorstop`, `TorvonHQ/torvon`,
  `scoras-labs/scoras-pqc`, `cybrsoldier/quantum-check`, `ocatak/pqc-readiness-lab`,
  `olivierzol/kexcheck`, `miladsaraf/pqc-cbom-scan`, `quantumsequrity/qnsqy-cbom`,
  `jasperjumelet/KubePQC`, `kbj804/webposture`, `pqctoday-org/pqctoday-hub`,
  `husnain-ce/post-quantum-toolkit`; смежные (`pqc_adjacent`, 2):
  `BenFrohman/verified-ml-dsa-pq-audit-lean`, `sunnyarelli/Quantum-Safe-Encryption-of-DHTs`.
* **Поисковая выборка** (`search_hit`, 42 репозитория; 6 запросов в `search_queries`,
  суммарный `total_count` 513, получено 43 позиции, у 4 запросов выдача обрезана на
  10 позициях — `page_capped_at_10 = 1`).
* **Stage 6 residual** (`residual_candidate`, 16 форков): `Architect8989/ARTEX-RHODAWKAI`,
  `GiggleHacks/ARTHEHX`, `MathBorgess/OpenHack`, `Pyromind-Dynamics/software-agent-sdk`,
  `Vozec/codeql-php`, `alex-milla/ARTEX-BT`, `dqxorg/chloe-sentinel`, `linminer/ARTEX070`,
  `lyuwen/software-agent-sdk`, `mbelsis/ARTEX`, `microsoft/codeql`, `mkilijanek/ARTEX`,
  `rickqi/ARTEX`, `syrex1013/ARTEX`, `usemanusai/ARTEX-RAVERSE`, `wxcvm/ARTEX`;
  upstream (`residual_upstream`, 4): `BaaRai/ARTEX`, `OpenHands/software-agent-sdk`,
  `github/codeql`, `openhackai/OpenHack`; живые срезы `capped_live` (9), `ahead_live` (138),
  `err404_live` (37), `owner_repo` (477) переносятся в реестр как источник данных, а не
  пересобираются.
* Stage 1: `stage1_selected` (15, с закреплёнными SHA в `pinned_s2`/`pinned_s3` по 15) и
  `stage1_reserve` (10); `pinned_family` (9).
* Исключённый кандидат `joemiller/pqaudit` остаётся `excluded_candidate` (не подтверждён,
  решение от 2026-12-31); `out_of_saved_selection` (5) сохраняются с причиной.
* Обязательная дополнительная выборка (самостоятельная, не замена основной; дедуп по
  `repo_key`): ShorSight, KalPQC, techwithshadab/pqaudit, pqready (MCP),
  Q-Trust / qtrust-inspector, QRAMM, PQCWorld / pqaudit, Hopline-AI / pqready — уже
  включены в seed (Wave B/search_hit).

### P9 — Итоговая матрица и отчёт
Полная архитектурная матрица всех механизмов с сопоставлением с PQReadiness, выводы
ADOPT/ADAPT/REJECT, отчёт о покрытии и ограничениях. Все итоговые числа автоматически
сверяются с SQLite (запрос + SHA БД + run_id в приложении к каждому числу).

---

## 5. Критерии приёмки и расчёт «100%» (только из SQLite-представлений)

Ни одно утверждение о покрытии не публикуется без запроса к `registry.sqlite3`
(фиксируются SHA БД, run_id и SQL). Формулы закреплены во views `SCHEMA.sql`:

**5.1 Inventory-покрытие (`v_availability`, `v_coverage_by_upstream`):**
* `universe_nodes` = `repos` с `seed_class IN ('seed','discovered_dependency','discovered_bfs')`
  и `merged_into IS NULL`.
* `accessible_nodes` = узлы universe, у которых `v_repo_accessibility_latest.status = 'accessible'`
  (последнее наблюдение по `COALESCE(repo_key,'name:'||name_key)`; одна строка на узел).
* `inaccessible_or_unobserved_nodes` = universe без latest `accessible` (404, ошибки,
  отсутствие наблюдения) — показываются отдельно, не растворяются в знаменателе.
* `incomplete_fork_inventories` = `fork_inventory.listing_status <> 'complete'`;
  `incomplete_upstreams_unknown_count` = те же без `declared_forks_count`;
  `possibly_unenumerated_forks = Σ(declared_forks_count − forks_listed)` по неполным.
* Гейт `all_accessible_nodes_complete = 1` тогда и только тогда, когда universe > 0,
  `inaccessible_or_unobserved_nodes = 0` и `incomplete_fork_inventories = 0`.
* «100% доступных узлов» = `accessible_nodes = universe_nodes` И полные листинги форков;
  любое недоступное/неполное показывается отдельно (инвентарь-полнота ≠ review-полнота).
* `v_coverage_by_upstream` — те же commit-метрики в разбивке по upstream; сумма
  `accessible_commits` по upstream равна `v_commit_coverage.eligible_commits`.

**5.2 Source-review-покрытие:**
* `v_eligible_commits` — коммиты репозиториев с latest-статусом `accessible`.
  Недоступные узлы не удаляются молча: они видны в `v_availability`, а их коммиты в
  покрытие не входят и называются отдельно.
* `v_commit_coverage`: `eligible_commits`; `reviewed_commits`;
  `allowed_not_read_commits` (только `not_read` + разрешённая причина + попал в
  `v_commit_not_read_allowed`); `unclassified_or_disallowed_commits`;
  `pending_commits`; `commit_review_coverage = (reviewed + allowed_not_read) / eligible`;
  `commit_review_coverage_strict = reviewed / eligible`.
* `v_patch_coverage`: единица — `patch_group_id`; группа считается reviewed, только если
  просмотрены ВСЕ её вхождения (n_reviewed = occ), allowed — если все вхождения allowed
  not_read; `patch_review_coverage = (reviewed + allowed) / eligible_patch_groups`,
  `strict = reviewed / eligible_patch_groups`.
* `v_patch_occurrence_coverage`: взвешенно по каждому вхождению патча (форк × коммит ×
  diff), доля `reviewed` или `allowed not_read` от `eligible_patch_occurrences`.
* **«100% обязательного ревью»** означает: `commit_review_coverage = 1.0` И
  `patch_review_coverage = 1.0` (и для occurrences, если требуется) на конкретном SHA БД;
  при `strict < 1.0` явно перечисляются allowed-not_read группы и их причины.
  `pending` и disallowed-`not_read` всегда вычитаются из покрытия.

**5.3 Общие критерии приёмки:**
* Все исходные проекты и обнаруженные кандидаты имеют записи в реестре.
* Каждый доступный узел имеет SHA всех полученных branches и tags (`pins`/refs).
* Каждый уникальный патч прошёл source-level review либо явно числится непрочитанным с
  причиной; merge-diff-единицы и conflict-ханки учтены отдельно.
* Все ошибки, ограничения API, недоступные узлы и необъяснённые расхождения перечислены.
* Повторный запуск из checkpoint не создаёт дубликатов и не теряет результаты
  (доказано preflight; при рабочем запуске проверяется тем же `v_table_counter_deltas`).
* Ни одна из двух метрик (inventory-полнота, source-review-полнота) не подменяет другую.

---

## 6. Отдельный трек N-3 (не часть кампании; требует отдельного разрешения)

Решение оператора: закрывать N-3 на уровне контракта, типизированной классификацией.
Выполняется ТОЛЬКО после отдельного разрешения на кодовые изменения. Объём:

1. Типизированный результат классификации endpoint: `local` / `external` / `undecidable`
   (причина из `_resolve_local_targets` / `is_local_endpoint`, `pqreadiness/llm/client.py`);
   `is_local_client()` (`pqreadiness/llm/discovery.py`) остаётся bool-обёрткой для
   совместимости, сигнатуры внешних вызовов не ломаются.
2. `pqreadiness/llm/explain.py`: раздельная обработка external и undecidable; именованные
   машинные reason-коды (например `CONSENT_REQUIRED`, `ENDPOINT_UNDECIDABLE`) вместо
   сопоставления по тексту; для обоих отказов — гарантия отсутствия вызова LLM и
   rule-based fallback (source == "rule").
3. Тесты (`tests/test_llm.py`): три результата классификации; оба отказа (ровно одна
   ошибка, точное соответствие константе, ноль вызовов клиента, все источники "rule",
   fallback реально сформирован); разрешённый внешний endpoint; разрешённый локальный
   endpoint (реально вызывает клиента).
4. Sensitivity probes, включая: ошибочную классификацию undecidable как local → тест
   падает; неожиданно разрешённый внешний запрос; вызов клиента без согласия; исчезнувшая
   диагностика; неверный источник fallback. Смена формулировки сообщения при сохранении
   контракта тесты не ломает.
5. Прогон `tests/test_llm.py` и связанных тестов discovery/объяснений; diff без побочных
   изменений. Без commit/push/PR/публикации.

N-3 считается закрытым только после прохождения всех тестов и проверки совместимости
существующих вызовов. До того статусы в спецификации остаются «Открыто (частично)».
Текущее известное состояние до разрешения: `tests/test_llm.py:159-178` — строгие
assertions обоих сценариев (готово); `tests/test_llm.py:186` — подстрочная проверка
"consent" (осталась); ветка `pqreadiness/llm/explain.py:143-144` фактически недостижима,
отказ external/undecidable идёт через `explain.py:147-148`.

---

## 7. Порядок запуска (итоговая последовательность)

1. Фиксация состояния и контрольных хешей — **выполнено** (раздел 1).
2. Единый PLAN.md вне репозитория — **этот документ (v2)**.
3. Входной манифест `SHA256_INPUTS_2027-01-01.txt` + снимок `inputs/` — **выполнено**.
4. SQLite-реестр и нормализация механизмов Stage 1–6 (P0, P0.5) — **seed выполнен**
   (`seed_registry.sqlite3`, 57 механизмов, 10 семейств, 13 решений).
5. Офлайн-проверка BFS, дедупликации, крашей и resume на синтетической сети — **выполнена,
   PASS 103/103** (`PREFLIGHT_REPORT.md`; см. «Preflight»).
6. Полный сбор всех доступных fork networks (P1, P2) — **не начат**.
7. Сравнение refs, коммитов, деревьев, файлов, строк и размеров (P3, P4) — **не начат**.
8. Исследование только реальных отличий, сопоставление с механизмами (P5–P7) — **не начат**.
9. Полный поиск новых проектов и итоговая сверка покрытия (P8, P9) — **не начат**.
10. N-3 — независимо, после отдельного разрешения на кодовые изменения (раздел 6).

Ограничения и риски вынесены в `REMAINING_LIMITATIONS.md` и `CONTRACT_RISKS.md`.
Кампанию не запускать до явного разрешения оператора. Результат — воспроизводимая карта
реально отличающихся реализаций, а не «большой список форков».
