# AI-audit 2026-12: этапы 1–5 (2026-12-31)

Продолжение `AI_AUDIT_ECOSYSTEM_REVIEW.md` и `AI_AUDIT_ARCHITECTURE_DECISIONS.md` по плану из 5 этапов.
Этапы 2–4 — read-only: код и тесты основного репозитория не менялись (`HEAD` `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`), реализация AI Audit Runtime не начиналась.

## Этап 1. Восстановление evidence

7 файлов восстановлены из черновых источников `/tmp/ai-audit` детерминированными процедурами; повторная сборка дала те же байты. Размеры совпадают с листингом перед удалением (2026-12-31 19:29:54 UTC). SHA-256 оригиналов до удаления не сохранялись — побайтовая идентичность не доказана; это указано в `evidence/README.md` и в описании коммита.

| Файл | Байт | SHA-256 |
|---|---:|---|
| `advisories-artex-2026-12-31.json` (обогащён в 19:24) | 80 930 | `d44ad6e42835cd86f02b368b748843e607d32adcd1a1ec354eb941fd59a89227` |
| `advisories-other-repos-2026-12-31.json` | 82 614 | `91ecd67e7a78ff592ae1907462cd9ed8ade062da89dce0e1187f140b09daf0bc` |
| `catalog-2026-12-31.json` | 17 740 | `785573283547fd85074492105d7a8e8ed4a18fcb18303c3e6655dc5f6715373b` |
| `fork-compare-2026-12-31.json` | 360 968 | `82a14099d0558e59dec1437d5ad17ea863a82574af2d024ada69770bc11d69f9` |
| `fork-compare-ahead-2026-12-31.json` | 46 584 | `3cdaf43c51fbe4d2cc29f2c5569996cd2935554bb24595e044f63a7c59a926cd` |
| `fork-triage-2026-12-31.json` | 8 822 | `5ba02e0dc8a64d7f47582a088d544c5632e8be37fbdd18f10f773d95392debb2` |
| `head-commits-2026-12-31.json` | 2 369 | `3b677ad4ce27a496d7c7093e721a63af4a0ae49999cae994b131079cfca9df19` |

- В основном репозитории: `docs/ai-audit-2026-12/evidence/` (плюс `SHA256SUMS.txt`, `README.md`), без коммита.
- В `vladimirkiyan1256-design/pqreadiness-screenshots`, ветка `main`: коммит `5fd958728703988f3ca69325a76206efbfefcc7e` поверх `fe7cdad83c385fa60009dc6bee59194e4da3da05` (`ai-audit-2026-12/evidence/`), история не переписывалась.

## Этап 2. Четыре изменения после hidden acceptance check (read-only)

Содержимое самого hidden check в репозитории не хранится: известны только предупреждения с именами файлов. Проверены диффы относительно непосредственных родителей и соответствие контракту (`docs/architecture-contract.md` §2.7, `.mlai/CONVENTIONS.md`, спецификация).

| Файл / коммит | Дифф | Что было задокументировано до | Что изменено | Вердикт |
|---|---|---|---|---|
| `tests/test_p1c_process_isolation.py` (eb87228) | +120 / −3 | §2.7 (строки 252–253): bwrap всегда передаёт `--unshare-user --cap-drop ALL`; фильтр системных вызовов | 3 удалённые строки — строки таблицы `_SYSCALLS` и кортежа имён (добавлен `setrlimit`); существующие проверки расширены (`--unshare-user`, `--cap-drop == ALL`), добавлены тесты `setrlimit` (разрешён только resource 0 = RLIMIT_CPU) и лимита памяти | Существующие assertions не ослаблены; только расширение. Требование сохранено |
| `pqreadiness/harness.py` (eb87228, 2e0c220) | eb87228: +51 / −9; 2e0c220: +6 / −3 | §2.7 — только флаги bwrap; семантика `MAX_COMMAND_MEMORY_MB` в контракте не описана. До 2e0c220 docstring `_execute_program`: «command `memory_mb` may raise that base up to `MAX_COMMAND_MEMORY_MB`; values above ceiling are rejected by `engine.program_probe`» | eb87228: `SANDBOX_IDENTITY_OPTIONS`, allowlist `setrlimit`, валидация/clamp `memory_mb`. 2e0c220: только docstring `_execute_program` — override может только повышать base, `MAX_COMMAND_MEMORY_MB` ограничивает запрошенный override, а не эффективный лимит (при base выше cap эффективный лимит остаётся base) | 2e0c220 поведение не меняет, только формулировку; новая формулировка совпадает с кодом (`min(command.memory_mb, MAX_COMMAND_MEMORY_MB)` в harness, отказ при override > 4096 в `engine.program_probe`) и тестом. Прежняя формулировка была неточной. Расхождение с контрактом не найдено, но семантика в §2.7 не задокументирована (пробел документации) |
| `tests/test_git.py` (eb87228) | +116 / −0 | `git.py:92` `introduced_commit`: поиск в истории только от HEAD (`git log --reverse -S`, без `--all`); в контракте правило не записано | Только новые тесты (`test_introduced_commit_ignores_unrelated_branch` и др.) на HEAD-reachable семантику и cwd | Чистое добавление; существующие assertions не менялись. Требование сохранено; пробел документации в контракте |
| `tests/test_llm.py` (ed4aad4) | +81 / −0 | Политика LLM endpoint: loopback pinning, fail-closed consent, отказ на redirect (коммит ed4aad4); в `docs/*.md` слова consent/loopback не встречаются | Только новые тесты: внешний endpoint без consent отклоняется, с consent выполняется, локальный не требует consent, неопределимый fail-closed, payload маскируется даже с consent | Существующие assertions не менялись. Замечание: новая проверка `tests/test_llm.py:161` `errors == [] or all("consent" not in message ...)` слабее строгого `errors == []` — проходит при любых ошибках без слова "consent"; это новая строка, не ослабление прежней. Политика в контракте не описана (пробел документации) |

Итог этапа: ни одно из четырёх изменений не ослабляет существующие тесты и не подгоняет контракт под неизвестное ожидание hidden check; два изменения — чистые добавления, одно — расширение тестовых данных, одно — уточнение docstring под уже работающий код. Три пробела документации (семантика лимита памяти, HEAD-only история git, политика consent для LLM) — кандидаты в backlog, исправления не вносились.

Проверка: `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_p1c_process_isolation.py tests/test_git.py tests/test_llm.py` → 70 passed.

## Этап 3. Три API/license-пробела (read-only, GitHub REST API, 2026-12-31)

1. **`microsoft/agent-framework` forks.** `GET /repos/microsoft/agent-framework` → `forks_count` = `network_count` = 2 733. `GET /forks?per_page=100&page=1..3` при `sort=newest` и `sort=stargazers` → 100, 41, 0; заголовок `Link` содержит `page=2; rel="last"` (`</repositories/974445592/forks?per_page=100&page=2&...>; rel="last"`). То есть сам API объявляет последней страницу 2, и прежние 141 форк — весь список, который отдаёт `/forks`; расхождение с 2 733 — на стороне GitHub (счётчик/усечение списка), клиентская пагинация была полной. Другого способа перечислить остальные форки через REST `/forks` нет.
2. **Поиск по `nyconx`.** `GET /users/nyconx` → 404. `GET /search/issues?q=author:nyconx` → 422 Validation Failed («listed users cannot be searched ... users do not exist»). Запросы `nyconx`, `repo:BaaRai/ARTEX nyconx` → 0 результатов. Прежняя ошибка была 422 (несуществующий автор), а не лимитом поискового API (30 запросов/мин); повторить как автор-поиск невозможно. В сохранённых списках форков логин не встречается.
3. **LICENSE OpenHack на старом теге.** `GET /repos/openhackai/OpenHack/license?ref=v2.0.0` → 200, `spdx_id` = `MIT`, sha `ef44eca91520`, содержимое начинается «MIT License / Copyright (c) 2026 OpenHack». `ref=v2.1.0` и `ref=v2.1.1` (оба релизы 2026-12-18) → 200, `AGPL-3.0`, sha `be3f7b28e564`. Тега `v2.0.1` нет. Релиз `v2.0.0` — 2026-11-23. Граница перелицензирования: теги ≤ `v2.0.0` — MIT, `v2.1.x` — AGPL-3.0; оценка переиспользования должна быть по тегу, а не по репозиторию в целом.

## Этап 4. Level 3 по 60 shortlisted forks (read-only)

Выборка: 60 из 138 fork-кандидатов с `ahead_by > 0` (из 744 сравнённых форков 25 репозиториев), у которых есть хотя бы одно попадание по путям безопасности. Для всех 60 заново получены `compare` (коммиты + файлы). Ограничения API: коммиты усечены до 250 у 9 форков (SmartManoj/Kevin, ParentSquare/OpenHands, linminer/ARTEX070, mkilijanek/ARTEX, wxcvm/ARTEX, Pyromind-Dynamics/software-agent-sdk, microsoft/codeql, Vozec/codeql-php, ksecai/prowler-fast), списки файлов усечены до 300 у 22 форков.

Семейства upstream: offensive-security агенты — 33 форка (ARTEX 21, Claude-Red 4, OpenHack 3, pacu 2, agentskills 2, Decepticon 1); анализаторы/сканеры кода — 15 (codeql 5, prowler 4, semgrep 2, joern 2, osv-scanner 2); agent-рантаймы — 10 (OpenHands 5, software-agent-sdk 3, agent-framework 1, langgraph 1); OWASP — 2.

Дедупликация:
- 4 127 строк коммитов; 783 merge; 3 344 non-merge; из них 284 — dependency-bump (`build(deps…)`, `Bump …`); 3 060 прочих, 2 791 уникальное нормализованное сообщение.
- Пересечений по SHA между форками нет (4 127 уникальных SHA); содержательных повторяющихся тем коммитов между форками — 2 («revert», «fix typo», 5 строк). Буквально скопированных коммитов (по SHA или одинаковому заголовку) в выборке нет. Ограничение метода: одинаковый патч с переписанным сообщением по метаданным API не отличить.
- Найден очевидный false positive ключевого фильтра: `coki101/AsterForge` — форк `All-Hands-AI/OpenHands`, перепрофилированный в venture/trading-приложение (188 коммитов, попадания только `package-lock.json`, `runtime.mjs`); из сигнала безопасности его нужно исключить.

Группировка 3 060 не-merge/не-deps коммитов по подсистемам (первое совпадение по scope/сообщению; эвристика):

| Подсистема | Коммитов | Форков |
|---|---:|---:|
| gates / guard / scope / approval | 213 | 28 |
| detectors / rules / queries | 194 | 18 |
| evidence / findings / report | 151 | 23 |
| auth / rbac / users | 112 | 23 |
| sandbox / isolation | 83 | 15 |
| network / egress | 59 | 13 |
| prompts / skills / instructions | 45 | 21 |
| ci / build / docs / tests | 449 | 45 |
| без классификации | 1 754 | — |

Вывод: 60 форков — это не 60 независимых архитектурных решений. Треть выборки (21 из 60) — форки одного семейства ARTEX, много переименованных форков (ARTHEHX, REVENANT, BARTEX, chloe-sentinel, Cypher-Agent, AXI и др.) и один перепрофилированный форк. Независимой единицей для аудита следует считать upstream-проект и укрупнённое семейство изменений, а не отдельный форк.

## Этап 5. Архитектурные решения (без реализации)

1. **AI Audit Runtime не начинать.** Решение baseline сохраняется: работа над новым runtime откладывается до коммерческого триггера (пилот/клиент/платящий аудит).
2. **Evidence — отдельный артефакт публикации.** Восстановленные данные лежат отдельным коммитом `5fd9587`; ссылаться на них можно с оговоркой о provenance; побайтовую идентичность оригиналам не заявлять.
3. **Форки не считать независимыми голосами.** В архитектуре сигналом считается upstream-проект + семейство изменений (подсистема, патч), с дедупликацией по SHA/заголовку и ручным разбором тематических пересечений; количество форков — только сырой объём.
4. **Неполные списки API маркировать как неполные.** Для `microsoft/agent-framework` перечисление форков через REST `/forks` усечено самим GitHub (141 из 2 733, `rel="last"` = 2); в отчётах — статус «перечисление неполное», а не «полное».
5. **Лицензии — по тегу, а не по репозиторию.** У OpenHack теги ≤ `v2.0.0` — MIT, `v2.1.x` — AGPL-3.0; переиспользование оценивать на конкретном теге/коммите.
6. **Документационные пробелы этапа 2 — в backlog.** Семантика `MAX_COMMAND_MEMORY_MB` (harness/engine), HEAD-only история в `introduced_commit`, политика consent для LLM endpoint не описаны в `docs/architecture-contract.md`; исправления не вносились, к ним вернуться при следующем шаге реализации.
7. **Шорт-лист форков — ужесточить фильтр.** Исключать перепрофилированные форки и попадания только по lock-файлам/CI (кейс `coki101/AsterForge`).
