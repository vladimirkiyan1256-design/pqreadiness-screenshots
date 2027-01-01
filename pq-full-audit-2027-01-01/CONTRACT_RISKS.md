# CONTRACT_RISKS.md — риски контракта схемы и пайплайна, меры и остаточный риск

Дата: 2027-01-01. Схема: `SCHEMA.sql`, SHA-256
`e0aeaadfa0968195647c31b7275ebc8f2568da768ca3a1a0ac1257eebee0c4f8`.
Доказательная база механики: `preflight.py` (SHA-256
`1bef7ad022360e055d0992f295dec396d23e251fa23d022f36f1c194252d6b40`) и
`PREFLIGHT_REPORT.md` (SHA-256
`8cad8db269c69052005257eb0f1a61cecf3216be1edd76e72999e37256fb2e32`), 103/103 PASS.

## 1. Переименования и слияния во время кампании

* **Правило.** `repos.canonical_full_name` меняется только по ответу `/repos`
  (authoritative). Листинг форков и обращение по алиасу добавляют строку
  `repo_names(kind='alias')` и не переименовывают canonical. `merged_into` — только для
  слияния `name:…` плейсхолдера с `gh:<id>` (решение по id из API-ответа), с записью в
  `repo_merges(matched_on, evidence, run_id)`. Слияние двух `gh:<id>` запрещено правилом
  и не встречается в коде.
* **Риск.** Слияние плейсхолдера устанавливает `merged_into`, после чего узел исключается
  из всех знаменателей (`v_availability`, `v_coverage_by_upstream`). Если слияние
  произошло после того, как по старому имени уже созданы `batch_items`/`accessibility`,
  эти строки остаются в БД (append-only) и учитываются в `v_table_counter_deltas`, но не
  в покрытии. При ложном слиянии (переиспользованное имя + совпавший id быть не может,
  но ошибка в evidence возможна) узел «исчезнет» из знаменателя.
* **Мера.** Preflight проверяет: одно слияние, canonical не переименовывается листингом,
  плейсхолдер исключён из `v_availability` (universe 14, а не 15), переименование
  `gh:102 → bob/f2-renamed` даёт 1 `fork_meta`-наблюдение. Для рабочего запуска: перед
  отчётом — сверка числа `merged_into IS NOT NULL` строк и их evidence.
* **Остаточный риск.** Перенос имени между разными репозиториями GitHub без id в старых
  данных может временно связать запись не с тем `gh:<id>`; лечится только проверкой
  evidence вручную (метка `needs_validation`).

## 2. Ключи элементов и повторный запуск фаз

* `batch_items` имеет первичный ключ `(campaign_id, phase, item_key)`, `checkpoints` —
  `UNIQUE(campaign_id, phase, batch_no)`. Колонка `batch_items.run_id` фиксирует запуск,
  который завершил item (заполняется при вставке `done`), поэтому распределение по
  `(run_id, phase)` проверяемо: run1 `P1` 15, `P2` 3; run2 `P1_refresh` 14, `P2` 9, `P3` 3;
  run3 `P3` 9, `P6` 17. `P2`/`P3`/`P6` — один item на репозиторий/коммит
  за кампанию; `P1_refresh` повторно пробует все узлы (`gh:…` + name-only) на каждом
  refresh-запуске.
* **Риск 1 (новые коммиты после review).** Если head форка сдвинулся после P3/P6, новые
  коммиты получают новые `commit_key` (`repo@sha`) и новые items; старые остаются
  reviewed. Отчёт должен быть привязан к срезу (`observed_utc`/`run_id`), иначе он
  смешивает состояния разных дат.
* **Риск 2 (переименование после done).** Items уже выполненного репозитория хранятся с
  ключами по `repo_key` (`gh:<id>`), а не по имени, поэтому переименование ключи не ломает;
  `P1`/`P1_refresh` собирают имена из `repos.canonical_full_name` на старте фазы, поэтому
  переименование в середине запуска обработается следующим refresh-запуском.
* **Мера.** Preflight: 3 запуска, два краша, resume; `batch_items` 70, `checkpoints` 36,
  дубликатов строк нет; распределение `batch_items` по `(run_id, phase)` проверяется
  отдельно (`batch_items_per_run_phase`); `P1_refresh` = 14 (алиас `alice/f1-new` не ставится в очередь
  повторно, потому что уже есть в `repo_names`). **Остаточный риск:** смена
  `item_key`-схемы между версиями кода несовместима с уже заполненной БД — миграция
  должна вводить новые версии items, не переиспользуя старые ключи.

## 3. Надёжность `patch_id_stable` и merge-коммиты

* `patch_id` считается `git patch-id --stable` только для однопроходных diff (обычный,
  root); для merge (`parents > 1`) все 4 единицы (`first_parent`, `vs_parent` × N,
  `combined`) получают `patch_id_stable = 0` и `patch_group_id = 'key:' || patch_key`, то
  есть каждая — своя группа. Это намеренно: combined diff merge-коммита нестабилен и может
  быть пустым.
* **Риск.** `patch_groups` завышает число групп для merge-коммитов (20 единиц → 19 групп в
  preflight, из них 4 — merge-единицы); покрытие считается по группам, поэтому «100% по
  группам» строже, чем «по уникальным текстам» — это осознанный консерватизм.
* **Риск 2.** `git patch-id --stable` зависит от контекста и нормализации; одинаковый
  патч с разным контекстом даст разные id (группы не склеятся — недоучёт дублей), а два
  разных изменения с совпавшим patch-id крайне маловероятны (SHA-1 patch-id).
* **Мера.** Preflight проверяет разложение merge: 4 патча, `patch_group_members` 20, группы
  19; `conflict_hunks` = 1 и правило must-read для коммита с ним. **Остаточный риск:**
  эвристика `conflict_hunks` по combined diff может пропустить разрешение конфликта,
  совпавшее с одним из родителей; дополнительные кандидаты выявляются только в P6.

## 4. Дедупликация механизмов по `title_norm`

* Ключ `mechanism_key = 'mk:' || first16hex(sha256(title_norm))`, `title_norm` UNIQUE.
  Совпадение по ключу → новый ID запрещён, используется существующий; похожий, но другой
  механизм → новая запись + `mechanism_variants(relation)`; неоднозначное → `needs_validation`.
* **Риск.** Нормализация заголовка может склеить разные механизмы с одинаковым названием
  (например, несколько «sandbox») или не склеить один механизм с разными названиями
  («sandbox» vs «container isolation»). Первое — ложный дубль, второе — лишняя запись;
  оба лечатся только ревью, а не схемой.
* **Мера.** Старые ID сохраняются в `mechanism_legacy_ids`; `mechanism_variants` хранит
  обоснование и доказательство; сравнение установлено на 57 механизмах seed (8 ECO + 49
  матрицы). **Остаточный риск:** автоматическое сопоставление — только подсказка;
  финальное решение за `needs_validation` → человек/отдельный проход.

## 5. Счётчики, batch_log и один писатель

* `table_counters` снимается на `phase_start`, `before_batch`, `after_batch`, `phase_end`.
  Preflight выявил и исправил порядок: `checkpoint` вставляется ДО снятия `after_batch`,
  иначе `rows_added` не учитывает строку checkpoint и она всплывает как «не вошедшая в
  batch_log». Дельты считаются по `v_table_counter_deltas` (join по `run_id`) и
  сверяются с `batch_log.jsonl`; сумма phase_start→phase_end минус закрытые батчи равна
  строкам упавшего батча.
* **Риск.** `batch_log.jsonl` — один файл на кампанию, дописываемый одним воркером.
  Параллельные воркеры дадут перемешанные записи и сломают сверку (маркер краша
  привязан к процессу). Потеря файла/log при краше после COMMIT, но до append_log
  обнаружится как расхождение «итог по таблицам ≠ phase-дельты + журнал» и будет
  трактоваться как остановка.
* **Риск 2.** Строки `before_batch` от упавшего запуска остаются навсегда (append-only);
  представление дельт использует только пары before+after, поэтому осиротевшие
  `before_batch` безвредны, но их число растёт с числом крашей.
* **Мера.** Preflight: `unlogged_crashed_rows` run1 `{raw_responses:1, batch_items:1}`,
  run2 `{raw_responses:3, batch_items:1, commits:1, patches:1, patch_groups:1,
  patch_group_members:1, file_changes:1}`, итоговые счётчики совпадают с ручным расчётом.
  **Остаточный риск:** два одновременных запуска на одну БД (SQLite WAL допускает одного
  писателя, второй получит `database is locked`); правило — один воркер на кампанию.

## 6. Защита от изменённого рабочего дерева и входов

* `runs.worktree_status_entries` имеет CHECK на значение 31 (текущий снимок: 2 изменённых
  + 29 untracked). `input_manifest` и `observations`, `raw_responses`,
  `repo_accessibility` — append-only триггеры (UPDATE/DELETE запрещены).
* **Риск.** Если оператор изменит рабочее дерево (закоммитит, добавит/удалит файл),
  число записей `git status --porcelain` изменится и вставка `runs` упадёт по CHECK —
  это намеренный fail-closed. Нельзя «чинить» это снятием CHECK: сначала новая фиксация
  состояния и отдельное разрешение.
* **Риск 2.** `/tmp/ai-audit` и `/tmp/stage6` — изменяемые каталоги вне репозитория;
  их хеши входят в `SHA256_INPUTS_2027-01-01.txt`, и сверка манифеста перед каждой фазой
  остановит кампанию при расхождении. Правки туда также запрещены.
* **Мера.** Preflight проверяет CHECK на 31 (отказ при 30) и триггеры append-only для
  `observations`/`raw_responses`/`repo_accessibility`/`input_manifest` (негативные тесты).
  **Остаточный риск:** манифест проверяет только перечисленные 1037 файлов; новые файлы
  в этих каталогах он не заметит (их нужно явно исключать правилом сканирования).

## 7. Знаменатели и «100%»

* `merged_into IS NOT NULL` исключается из всех знаменателей; `v_repo_accessibility_latest`
  партиционируется по `COALESCE(repo_key,'name:'||name_key)`, поэтому переименование не
  создаёт дубля узла в join'ах.
* **Риск.** Покрытие считается только по `accessible`-узлам (`v_eligible_commits`), а
  недоступные узлы видны лишь в `v_availability`; при цитировании «100% коммитов» без
  оговорки создаётся ложное впечатление, что проверена вся сеть. Правило: всегда рядом
  `universe_nodes`, `inaccessible_or_unobserved_nodes`, `incomplete_fork_inventories`.
* **Мера.** Preflight сверяет формулы с ручным расчётом; в плане (раздел 5) закреплено,
  что все числа сопровождаются SQL-запросом, SHA БД и `run_id`. **Остаточный риск:**
  итоговая матрица P9 может показать 100% review на доступных узлах при 0% на недоступных —
  это должно читаться как неполный охват, а не закрытие аудита.

## 8. Замечания W-1…W-4 после неудачных hidden checks (проверка подмены поведения)

Проверено по фактическому рабочему дереву и истории Git (без изменений кода и тестов;
`HEAD` `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`, коммит W-1…W-3 — `eb87228`
`Harden sandbox identity and git provenance` от 2026-12-28; W-4 — незакоммиченный
diff `tests/test_llm.py` на 30 строк). Вопрос: не заменили ли правки тестов и
документации реальное требуемое поведение под ожидания hidden-проверки.

* **W-1 (`tests/test_p1c_process_isolation.py`, +120/−3).** Удалённые 3 строки — элементы
  syscall-таблицы (`"seccomp"`/`"prlimit64"` в двух строках архитектур и строка-перечень),
  ни одна существующая `assert`-проверка не удалена; добавленные проверки строже:
  `setrlimit` разрешён только для `RLIMIT_CPU` (resource 0), остальные ресурсы
  (1, 4, 6, 7, 9) — `_DENY` в обоих фильтрах (strict и lax), `prlimit64` — то же;
  добавлены тесты fail-closed для отсутствующей архитектуры и сверки номеров syscall с
  заголовками ядра (`tests/test_p1c_process_isolation.py:364-392`).
  *Риск/остаток:* гарантии ядра (seccomp/bwrap) подтверждаются только там, где реально
  запускается `tests/test_p1c_real_bwrap.py`; на хостах без bwrap это «design verified»,
  а не «kernel verified». Подмены поведения под скрытую проверку не видно.
* **W-2 (docstring `pqreadiness/harness.py`).** Изменение только документационное;
  формула в коде `mem = max(base_mem, min(command["memory_mb"],
  MAX_COMMAND_MEMORY_MB))` (`pqreadiness/harness.py:2602-2605`), значение передаётся
  как `PQR_LIMIT_MEM` (строка 2613) и применяется как `RLIMIT_AS`
  (`pqreadiness/harness.py:816`, `1719`). Новый текст (строки 2504-2507) прямо говорит:
  `MAX_COMMAND_MEMORY_MB` ограничивает только запрошенное переопределение, а не
  эффективный лимит; при `base_mem > 4096` лимит остаётся на базе. Утверждение
  «4096 — безусловный предел памяти» было бы неверным и не используется; запись в
  `.mlai/CONVENTIONS.md` это тоже оговаривает. Подмены не видно.
* **W-3 (`tests/test_git.py`, +116/−0).** Только добавления, удалённых строк 0; пять
  новых тестов атрибуции Git (`introduced_commit`, история только от HEAD, scan-base).
  Существующие тестовые контракты не изменены. Подмены не видно.
* **W-4 (`tests/test_llm.py`, рабочий diff +20/−10 по файлу).** Две прежние слабые
  проверки заменены строгими: `test_external_endpoint_runs_with_consent` и
  `test_local_endpoint_needs_no_consent` теперь проверяют `len(client.calls) == 1`,
  один `item` с `source` `llm:external-1` / `llm:local-1`, текст ответа и `errors == []`
  (`tests/test_llm.py:159-178`); отказ без согласия проверяется как `calls == []`,
  все источники `rule`, ровно одна ошибка с флагом `--llm-allow-external`
  (`tests/test_llm.py:150-156`). Тесты стали строже, а не слабее.

**Выявленное противоречие (открыто, не исправлялось — нет разрешения менять код,
тесты или `.mlai/CONVENTIONS.md`):**
* В незакоммиченном `.mlai/CONVENTIONS.md` (новый абзац «Sandbox memory limit and
  real-bwrap acceptance») написано: «No substring check on the word "consent"
  remains; do not reintroduce error-text greps as consent evidence».
  Фактически в `tests/test_llm.py:186` в `test_undecidable_endpoint_fails_closed`
  осталась подстрочная проверка `assert any("consent" in message for message in errors)`.
* Оценка: это не ослабление поведения под hidden-check, а **преждевременное
  документальное заявление о закрытии**: два consent-теста W-4 действительно исправлены,
  но третий (undecidable endpoint) сохраняет текстовый grep. Статус в
  `AI_AUDIT_RUNTIME_ARCHITECTURE_SPEC.md` — «Открыто (частично)» — соответствует коду;
  запись в `CONVENTIONS.md` требует отдельного узкого исправления (или закрытия N-3
  по контракту из раздела 6 плана) после явного разрешения.
* **Остаточный риск:** любые будущие отчёты, ссылающиеся на строку «No substring check …
  remains», должны сначала перепроверить файл; пока она противоречит
  `tests/test_llm.py:186`.

### 8.1. Допроверка W-1…W-4 по текущему дереву (2027-01-01, только чтение + pytest)

* **W-1 — подтверждено, правка усиливает контракт.** Полный дифф `git show eb87228 --
  tests/test_p1c_process_isolation.py`: −3/+5 в районе таблицы — строки
  `... "seccomp": 317, "prlimit64": 302,` (x86_64) и aarch64-аналог не удалены, а
  заменены вариантами с добавленным `"setrlimit": 160` / `"setrlimit": 164`
  (`tests/test_p1c_process_isolation.py:25`, `:30`); строка-перечень заменена вариантом
  с `"setrlimit"` (`:394-396`). Ни одного `assert` не удалено; добавлены только строгие
  проверки: `setrlimit` — `_ALLOW` лишь для resource 0, `_DENY` для 1, 4, 6, 7, 9 в
  обоих фильтрах (`:365-370`); fail-closed при отсутствующей архитектуре
  (`test_setrlimit_missing_architecture_entry_fails_closed`, `:373-378`);
  `test_syscall_numbers_match_kernel_headers` сверяет закреплённые номера с заголовками
  ядра (`:389-407`). Ручная сверка с заголовками: x86_64 `__NR_seccomp 317`
  (`unistd_64.h:321`), `__NR_prlimit64 302` (`:306`), `__NR_setrlimit 160` (`:164`);
  aarch64 `__NR_seccomp 277` (`asm-generic/unistd.h:743`), `__NR_prlimit64 261`
  (`:709`), `__NR_setrlimit 164` (`:497`). Тест исполняет продакшн-источник
  `harness._SECCOMP_SOURCE` (`_load_seccomp_scope`, `:141-143`; таблица
  `SECCOMP_SYSCALL` — `pqreadiness/harness.py:167`, использование `:309`).
* **W-2 — подтверждено, docstring-only.** Полный дифф `git show 2e0c220 --
  pqreadiness/harness.py` содержит только правку docstring `_execute_program`
  (`pqreadiness/harness.py:2505`); код не менялся: `mem = max(base_mem,
  min(command["memory_mb"], MAX_COMMAND_MEMORY_MB))` (`:2602-2605`),
  `MAX_COMMAND_MEMORY_MB = 4096` (`:67`), передача `PQR_LIMIT_MEM` (`:2613`),
  применение как `RLIMIT_AS` (`:1719`).
* **W-3 — подтверждено, только добавления.** В `eb87228` для `tests/test_git.py`
  удалённых строк 0 (+116/−0); незакоммиченных правок файла нет. В текущем дереве 10
  тестов Git-атрибуции (`tests/test_git.py:43-227`):
  `test_repo_root_and_tracked_files`, `test_not_a_repo`,
  `test_introduced_commit_finds_first_occurrence`, `test_head_and_history_report`,
  `test_history_report_caches_and_tolerates_unknown`,
  `test_introduced_commit_ignores_unrelated_branch`,
  `test_history_report_resolves_relative_to_repo_root`,
  `test_history_report_skips_locations_outside_repo`,
  `test_history_report_and_cli_resolve_subdir_scan_locations`,
  `test_history_report_cli_resolves_multiple_targets`. Существующие контракты не
  изменялись.
* **W-4 — подтверждено** (основной пункт выше); строгие проверки соответствуют
  контракту `pqreadiness/llm/discovery.py:467-469` и `pqreadiness/llm/explain.py:133`;
  противоречие с `.mlai/CONVENTIONS.md` (`tests/test_llm.py:186`) остаётся открытым,
  N-3 — «Открыто (частично)».
* **Прогон на текущем дереве:** `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest
  -q -p no:cacheprovider tests/test_llm.py tests/test_git.py
  tests/test_p1c_process_isolation.py` — **70 passed, rc 0**; состояние репозитория
  после прогона прежнее: `HEAD` `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`,
  `git diff --stat` — только `.mlai/CONVENTIONS.md` (+5) и `tests/test_llm.py`
  (+20/−10), 31 запись `git status --porcelain`.
* **Итог по всем четырём пунктам «Worth checking»: подмены документированного
  поведения под hidden-check не обнаружено** — W-2 документационный, W-3 только
  добавления, W-1 и W-4 усиливают проверки.
