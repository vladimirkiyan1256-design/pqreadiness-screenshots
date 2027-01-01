# UNIFIED_ARCHITECTURE_MATRIX — Stage 4

Дата исследования: **2027-01-01 UTC**. Код PQReadiness прочитан на `HEAD d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`.
Статус: **Stage 4 завершён локально (untracked); Stage 5 не начат.**

Входные документы (зафиксированы и не изменялись в этом этапе):

| Документ | Строк | Байт | SHA-256 |
|---|---:|---:|---|
| `FORK_RANKING_AND_SELECTION.md` (Stage 1) | 363 | 62 565 | `ceaccc9dfc4e61d2a8c359523d03088a1fd8a5022ae20116ea43871c6c9ac23e` |
| `FORK_ARCHITECTURE_REVIEWS.md` (Stage 2) | 650 | 101 573 | `7b8db1f34f421038237cb0faa39bfab4182d79b7a7db7dfc27e4e1f12a748944` |
| `SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md` (Stage 3) | 776 | 123 185 | `a217a2c52e869564ef30aa1a05ff6daa318e3ea189872417447c8900af47a35d` |

Этот документ — только вход для Stage 5 (Integration Plan). Он не является планом разработки
и не превращает механизмы в задачи: задачи, очерёдность и условия запуска — предмет Stage 5,
который ждёт отдельного разрешения.

## 0. Границы и метод

### 0.1 Что делалось и чего не делалось

- Читались: Stage 1–3 (перечислены выше), код PQReadiness на `HEAD d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`,
  `docs/ai-audit-2026-12/AI_AUDIT_RUNTIME_ARCHITECTURE_SPEC.md`, `AI_AUDIT_ARCHITECTURE_DECISIONS.md`.
- **Не запускалось** ничего из стороннего кода (все 31 проект Stage 2/3 — только чтение уже
  зафиксированных результатов и собственного репозитория). Тесты PQReadiness в этом этапе
  не перезапускались: код PQReadiness не менялся.
- **Не изменялись** существующие файлы, не создавалось ничего, кроме этого документа;
  Git-операций (атомарных коммитов, веток, push, публикаций) не было.

### 0.2 Уровни доказательности

| Обозначение | Значение |
|---|---|
| `source-level verified` (pinned SHA) | Механизм подтверждён чтением исходников проекта на его pinned SHA в Stage 2/3; кода проекта не запускалось. |
| `static-read (HEAD d84d3dc)` | Классификация состояния PQReadiness сделана чтением кода PQReadiness на текущем `HEAD`; ссылки `path:line` — на этом коммите. |
| `not-run` | Поведение в рантайме не проверялось; это не утверждение о его отсутствии. |

Правила интерпретации, зафиксированные ранее и перенесённые сюда:

1. `source-level verified` **не равно** runtime verified: ни один механизм не проверялся динамически
   ни в проекте-источнике, ни в PQReadiness.
2. Форки одной архитектурной линии **не считаются независимыми подтверждениями** (ARTEX-семейство
   F1–F4 и производные — одна линия; qramm/CSNP и др. — по таблицам Stage 1/2/3).
3. AD-13 и вопрос прямого использования AGPL/EUPL-кода остаются **отдельным лицензионным решением**
   и здесь не принимаются.

### 0.3 Шкала классификации

| Класс | Значение |
|---|---|
| **РЕАЛИЗОВАНО** | В PQReadiness уже есть функциональный эквивалент (или более сильная защита); переносить нечего. |
| **ДУБЛИРУЕТ** | Механизм полностью совпадает с уже существующей возможностью PQReadiness (или дублирует другой механизм из кандидатов); новой работы не требует. |
| **ЧАСТИЧНО** | Часть поведения уже есть, часть отсутствует; в «Факт» указано, что именно есть и чего нет. |
| **ОТСУТСТВУЕТ** | Поведения нет; в разделе 3.3 указана подтверждённая ценность, место размещения, что переиспользовать и как проверить. |
| **НЕСОВМЕСТИМО / РИСКОВАННО** | Противоречит зафиксированной архитектуре (AD-01/AD-02/B8, статический детерминированный контур) или риск/недоказанность перевешивают ценность. |

Отдельные флаги (не классы):

- **ДИН** — для получения ценности нужна динамическая проверка (исполнение кода цели, активная
  сеть/браузер, применение правок); без динамического режима механизм не проверить.
- **AD-13** — прямое копирование/адаптация кода требует отдельного лицензионного решения
  (AGPL-3.0 у Stage 2; EUPL-1.2 у A1). «Нет» у MIT/Apache-2.0 не отменяет требования атрибуции
  и ограничений AD-01/B8 на новые runtime-зависимости.

### 0.4 Что именно сравнивалось

Проверялось фактическое состояние PQReadiness по коду, а не по декларациям: `scope.py`, `policy.py`,
`profiles.py`, `rulepack.py`, `report.py`, `reporting.py`, `freshness.py`, `verify.py`,
`verification/evidence.py`, `verification/engine.py`, `harness.py`, `agents/*`, `llm/*`,
`research/*`, `detect/*`, `xmodule/*`, `finding.py`, `identity.py`, `correlation.py`, `redact.py`,
`changes.py`, `waivers.py`, `memory.py`, `store.py`, `snapshot.py`, `planning.py`, `deps.py`,
`collect.py`, `external.py`, `benchmark.py`, `registry.py`, `cli.py`.

## 1. Сводка

| Класс | Кол-во | ID |
|---|---:|---|
| РЕАЛИЗОВАНО | 4 | S3-04, S3-19, S3-21, S3-23 |
| ДУБЛИРУЕТ | 2 | S3-17, S3-33 |
| ЧАСТИЧНО | 27 | S2-01, S2-02, S2-03, S2-04, S2-05, S2-06, S2-09, S2-10, S2-11, S2-12, S2-14; S3-01, S3-02, S3-03, S3-05, S3-07, S3-08, S3-09, S3-10, S3-11, S3-13, S3-20, S3-22, S3-24, S3-26, S3-29, S3-30 |
| ОТСУТСТВУЕТ | 13 | S2-07, S2-13; S3-06, S3-12, S3-14, S3-15, S3-16, S3-18, S3-25, S3-27, S3-28, S3-31, S3-32 |
| НЕСОВМЕСТИМО / РИСКОВАННО | 3 | S2-08, S2-15, S3-34 |
| **Итого** | **49** | 15 механизмов Stage 2 + 34 механизма Stage 3 |

Флаги: **ДИН** — 13 механизмов; **AD-13 / копилефт-решение** — 15 механизмов (10 AGPL из Stage 2
+ 5 из A1 EUPL-1.2: S3-01, S3-02, S3-03, S3-05, S3-06). Все 49 наблюдений: происхождение `source-level verified` на pinned SHA,
состояние PQReadiness — `static-read (HEAD d84d3dc)`; runtime `not-run`.

## 2. Единая матрица (49 механизмов)

Формат колонок: **Класс** — по §0.3; **Факт в PQReadiness** — что есть и чего нет (ссылки на
`HEAD d84d3dc`); **Связи** — дублирование с существующим механизмом PQReadiness или другим ID;
**ДИН** — нужна динамическая проверка; **AD-13** — нужно лицензионное решение. Полные pinned SHA —
в Приложении A.

### 2.1 Stage 2 — 15 Selected

| ID | Механизм | Происхождение (pinned SHA) | Док-во | Класс | Факт в PQReadiness (HEAD d84d3dc) | Связи | ДИН | AD-13 |
|---|---|---|---|---|---|---|---|---|
| S2-01 | Контракт области с одобрением оператора + evidence pack с хеш-цепочкой | S2 #1 `HackingByJT/ARTEX` @ `3dddf15d32f1` | source-level verified; static-read | ЧАСТИЧНО | Есть: декларативная область комплаенса `scope.py:1-12,33-45,77-103`; хеш-цепочка аудита `research/gate.py:82-102` + внешний якорь `:46-72`; подписанные аттестации проб `verification/evidence.py:3-4`. Нет: одобрения оператора как отдельного гейта перед действиями и экспортируемого evidence pack с цепочкой по всему прогону | S3-05, S3-04 | да | да (AGPL-3.0) |
| S2-02 | Fail-closed Lstat/owner/mode для каталогов | S2 #2 `Architect8989/ARTEX-RHODAWKAI` @ `a647d39a6bb2` | source-level verified; static-read | ЧАСТИЧНО | Есть: проверки symlink/регулярности для исполняемого (`harness.py:1888`, `2003-2007`, `2040-2043`, `2078-2081`), bwrap read-only корень, отказ при недоступности bwrap (`harness.py:1236-1244`). Нет: `lstat` + владелец/права каталогов (`st_uid`/`st_mode`/world-writable), порядка chmod-before-chown и диагностики «ждать здоровье» | S2-14, S3-04 | да | да (AGPL-3.0) |
| S2-03 | Egress policy fail-closed + nftables | S2 #7 `lyuwen/software-agent-sdk` @ `123eafa63069` | source-level verified; static-read | ЧАСТИЧНО | Есть: динамические пробы идут без сети (`harness.py:1220-1221`, `1422`); фильтр адресов `research/connectors.py:33-55`; классификация LLM-endpoint с отказом по умолчанию `llm/client.py:82-126`. Нет: egress-политики как allowlist по хостам/портам и nftables-контура; в статическом скане сети нет | S3-24, S2-01 | да | нет (MIT) |
| S2-04 | Привязка цитаты к перечитанному доказательству + декодирование Content-Encoding | S2 #4 `barrier-networks/BARTEX` @ `553ec8466845` | source-level verified; static-read | ЧАСТИЧНО | Есть: перечитка цитаты в `verification/engine.py:404-431` (`_static_evidence`, «исполнения не было»), HMAC-происхождение и `observations_trusted` в `verification/evidence.py:397-441,669-725`. Нет: сквозной привязки цитаты LLM-гипотезы к перечитанному фрагменту как отдельного протокола; декодирования `Content-Encoding` при сетевом сборе (`collect.py:35`, gzip только локального датасета `collect.py:268`) | S3-26, S2-06 | нет | да (AGPL-3.0) |
| S2-05 | Live subagent progress + sequential delegation commit | S2 #5 `ZME7777777/software-agent-sdk` @ `7cdbd9e80fdc` | source-level verified; static-read | ЧАСТИЧНО | Есть: последовательная цепочка агентов с трассой `agents/orchestrator.py:24,43,57`, запись `trace.json` (`:117-120`), фиксированные роли `agents/stages.py`. Нет: субагентов/делегирования (`child_task_id`), живого прогресса, обработки `CancelledError` и commit-фазы делегированного шага | S2-11, S2-12 | нет | нет (MIT) |
| S2-06 | Состязательный disprover (3 вердикта, выключен по умолчанию) | S2 #3 `24jov/RedHarness` @ `1a6dcfc96e88` | source-level verified; static-read | ЧАСТИЧНО | Есть: `CriticAgent` (`agents/stages.py:101-117`) проверяет полноту/серьёзность/дубли и сигналит без мутации (`orchestrator.py:75`), статусы проверки `verify.py:23-26`. Нет: состязательной попытки опровержения гипотезы с тремя вердиктами и отдельного выключенного по умолчанию контура | S3-02 | нет | да (AGPL-3.0) |
| S2-07 | TypeFlow-барьер числовых DB-колонок в PHP | S2 #6 `Vozec/codeql-php` @ `448ec77f9d52` | source-level verified; static-read | ОТСУТСТВУЕТ | PHP есть только как pattern-only язык без scope/типов/call graph (`detect/ast_frontends.py:135-145`), шаблоны `detect/patterns.py:663-668`; TypeFlow-барьера и AST-фронта PHP нет. Фоновый приоритет Stage 2 (вне ядра) | — | нет | нет (MIT) |
| S2-08 | Изоляция login-браузера, извлечение auth-заголовков, guardrails команд | S2 #8 `MathBorgess/OpenHack` @ `dc42327b3e05` | source-level verified; static-read | НЕСОВМЕСТИМО / РИСКОВАННО | Браузерной автоматизации и login-сценариев в PQReadiness нет; продукт — статический детерминированный сканер с ограниченным dynamic-режимом проб (`xmodule/modes.py:12-17`), без браузерного контура. Требует отдельного динамического веб-модуля и политики авторизации | — | да | да (AGPL-3.0) |
| S2-09 | Governor gate над правками, anti-fabrication bench, hash-chain capsule/receipt, pinpack | S2 #9 `Insider77Circle/REVENANT` @ `0891decbb655` | source-level verified; static-read | ЧАСТИЧНО | Есть: human review gate с хеш-цепочкой `research/gate.py:1-11,46-102`; обязательный контекст публикации бенчмарка `benchmark.py:3-4,223-229`; идентичность набора правил `rulepack.py:79-86`. Нет: governor-гейта над правками (AI-audit runtime не реализован), ledger получателей/капсул и pinpack | S3-07, S2-13 | нет | да (AGPL-3.0) |
| S2-10 | Coverage ledger + fact schema + fingerprint + иерархический бюджет | S2 #10 `alex-milla/ARTEX-BT` @ `4cb5b8127dc5` | source-level verified; static-read | ЧАСТИЧНО | Есть: реестр охвата/свежести и пропусков `freshness.py:44-120` + раздел отчёта `report.py:495`; fingerprint находки `identity.py:34-54`; граф фактов `memory.py:1-8,37`; бюджеты LLM `llm/discovery.py:133,223,345-364`. Нет: единого ledger «что процитировано/проверено», строгой схемы фактов и иерархического бюджета между агентами | S3-17, S2-11, S2-13 | нет | да (AGPL-3.0) |
| S2-11 | Terminal reasons + подсказки, бюджеты прогона/инструментов, network-access tool | S2 #11 `wxcvm/ARTEX` @ `e2f197e852f6` | source-level verified; static-read | ЧАСТИЧНО | Есть: бюджеты вызовов/попыток/токенов/стоимости `llm/discovery.py:133,345-364`; статусы ошибок прогона `llm/pipeline.py:153-159`; трасса `agents/orchestrator.py:117-120`. Нет: единой сводки terminal reasons с подсказками, политики инструментов и network-access tool, chainskel-verifier | S2-05, S2-12 | да | да (AGPL-3.0) |
| S2-12 | Проекция контекста, `$ref`-дедупликация, cache-prefix split, единая точка сессии | S2 #12 `mkilijanek/ARTEX` @ `5f114ad4aa30` | source-level verified; static-read | ЧАСТИЧНО | Есть: ограниченный контекст с приоритетным отбрасыванием секций (`llm/context.py:1-12,156`), запрет выхода за корень проекта (`:169`), маскирование секретов в контексте. Нет: `$ref`-дедупликации блоков, разделения cache-prefix, единой фабрики сессии | S2-05, S2-11 | нет | да (AGPL-3.0) |
| S2-13 | Фоновая компакция, corpus advisor (closed list), checkpoint/resume | S2 #13 `linminer/ARTEX070` @ `644633240d6b` | source-level verified; static-read | ОТСУТСТВУЕТ | Нет компакции контекста, advisor'а по корпусу с закрытым списком и чекпоинтов/резюме прогона; корпусные хелперы `corpus.py` — только регулярки/структура. Цепочка агентов детерминированная, без состояния восстанавливаемости | S2-10, S3-06 | нет | да (AGPL-3.0) |
| S2-14 | Workspace-sandbox с RLIMIT_AS/nproc, regex-политика запретов, реестр субагентов | S2 #14 `Pyromind-Dynamics/software-agent-sdk` @ `14627a232e89` | source-level verified; static-read | ЧАСТИЧНО | Есть: лимиты `RLIMIT_AS/NPROC` и др. `harness.py:1719-1721`, значения `PQR_LIMIT_NPROC=64` (`:1402,2614`), seccomp (`:191`), private namespaces и read-only корень (`:1220-1221`), отказ при недоступности bwrap (`:1236-1244`). Нет: regex-политики запретов (модель — allow-by-construction через bwrap) и реестра субагентов (субагентов нет) | S2-02, S3-04 | да | нет (MIT) |
| S2-15 | Kubernetes runtime, pydantic-конфиг, remote runtime server | S2 #15 `SmartManoj/Kevin` @ `8d543adf107a` | source-level verified; static-read | НЕСОВМЕСТИМО / РИСКОВАННО | Противоречит AD-01/B8 (никаких новых runtime-зависимостей; pydantic/k8s не в stdlib, `pyproject.toml` — без зависимостей) и выбранной архитектуре без remote runtime; pinned-коммит старый. Подтверждённой ценности для ядра нет | S2-14 | нет | нет (MIT) |


### 2.2 Stage 3 — 34 механизма (Wave A + Wave B)

| ID | Механизм | Происхождение (pinned SHA) | Док-во | Класс | Факт в PQReadiness (HEAD d84d3dc) | Связи | ДИН | AD-13 |
|---|---|---|---|---|---|---|---|---|
| S3-01 | Append-only журнал находок под `flock` + идемпотентный replay + проверка дублей | S3 #1 A1 `certeu/vigilo` @ `3b796f948eae` | source-level verified; static-read | ЧАСТИЧНО | Есть: битемпоральный граф фактов на SQLite, факт не удаляется (`invalid_at`) `memory.py:1-8,37`; история сканов `store.py`; нумерация коллизий fingerprint `identity.py:42-54`. Нет: файлового append-only журнала под `flock`, replay-проверки и guard дублей как отдельного журнала | S2-10 | нет | да (EUPL-1.2) |
| S3-02 | Guard сверяет индекс↔критику и сигналит, но не мутирует | S3 #2 A1 @ `3b796f948eae` | source-level verified; static-read | ЧАСТИЧНО | Есть: `CriticAgent` формирует issues без мутации (`agents/stages.py:101-117`), оркестратор пишет warning (`agents/orchestrator.py:75`), статусы проверки `verify.py:23-26`. Нет: отдельного guard «индекс ↔ критика» с аудит-файлом | S2-06 | нет | да (EUPL-1.2) |
| S3-03 | Явные статусы `not_tested`/`partial`; headless-контракт (коды 0/1/2, `result.json`/`progress.json`, сокет модели) | S3 #3 A1 @ `3b796f948eae` | source-level verified (докстринг/код); static-read | ЧАСТИЧНО | Есть: статусы `verify.py:13-26` (в т.ч. `not-verified`), статусы охвата `freshness.py:99,158-167` (complete/partial/degraded), коды CLI 0/1/2 (`cli.py:987,1007,1089`), `trace.json` (`agents/orchestrator.py:117-120`). Нет: `result.json`/`progress.json` и сокета модели; единого статуса `not_tested` для непроверенных гипотез | S3-17, S2-11 | нет | да (EUPL-1.2) |
| S3-04 | Изоляция исполнения `bwrap / unshare / process`, по умолчанию отказ | S3 #4 A2 `Ashishkaus04/PQC-Sentinel` @ `57427c5dbf74` | source-level verified; static-read | РЕАЛИЗОВАНО | Есть сильнее источника: только bwrap + отказ при недоступности (`harness.py:1236-1244`), seccomp (`:191`), private namespaces (`:1220-1221`), лимиты (`:1719-1721`), подписанная аттестация (`verification/evidence.py:3-4`). Fallback `unshare / process` сознательно не добавляется — он ослабляет гарантии | S2-02, S2-14 | да | нет (Apache-2.0; код не требуется) |
| S3-05 | Политика области: wildcard-правила и запрет wildcard на base URL | S3 #5 A1 @ `3b796f948eae` | source-level verified; static-read | ЧАСТИЧНО | Есть: `*` для CDE-путей и суффиксное сравнение хостов `scope.py:50-60,66-72`; запрет неизвестных ключей `scope.py:77-103`. Нет: грамматики wildcard-правил области и запрета wildcard на base URL | S2-01, S2-03 | да | да (EUPL-1.2) |
| S3-06 | «Knowledge frontier»: известно / граница / пробелы | S3 #6 A1 @ `3b796f948eae` | source-level verified (символы); static-read | ОТСУТСТВУЕТ | Есть только хранение knowledge-конфликтов в gate (`research/gate.py:78`); модели «известно/граница/пробелы» и приоритизации нет | S2-13 | нет | да (EUPL-1.2) |
| S3-07 | Протокол честности оценки: frozen labels, `tuned-on` отдельно, baseline JSON | S3 #7 A2 @ `57427c5dbf74` | source-level verified (документы); static-read | ЧАСТИЧНО | Есть: обязательный контекст публикации dataset/methodology (`benchmark.py:3-4,120-124,223-229`), учёт excluded/unsupported (`:35-53,128-129`), метрики eval (`llm/evals.py:1-13,312-329`). Нет: frozen labels, отдельного `tuned-on`, baseline JSON | S2-09 | нет | нет (Apache-2.0) |
| S3-08 | Классы миграции `change_code / upgrade_library / blocked_protocol / already_hybrid` | S3 #8 A2 @ `57427c5dbf74` | source-level verified (документ); static-read | ЧАСТИЧНО | Есть: волны миграции 1/2/3 по поверхностям и признак redesign (`planning.py:88-130`), version findings зависимостей (`deps.py:1-8`). Нет: явных классов миграции в `report.py`/`deps.py`/`detect/` | S3-32 | нет | нет (Apache-2.0) |
| S3-09 | Факты + JSON-каталоги библиотек + трёхзначная (Kleene) политика с `flag_unknown` | S3 #9 A3 `trailofbits/cryptogrep` @ `bfda43e8a6ec` | source-level verified; static-read | ЧАСТИЧНО | Есть: реестр алгоритмов `registry.py`, Python library models `detect/library_models.py`, policy правил `policy.py`. Нет: JSON-каталогов библиотек для остальных языков и трёхзначной (Kleene) политики с `flag_unknown` | S3-23, S3-20 | нет | нет (MIT) |
| S3-10 | Corroboration: разные движки повышают confidence один раз на движок; fingerprint | S3 #10 A4 `jimbo111/open-quantum-secure` @ `051935d77216` | source-level verified; static-read | ЧАСТИЧНО | Есть: fingerprint `identity.py:34-54`, корреляция/дедупликация `correlation.py:1-19`, поле confidence `finding.py:52`. Нет: повышения confidence разными движками (один раз на движок) | S3-19, S2-10 | нет | нет (MIT) |
| S3-11 | Provenance констант (`ConstMap`) для «алгоритм в константе» | S3 #11 A4 @ `051935d77216` | source-level verified (символы); static-read | ЧАСТИЧНО | Есть: источники taint включают модульные константы (`detect/py_taint.py:8`), library models `detect/library_models.py`. Нет: полноценного ConstMap-резолвера «алгоритм в константе» с provenance | S3-09 | нет | нет (MIT) |
| S3-12 | Differential oracle по спецификации + discrepancy tracing | S3 #12 A5 (статья arXiv:2606.26933v1) | source-level verified (текст PDF); static-read | ОТСУТСТВУЕТ | Есть: статическая перечитка цитат `verification/engine.py:404-431`, режимы `test-assisted` `xmodule/modes.py:12-17`. Нет: differential oracle по спецификации и discrepancy tracing | S2-04, S3-15 | да | нет (CC BY 4.0, кода нет) |
| S3-13 | HNDL-профиль Mosca `X+Y>Z` с явными допущениями X/Y/Z | S3 #13 A6 `bloriner/plysec` @ `671e04da2e3a` + B1 | source-level verified; static-read | ЧАСТИЧНО | Есть: HNDL-текст риска `context.py:95-99`, отчёт по квантово-уязвимым активам. Нет: профиля Mosca `X+Y>Z` с явными допущениями | S3-18 | нет | нет (Apache-2.0) |
| S3-14 | Конверт-обёртка над стандартным AEAD с версиями | S3 #14 A6 @ `671e04da2e3a` | source-level verified (обёртка pyca); static-read | ОТСУТСТВУЕТ | Есть только маскирование секретов `redact.py:1`; конверта/хранилища секретов нет (вне домена сканера, Inspire) | S3-33 | нет | нет (Apache-2.0) |
| S3-15 | Опциональная SMT-перепроверка (Z3) | S3 #15 A7 `Haoyi-Zhang/ConstantGuard` @ `904d9c88955f` | source-level verified; static-read | ОТСУТСТВУЕТ | Z3/SMT в коде не найдено; есть только статическая перечитка цитат `verification/engine.py:404-431` и пробы. Внешняя зависимость противоречит AD-01/B8 | S3-12 | нет | нет (MIT) |
| S3-16 | PQC-тест-векторы (ML-KEM, ML-DSA, HPKE) | S3 #16 A8 `C2SP/wycheproof` @ `cb2308fa39a7` | source-level verified; static-read | ОТСУТСТВУЕТ | Векторов PQC в `tests/fixtures` не найдено; `tests/test_pqc_detection.py:21` проверяет метаданные `pqc_info("ML-KEM-768")`, не крипто-векторы | S3-31 | нет | нет (Apache-2.0) |
| S3-17 | Учёт «что не прочитано»: «no findings» только для разобранных файлов | S3 #17 B1 `BeyondShor/ShorSight` @ `0f498686466a` | source-level verified; static-read | ДУБЛИРУЕТ | Уже есть: `freshness.py:44-120` (complete/partial/degraded, `status_reason`, `files.skipped_tests`, exclusions), раздел отчёта `report.py:495`; ошибки парсинга в `result.errors` попадают в partial/degraded | S2-10 | нет | нет (Apache-2.0) |
| S3-18 | BSI TR-200-3: три горизонта CRQC 2030/2035/2040, tipping year | S3 #18 B1 @ `0f498686466a` | source-level verified; static-read | ОТСУТСТВУЕТ | Горизонтов BSI и tipping year в `risk.py`, `score.py`, `report.py` нет | S3-13 | нет | нет (Apache-2.0) |
| S3-19 | Confidence `high/medium/low` + evidence у находки; fail-soft CVE-сбор с заметкой | S3 #19 B1 @ `0f498686466a` | source-level verified; static-read | РЕАЛИЗОВАНО | Есть: confidence high/medium/low/unknown `finding.py:52`, evidence `finding.py:15-21`; fail-soft статусы сбора `collect.py:35` (`ok`, `blocked`, `unsupported`, `error`), внешние данные `external.py` | S3-10, S3-26 | нет | нет (Apache-2.0; переносить нечего) |
| S3-20 | Факты → YAML-проверки → `verified/failed/skipped` (`skipped` при отсутствии `requires`) | S3 #20 B2 `Kalmantic/kalpqc` @ `b30fa7e9a2ad` | source-level verified; static-read | ЧАСТИЧНО | Есть: статусы проверки `verify.py:13-26`, identity rule pack `rulepack.py:1-13,79-86`, policy-rules. Нет: YAML-DSL проверок с `requires` и статусом `skipped` по отсутствию требования | S3-09, S3-23 | нет | нет (MIT) |
| S3-21 | Таблица «проверка × актив» одной строкой | S3 #21 B2 @ `b30fa7e9a2ad` | source-level verified; static-read | РЕАЛИЗОВАНО | Есть: `_validation_md` (`report.py:1300`) — строки тест × гипотеза × актив с trust-колонками (`report.py:1280-1336`) | S3-04, S3-26 | нет | нет (MIT) |
| S3-22 | Safe-apply статусы + verify-fix | S3 #22 B3 `techwithshadab/pqaudit` @ `35619b5f2402` | source-level verified; static-read | ЧАСТИЧНО | Есть: статусы проверки `verify.py:13-26`, предложения патчей без применения (`llm/hypothesis.py:14-15,499-518`), diff сканов `changes.py:1-7`. Нет: safe-apply статусов и verify-fix (применение правок и повторная проверка на цели) | S3-33, S3-12 | да | нет (Apache-2.0) |
| S3-23 | Fail-closed: неизвестное → `UNKNOWN` (ручная проверка), не «чисто» | S3 #23 B3 @ `35619b5f2402` + A3 | source-level verified; static-read | РЕАЛИЗОВАНО | Есть: неизвестное → ручная проверка (`verify.py:23-26`), словарь «не определён» и раздел unknowns (`report.py:282-300`), `needs_decision` в `scope.py:77-103`, отказ по неизвестным ключам/алгоритмам `policy.py:7-12,241-243,284`. Трёхзначной Kleene-логики нет, но принцип fail-closed соблюдён | S3-09, S3-20 | нет | нет (Apache-2.0) |
| S3-24 | MCP-guard и remote-фильтры адресов/портов (private/link-local/CGNAT/metadata) | S3 #24 B3 @ `35619b5f2402` + B4 @ `38eeed9e6ec7` | source-level verified; static-read | ЧАСТИЧНО | Есть: фильтр адресов private/loopback/link-local/reserved/unspecified/non-global `research/connectors.py:33-55`; порт-политика коннекторов `:342`; классификация LLM-endpoint с fail-closed согласием `llm/client.py:82-126`. Нет: MCP-guard | S2-03 | да | нет (Apache-2.0) |
| S3-25 | Две независимые оси отчёта: конфиденциальность и аутентификация | S3 #25 B4 `pqready/pqready` @ `38eeed9e6ec7` | source-level verified; static-read | ОТСУТСТВУЕТ | Разделения отчёта на две независимые оси в `report.py`/`risk.py` нет | S3-21 | нет | нет (Apache-2.0) |
| S3-26 | Подпись: `signature_valid` ≠ `signature_trusted` | S3 #26 B5 `humoge7502/q-trust` @ `5997b85d0776` | source-level verified (докстринг); static-read | ЧАСТИЧНО | Есть: разделение доверия/целостности наблюдений (`verification/evidence.py:669-725` — observations_trusted/integrity/advisory), trust-колонки в `report.py:1280-1292`. Нет: подписи VEX/CBOM с различением valid/trusted | S3-19, S3-21 | нет | нет (MIT) |
| S3-27 | TRUTH_AUDIT: ревизия claim'ов | S3 #27 B5 `humoge7502/q-trust` @ `5997b85d0776` | source-level verified (документ); static-read | ОТСУТСТВУЕТ | Механизма ревизии утверждений в коде/доках нет (есть только ручные аудит-документы, это не механизм) | S3-07 | нет | нет (MIT; веса не рассматриваются) |
| S3-28 | Модель зрелости 4×12×5×10 | S3 #28 B6 `csnp/qramm` @ `25d52aa9b2a9` | source-level verified; static-read | ОТСУТСТВУЕТ | Модели зрелости в коде нет (Inspire); withdrawn-проценты — Reject по Stage 3 | — | нет | нет (MIT) |
| S3-29 | Inline-подавление `// pqaudit-ignore [RULES] -- причина` | S3 #29 B7 `PQCWorld/pqaudit` @ `ef77a5a29489` | source-level verified; static-read | ЧАСТИЧНО | Есть: подавления в YAML-политике с `reason` и `expires`, истёкшие не применяются (`policy.py:4-12,40-41,76,120-136`). Нет: inline-подавлений в исходниках цели | S3-20 | нет | нет (MIT) |
| S3-30 | Zero-dependency упаковка и политики NIST/CNSA2 с датами | S3 #30 B7 `PQCWorld/pqaudit` @ `ef77a5a29489` | source-level verified; static-read | ЧАСТИЧНО | Есть: упаковка без runtime-зависимостей (`pyproject.toml`, stdlib). Нет: политик NIST/CNSA2 с датами (упоминания в реестре/корпусе — не политика) | S3-32 | нет | нет (MIT) |
| S3-31 | Валидационный протокол на 10 публичных TLS-концах против OpenSSL/OpenSSH/testssl | S3 #31 B8 `Hopline-AI/pqready` @ `8ca4eda254b4` | source-level verified (документ); не-run; static-read | ОТСУТСТВУЕТ | Валидационного протокола нет; `scripts/collect_crypto_extra.py` собирает корпус через `openssl s_client`, это не валидационный протокол | S3-16, S3-32 | да | нет (Apache-2.0) |
| S3-32 | Политики Transitional/Sunset; dropped vs not offered (STARTTLS) | S3 #32 B8 `Hopline-AI/pqready` @ `8ca4eda254b4` | source-level verified; static-read | ОТСУТСТВУЕТ | Политик Transitional/Sunset и различения dropped vs not offered (STARTTLS) в `policy.py`/`harness.py` нет | S3-08, S3-30 | да | нет (Apache-2.0) |
| S3-33 | Redaction секретов и diff между сканами | S3 #33 B8 `Hopline-AI/pqready` @ `8ca4eda254b4` | source-level verified; static-read | ДУБЛИРУЕТ | Уже есть: маскирование секретов `redact.py:1`, diff сканов `changes.py:1-7`, раздел «Изменения с прошлого скана» `report.py:196`, снимок `snapshot.py` | S3-22 | нет | нет (Apache-2.0) |
| S3-34 | Модели/веса q-trust | S3 #34 B6 `csnp/qramm` @ `25d52aa9b2a9` | source-level verified; static-read | НЕСОВМЕСТИМО / РИСКОВАННО | ML-веса аномалий/планировщика не подтверждены происхождением и противоречат детерминированному evidence-based контуру; в Stage 3 — Reject | S3-27 | нет | нет (веса не рассматриваются) |


## 3. Разбор по классам

Ниже — архитектурно-практическая расшифровка матрицы. Ссылки на PQReadiness даны на `HEAD d84d3dc`;
ссылки на проекты-источники — по их pinned SHA из Stage 2/3 (полные SHA в Приложении A).
«Как проверить» описывает способ подтверждения интеграции, но Stage 5 не начинается и задачи
не ставятся.

### 3.1 РЕАЛИЗОВАНО (4)

- **S3-04 (изоляция исполнения).** PQReadiness уже изолирует исполнение через bwrap с обязательным
  отказом при недоступности (`pqreadiness/harness.py:1236-1244`), seccomp-фильтр (`:191`),
  private network/pid/ipc/uts (`:1220-1221`), лимиты (`:1719-1721`) и подписанную аттестацию пробы
  (`pqreadiness/verification/evidence.py:3-4`). Многовариантный fallback `unshare / process`
  из источника не нужен и ослабил бы модель угроз.
- **S3-19 (confidence + fail-soft сбор).** Уже есть шкала `high/medium/low/unknown`
  (`pqreadiness/finding.py:52`), evidence в модели находки (`pqreadiness/finding.py:15-21`) и
  fail-soft статусы сбора внешних данных (`pqreadiness/collect.py:35`).
- **S3-21 (таблица «проверка × актив»).** Уже есть `_validation_md` (`pqreadiness/report.py:1300`)
  со строками «тест × гипотеза × актив» и trust-колонками (`report.py:1280-1336`).
- **S3-23 (fail-closed неизвестное → UNKNOWN).** Уже есть переход неизвестного в ручную проверку
  (`pqreadiness/verify.py:23-26`), раздел неизвестного (`pqreadiness/report.py:282-300`),
  `needs_decision` (`pqreadiness/scope.py:77-103`) и отказ по неизвестным ключам/алгоритмам
  (`pqreadiness/policy.py:7-12,241-243,284`). Отличие от источника: нет трёхзначной Kleene-логики;
  это ограничение, а не отсутствие принципа.

### 3.2 ДУБЛИРУЕТ (2)

- **S3-17 (учёт «что не прочитано»).** Полное покрытие: `pqreadiness/freshness.py:44-120` считает
  статус complete/partial/degraded, причины, пропущенные тесты и исключения, а отчёт выводит это
  в разделе охвата (`pqreadiness/report.py:495`). Отдельная реализация не нужна.
- **S3-33 (redaction + diff).** Полное покрытие: маскирование секретов (`pqreadiness/redact.py:1`),
  diff со снимком и раздел изменений (`pqreadiness/changes.py:1-7`, `pqreadiness/report.py:196`,
  `pqreadiness/snapshot.py`).

### 3.3 ЧАСТИЧНО (27)

Компактно: «есть → нет → где должно жить → как проверить».

**Границы и песочница**

- **S2-01 (контракт области + evidence pack).** Есть декларация области (`scope.py:1-12,33-45`),
  хеш-цепочка gate (`research/gate.py:82-102`) и аттестации проб (`verification/evidence.py:3-4`).
  Нет одобрения оператора как гейта и экспорта целостного пакета доказательств. Место: `scope.py`,
  `research/gate.py`, будущий контур AI-audit runtime. Проверка: отказ запуска без записи одобрения
  и `verify_audit_chain` на экспортированном пакете. Лицензия: только идея (AGPL, AD-13).
- **S2-02 (fail-closed lstat/owner/mode).** Есть проверки symlink/типа для исполняемого
  (`harness.py:1888`, `2003-2007`, `2040-2043`, `2078-2081`). Нет проверки владельца/прав каталогов
  (`lstat`, `st_uid`, world-writable) и порядка chmod-before-chown. Место: `harness.py` перед
  монтированием/исполнением. Проверка: тесты на symlink, чужого владельца и 0777-каталог (негативные
  и позитивный). Лицензия: только идея (AGPL, AD-13).
- **S2-03 (egress policy).** Есть отключённая сеть у проб (`harness.py:1220-1221`) и фильтр
  адресов (`research/connectors.py:33-55`). Нет allowlist по хостам/портам и nftables-контура.
  Место: `harness.py` + `scope.py` при динамическом режиме. Проверка: попытка выхода на хост вне
  allowlist должна завершаться отказом до соединения. MIT; решение отдельно, если понадобится код.
- **S2-14 (workspace-sandbox: лимиты + deny-политика).** Есть `RLIMIT_AS/NPROC` и др.
  (`harness.py:1719-1721`), `PQR_LIMIT_NPROC=64` (`:1402,2614`), seccomp (`:191`). Нет regex-политики
  запретов (bwrap даёт deny-by-construction) и реестра субагентов (субагентов нет). Место: `harness.py`,
  будущий `agents/`. Проверка: лимит срабатывает до превышения; путь вне разрешённых не виден. MIT.
- **S3-05 (wildcard-область и запрет wildcard base URL).** Есть `*` для CDE-путей и суффиксное
  сравнение хостов (`scope.py:50-60,66-72`). Нет грамматики wildcard-правил и проверки base URL.
  Место: `scope.py` + `research/connectors.py`. Проверка: wildcard на base URL отклоняется, хосты
  сопоставляются по явному правилу. Apache-2.0.
- **S3-24 (remote-фильтры и MCP-guard).** Есть фильтр адресов (`research/connectors.py:33-55`),
  порт-политика коннекторов (`:342`) и fail-closed классификация LLM-endpoint (`llm/client.py:82-126`).
  Нет фильтра MCP. Место: новый MCP-контур (если он появится) + переиспользование фильтра адресов.
  Проверка: запрос к private/link-local/CGNAT/metadata отклоняется. Apache-2.0.

**Проверка, доказательства, факты**

- **S2-04 (привязка цитаты + Content-Encoding).** Есть перечитка цитаты (`verification/engine.py:404-431`)
  и HMAC-происхождение (`verification/evidence.py:397-441,669-725`). Нет сквозного протокола привязки
  цитаты гипотезы к перечитанному фрагменту и декодирования `Content-Encoding` сетевого ответа
  (gzip только для локального датасета, `collect.py:268`). Место: `verification/engine.py`,
  `collect.py`. Проверка: изменённая цитата не проходит проверку; gzip/deflate-ответ декодируется
  до сравнения. AGPL — только идея без AD-13.
- **S2-06 (состязательный disprover).** Есть критик без мутации (`agents/stages.py:101-117`) и
  статусы (`verify.py:23-26`). Нет попытки опровержения с тремя вердиктами и выключенного контура.
  Место: `agents/stages.py` (отдельный агент). Проверка: при выключенном флаге поведение прежнее;
  при включённом ложное утверждение получает вердикт refuted с основанием. AGPL, AD-13.
- **S3-01 (журнал под flock + replay + дубли).** Есть битемпоральная память (`memory.py:1-8,37`),
  история (`store.py`), разрешение коллизий fingerprint (`identity.py:42-54`). Нет файлового журнала
  под `flock`, идемпотентного replay и guard дублей как журнала. Место: `memory.py`/`store.py`.
  Проверка: повторная запись батча не создаёт дублей; параллельная запись не теряет записи.
  EUPL-1.2 — копилефт, нужно отдельное решение.
- **S3-02 (guard индекс↔критика).** Есть критик (`agents/stages.py:101-117`) и warning в трассе
  (`agents/orchestrator.py:75`). Нет отдельного guard с аудит-файлом. Место: `agents/`, `verification/`.
  Проверка: расхождение индекса и критики фиксируется, данные не изменяются. EUPL-1.2.
- **S3-03 (статусы not_tested/partial + headless-контракт).** Есть статусы (`verify.py:13-26`),
  охват (`freshness.py:99,158-167`), коды CLI (`cli.py:987,1007,1089`), `trace.json`
  (`orchestrator.py:117-120`). Нет `result.json`/`progress.json` и сокета модели. Место: `cli.py`,
  `agents/orchestrator.py`. Проверка: headless-прогон даёт стабильный JSON и коды 0/1/2 без запуска
  API/БД. EUPL-1.2.
- **S3-07 (честность оценки).** Есть обязательный контекст публикации (`benchmark.py:3-4,223-229`)
  и метрики eval (`llm/evals.py:1-13,312-329`). Нет frozen labels, отдельного `tuned-on` и baseline
  JSON. Место: `benchmark.py`, `llm/evals.py`. Проверка: отчёт без dataset/methodology отклоняется,
  `tuned-on` не смешивается с оценкой. Apache-2.0.
- **S3-08 (классы миграции).** Есть волны миграции (`planning.py:88-130`) и version findings
  (`deps.py:1-8`). Нет явных классов `change_code / upgrade_library / blocked_protocol / already_hybrid`
  в выводе. Место: `report.py`/`deps.py`. Проверка: каждая находка получает ровно один класс
  и он согласован с волной плана. Apache-2.0.
- **S3-09 (каталоги библиотек + Kleene).** Есть реестр (`registry.py`), Python-модели
  (`detect/library_models.py`), policy (`policy.py`). Нет JSON-каталогов для прочих языков и
  трёхзначной политики с `flag_unknown`. Место: `detect/library_models.py`, `policy.py`.
  Проверка: отсутствие данных даёт `unknown`, а не «чисто»; каталог не дублирует реестр. MIT.
- **S3-10 (corroboration по движкам).** Есть fingerprint (`identity.py:34-54`), корреляция
  (`correlation.py:1-19`), confidence (`finding.py:52`). Нет повышения confidence по числу
  независимых движков. Место: `correlation.py`, `finding.py`. Проверка: один движок, сообщивший
  дважды, не даёт прироста. MIT.
- **S3-11 (provenance констант).** Есть источники-константы (`detect/py_taint.py:8`) и library
  models (`detect/library_models.py`). Нет ConstMap-резолвера. Место: `detect/py_taint.py`.
  Проверка: присваивание алгоритма в константу сохраняет происхождение и не теряет находку. MIT.
- **S3-13 (HNDL Mosca X+Y>Z).** Есть HNDL-текст (`context.py:95-99`). Нет модели `X+Y>Z`
  с явными допущениями. Место: `risk.py`, `report.py`. Проверка: отчёт показывает X/Y/Z и источник
  допущений, а не только факт HNDL. Apache-2.0.
- **S3-20 (YAML-проверки с `requires`).** Есть статусы (`verify.py:13-26`) и identity правил
  (`rulepack.py:1-13,79-86`). Нет YAML-DSL проверок и `skipped` по отсутствию `requires`. Место:
  `rulepack.py`, `verification/`. Проверка: проверка без `requires` даёт `skipped`, а не `failed`.
  MIT.
- **S3-22 (safe-apply + verify-fix).** Есть статусы (`verify.py:13-26`), патчи без применения
  (`llm/hypothesis.py:14-15,499-518`), diff (`changes.py:1-7`). Нет применения правок и повторной
  проверки. Место: отдельный контур remediation (вне текущего сканера). Проверка: только явно
  разрешённая запись; после неё — повторная проверка и откат. Apache-2.0.
- **S3-26 (signature_valid ≠ signature_trusted).** Есть разделение доверия/целостности наблюдений
  (`verification/evidence.py:669-725`) и trust-колонки (`report.py:1280-1292`). Нет подписи VEX/CBOM
  с различием valid/trusted. Место: `vex.py`, `cbom.py`. Проверка: валидная подпись неизвестного
  ключа не становится trusted. MIT.
- **S3-29 (inline-подавления).** Есть YAML-подавления с причиной и сроком (`policy.py:4-12,40-41,76,120-136`).
  Нет inline-комментариев в исходниках цели. Место: детекторы + `waivers.py`. Проверка: подавление
  без причины/с истёкшим сроком не действует. MIT.
- **S3-30 (политики NIST/CNSA2 с датами).** Есть zero-dependency упаковка (`pyproject.toml`). Нет
  политик с датами. Место: `policy.py`/`profiles.py`. Проверка: политика меняет вердикт только
  в пределах указанных дат. MIT.

### 3.4 ОТСУТСТВУЕТ (13)

Для каждого: что улучшает → чего у нас нет → где разместить → что переиспользовать → как проверить →
коммерческая польза. Приоритеты — из Stage 2/3, не из этого этапа.

- **S2-07 (TypeFlow PHP).** Улучшает: точность поиска инъекций в PHP за счёт типового барьера
  числовых DB-колонок. Нет AST/type-flow PHP (`detect/ast_frontends.py:135-145` — только patterns).
  Место: новый AST-фронтенд `detect/`. Переиспользовать: `detect/ast_frontends.py` интерфейс
  `Frontend`. Проверка: негативный/позитивный PHP-пример на барьер. Польза: фон, вне ядра Stage 2.
  MIT.
- **S2-13 (компакция, corpus advisor, checkpoint).** Улучшает: длинные прогоны агентов и
  управляемость корпуса. Нет: компакции контекста, advisor'а с закрытым списком и чекпоинтов/резюме.
  Место: `agents/`, `llm/context.py`, `corpus.py`. Переиспользовать: `llm/context.py:1-12`,
  бюджеты `llm/discovery.py`. Проверка: прерванный прогон продолжается с последнего чекпоинта;
  advisor не выходит за закрытый список. Польза: средняя (AI-audit runtime). AGPL, AD-13.
- **S3-06 (knowledge frontier).** Улучшает: приоритизацию исследований. Нет модели
  «известно/граница/пробелы». Место: `research/`. Переиспользовать: `research/gate.py:78`.
  Проверка: пробелы не выдаются за известное. Польза: средняя (research-контур). EUPL-1.2.
- **S3-12 (differential oracle).** Улучшает: проверку реализации против спецификации. Нет oracle
  и discrepancy tracing. Место: `verification/`, `xmodule/`. Переиспользовать: режимы
  `xmodule/modes.py:12-17` и пробы `verification/evidence.py`. Проверка: расхождение со спецификацией
  даёт запись discrepancy, а не «чисто». Польза: высокая для динамического режима. CC BY 4.0
  (статья; кода нет). Требует динамики.
- **S3-14 (AEAD-конверт с версиями).** Улучшает: защиту хранимых секретов. Вне домена сканера
  (Inspire). Место: вне PQReadiness. Переиспользовать: `redact.py` не хранит секреты. Проверка:
  не применимо без хранилища секретов. Польза: вне продукта. Apache-2.0.
- **S3-15 (SMT Z3).** Улучшает: доказательную перепроверку свойств. Нет Z3 и новых зависимостей
  быть не должно (AD-01/B8). Место: опциональный внешний шаг, не ядро. Переиспользовать:
  статическую перечитку `verification/engine.py:404-431`. Проверка: без Z3 сканер работает как
  прежде; опциональный шаг не влияет на детерминированный вывод. Польза: низкая/средняя. MIT.
- **S3-16 (PQC-тест-векторы).** Улучшает: доказательную проверку крипто-выводов и детекторов.
  Векторов ML-KEM/ML-DSA/HPKE нет. Место: `tests/fixtures/` + `tests/test_pqc_detection.py`.
  Переиспользовать: реестр `registry.py` (`pqc_info`). Проверка: векторы сверяются с эталоном
  и не превращаются в рантайм-зависимость. Польза: средняя (качество детекторов). Apache-2.0.
- **S3-18 (BSI-горизонты и tipping year).** Улучшает: планирование миграции по срокам CRQC.
  Нет горизонтов 2030/2035/2040 и tipping year. Место: `risk.py`, `score.py`, `report.py`.
  Переиспользовать: `risk.py`, `score.py`. Проверка: отчёт показывает выбранный горизонт и
  основание, а не одну «дату». Польза: средняя (отчётность). Apache-2.0.
- **S3-25 (две оси отчёта).** Улучшает: ясность приоритетов (конфиденциальность vs аутентификация).
  Нет разделения в `report.py`/`risk.py`. Место: `report.py`, `risk.py`. Переиспользовать:
  существующие классы риска. Проверка: актив попадает в обе оси независимо. Польза: средняя. Apache-2.0.
- **S3-27 (TRUTH_AUDIT).** Улучшает: контроль claim'ов в отчётах/маркетинге. Нет реестра ревизии.
  Место: `benchmark.py`/`docs/`. Переиспользовать: `benchmark.py:223-229`. Проверка: неподтверждённое
  утверждение помечается, а не публикуется. Польза: средняя (доверие). MIT (веса исключены).
- **S3-28 (модель зрелости 4×12×5×10).** Улучшает: оценку организационной зрелости. Не механизм
  сканера (Inspire). Место: отдельный опросник, не ядро. Переиспользовать: профили `profiles.py`.
  Проверка: не влияет на технический вердикт. Польза: вне ядра. MIT.
- **S3-31 (валидационный протокол на 10 TLS-концах).** Улучшает: внешнюю валидацию TLS-выводов
  против OpenSSL/OpenSSH/testssl. Нет протокола; `scripts/collect_crypto_extra.py` — сбор корпуса,
  не валидация. Место: `scripts/`/`docs/`. Переиспользовать: corpus-инструменты. Проверка:
  сравниваются результаты на фиксированном списке концов и фиксируется расхождение. Польза:
  высокая для доверия к TLS-части; требует сети/динамики. Apache-2.0.
- **S3-32 (Transitional/Sunset; dropped vs not offered).** Улучшает: корректную интерпретацию TLS
  (отсутствие STARTTLS ≠ отключено). Нет политик и различения. Место: `policy.py`, `harness.py`.
  Переиспользовать: `policy.py` (expires). Проверка: сервер без STARTTLS не получает ложный
  «dropped». Польза: средняя/высокая для TLS-сканов; требует динамики. Apache-2.0.

### 3.5 НЕСОВМЕСТИМО / РИСКОВАННО (3)

- **S2-08 (браузерная login-изоляция).** Требует браузерной автоматизации, login-сценариев и
  авторизованного доступа; текущий продукт — статический сканер с ограниченным `xmodule/modes.py:12-17`
  и без браузерного контура. Отдельный динамический веб-модуль и политика авторизации; вне рамок
  текущей архитектуры. AGPL — только идея, AD-13.
- **S2-15 (Kubernetes/pydantic/remote runtime).** Нарушает AD-01/B8 (новые runtime-зависимости) и
  выбранную модель без remote runtime. Не брать в ядро; отдельное решение, если появится внешний
  рантайм.
- **S3-34 (q-trust ML-веса).** Происхождение весов не раскрыто, доказательной ценности нет,
  противоречит детерминированному evidence-based контуру; Stage 3 уже пометил Reject.

## 4. Дублирование и пересечения

### 4.1 Кандидат ↔ существующая возможность PQReadiness

- S3-17 ↔ `freshness.py` + `report.py:495` (полное дублирование).
- S3-33 ↔ `redact.py` + `changes.py` + `report.py:196` (полное дублирование).
- S3-04 ↔ `harness.py` (реализовано сильнее; fallback не нужен).
- S3-19 ↔ `finding.py` + `collect.py` (реализовано).
- S3-21 ↔ `report.py:1280-1336` (реализовано).
- S3-23 ↔ `verify.py` + `report.py` + `policy.py` + `scope.py` (реализовано).
- S2-14, S2-02 ↔ `harness.py` (частичное совпадение с песочницей).

### 4.2 Кандидат ↔ кандидат

- S2-06 ↔ S3-02 (критик/guard без мутации).
- S2-10 ↔ S3-17 ↔ S2-13 (охват/леджер/advisor).
- S2-05 ↔ S2-11 ↔ S2-12 (агентный контур, бюджеты, контекст).
- S2-01 ↔ S3-05 (область и wildcard-политика); S2-03 ↔ S3-24 (egress/remote-фильтры).
- S2-02 ↔ S2-14 ↔ S3-04 (песочница и проверки каталогов).
- S3-09 ↔ S3-23 ↔ S3-20 (трёхзначная политика, fail-closed, YAML-проверки).
- S3-12 ↔ S3-15 (differential oracle и SMT-перепроверка).
- S3-13 ↔ S3-18 (HNDL и горизонты).
- S3-22 ↔ S3-33 (remediation и diff/redaction).
- S3-30 ↔ S3-32 (политики с датами и Transitional/Sunset).
- S3-27 ↔ S3-07 (ревизия утверждений и честность оценки).

### 4.3 Семейная не-независимость

ARTEX-производные (S2-01…S2-04, S2-09…S2-13; A1 MILLA/ARTEX-производные — по таблицам Stage 2/3)
считаются **одной архитектурной линией**, а не несколькими независимыми подтверждениями.
Совпадение механизма у двух форков одной линии не усиливает доказательность.

## 5. Динамическая проверка (ДИН = да, 13)

Без динамического режима ценность этих механизмов не подтвердить: S2-01 (одобрение действий),
S2-02 (гигиена каталогов перед исполнением), S2-03 (egress), S2-08 (браузер/login), S2-11
(network-access tool), S2-14 (sandbox-исполнение), S3-04 (изоляция исполнения — уже реализовано),
S3-05 (wildcard base URL в рантайме), S3-12 (differential oracle), S3-22 (safe-apply/verify-fix),
S3-24 (remote/MCP), S3-31 (TLS-валидация), S3-32 (TLS/STARTTLS-политики).

Все остальные 36 механизмов классифицированы как статические (ДИН = нет) и проверяются чтением,
юнит-тестами и сверкой выводов без исполнения кода цели.

## 6. Лицензии и AD-13 (15 механизмов)

- **AGPL-3.0 (10 механизмов Stage 2: S2-01, S2-02, S2-04, S2-06, S2-08, S2-09, S2-10, S2-11, S2-12,
  S2-13).** Прямое копирование кода в проприетарный PQReadiness (`LICENSE` — проприетарный,
  `Copyright (c) 2026 Vladimir Kiyan. All rights reserved. PROPRIETARY AND CONFIDENTIAL.`) требует
  отдельного коммерческого разрешения правообладателя (AD-13). В Stage 2/4 фиксируются только идеи
  поведения; решение по AD-13 здесь не принимается.
- **EUPL-1.2 (5 механизмов A1: S3-01, S3-02, S3-03, S3-05, S3-06).** Копилефт; прямое заимствование
  также требует отдельного лицензионного решения.
- **MIT/Apache-2.0 (33 механизма).** Прямого лицензионного барьера для идей нет;
  для любого переноса кода нужны атрибуция и проверка совместимости, но ограничение AD-01/B8
  (никаких новых runtime-зависимостей) действует независимо от лицензии.
- **A5 (S3-12)** — статья CC BY 4.0, кода нет (34-й механизм вне копилефт-группы).
- **S3-34 (q-trust веса)** — артефакты моделей не рассматриваются (происхождение не раскрыто).

## 7. Доказательность, ограничения и что не проверялось

- Все 49 классификаций PQReadiness — `static-read (HEAD d84d3dc)`; ни один сценарий динамически
  не исполнялся и тесты в этом этапе не перезапускались (код не менялся).
- Уровень `source-level verified` у источников взят из Stage 2/3 и не повышался; `not-run`
  остаётся для всех проектов-источников и для интеграций.
- Ссылки `path:line` проверены чтением на `HEAD d84d3dc`. При изменении кода строки могут сместиться.
- Ограничения, которые сохраняются:
  1. source-level verified ≠ runtime verified;
  2. форки одной архитектурной линии не являются независимыми подтверждениями;
  3. AD-13 и AGPL/EUPL-остаются отдельным лицензионным решением;
  4. отсутствие найденного в прочитанном коде не означает отсутствия в непрочитанном: для
     целей Stage 4 проверялись перечисленные в §0.4 модули и подпакеты чтением и целевыми
     grep-проверками, а не полным построчным аудитом всего репозитория.

## 8. Открытые вопросы и пробелы

1. **Динамический режим.** Кто и когда принимает решение о включении `test-assisted`/динамических
   проб для 13 механизмов с ДИН? Предлагаемый дефолт: не включать в Stage 5 без отдельного решения;
   все 13 остаются флагами, а не задачами.
2. **AD-13.** Нужно отдельное решение по AGPL/EUPL-механизмам; предлагаемый дефолт: только идеи
   поведения, код не переносить до решения.
3. **Новые зависимости.** Несколько механизмов (Z3, K8s/pydantic, браузер) требуют зависимостей
   вне stdlib; предлагаемый дефолт: отклонять в ядре по AD-01/B8, оставляя только идеи.
4. **Приоритеты.** В матрице не фиксируются приоритеты реализации — они наследуются из Stage 2/3
   (P1–P3) и уточняются в Stage 5; предлагаемый дефолт: приоритеты не менять без Stage 5.
5. **Пересечения.** Несколько пар кандидатов дублируют друг друга (§4.2); предлагаемый дефолт:
   в Stage 5 рассматривать их как одну тему с одним итоговым механизмом.

## Приложение A. Pinned SHA источников (как в Stage 2/3)

### Stage 2 — 15 Selected

| # | Проект | Pinned SHA | Лицензия |
|---:|---|---|---|
| 1 | `HackingByJT/ARTEX` | `3dddf15d32f16498ed982a022084911214ba01ce` | AGPL-3.0 |
| 2 | `Architect8989/ARTEX-RHODAWKAI` | `a647d39a6bb2d70ecd3ff6d698a2010e7dabe7d8` | AGPL-3.0 |
| 3 | `24jov/RedHarness` | `1a6dcfc96e88ac8f5f74acd0acacda227575c4fe` | AGPL-3.0 |
| 4 | `barrier-networks/BARTEX` | `553ec84668455bb08b0574c00c7e6b425f9bc479` | AGPL-3.0 |
| 5 | `ZME7777777/software-agent-sdk` | `7cdbd9e80fdcefef4bbe14bd148e6259a70b99a6` | MIT |
| 6 | `Vozec/codeql-php` | `448ec77f9d5286d38c20ecc5fa79bd58a4128432` | MIT |
| 7 | `lyuwen/software-agent-sdk` | `123eafa63069003c45f8d40309724c8ccac094c4` | MIT |
| 8 | `MathBorgess/OpenHack` | `dc42327b3e0585c3a728ed3fa61c73c640407a62` | AGPL-3.0 |
| 9 | `Insider77Circle/REVENANT` | `0891decbb65519d9deee63a55a2c312c8cab5282` | AGPL-3.0 |
| 10 | `alex-milla/ARTEX-BT` | `4cb5b8127dc53689345d7aebcd5114de0aa9d707` | AGPL-3.0 (`build/LICENSE`) |
| 11 | `wxcvm/ARTEX` | `e2f197e852f61c2aaaa70a7f1435770f0d2c9421` | AGPL-3.0 |
| 12 | `mkilijanek/ARTEX` | `5f114ad4aa30707ce87c5dbae4000d3716a9c2fd` | AGPL-3.0 |
| 13 | `linminer/ARTEX070` | `644633240d6b17382cb7ed7fbf441cb3e12a1a16` | AGPL-3.0 |
| 14 | `Pyromind-Dynamics/software-agent-sdk` | `14627a232e893997d8e6a014c9299de720a6741b` | MIT |
| 15 | `SmartManoj/Kevin` | `8d543adf107ad7a9abf986a21b24c88b81ac3c72` | MIT |

### Stage 3 — Wave A

| Ключ | Проект | Pinned SHA | Лицензия |
|---|---|---|---|
| A1 | `certeu/vigilo` | `3b796f948eae36e6850536d38d018899666359f1` | EUPL-1.2 |
| A2 | `Ashishkaus04/PQC-Sentinel` | `57427c5dbf74737549805afee1a272ddce7e9857` | Apache-2.0 |
| A3 | `trailofbits/cryptogrep` | `bfda43e8a6ec86608f06222ad8d318c7e149a0f5` | MIT |
| A4 | `jimbo111/open-quantum-secure` | `051935d7721634e0a56527b2d47ad382dc4b564d` | MIT |
| A5 | статья arXiv:2606.26933v1 | — (нет репозитория) | CC BY 4.0 |
| A6 | `bloriner/plysec` | `671e04da2e3a99612189634a3d5840f1d7f62c8f` | Apache-2.0 |
| A7 | `Haoyi-Zhang/ConstantGuard` | `904d9c88955f035c0a647f67413d4599f3490fba` | MIT |
| A8 | `C2SP/wycheproof` | `cb2308fa39a7451e03405ef4796d62dc9924d82d` | Apache-2.0 |

### Stage 3 — Wave B

| Ключ | Проект | Pinned SHA | Лицензия |
|---|---|---|---|
| B1 | `BeyondShor/ShorSight` | `0f498686466a8f997c051ca21b927a47375da466` | Apache-2.0 |
| B2 | `Kalmantic/kalpqc` | `b30fa7e9a2add87a1d50193cce325bc8bc365d51` | MIT |
| B3 | `techwithshadab/pqaudit` | `35619b5f24028a2a5420a96c035e5920b45bc062` | Apache-2.0 |
| B4 | `pqready/pqready` | `38eeed9e6ec75bf4b35578344e0d1aae10b28936` | Apache-2.0 |
| B5 | `humoge7502/q-trust` | `5997b85d0776fda5742504d40bbcd393f4cf0d34` | MIT |
| B6 | `csnp/qramm` | `25d52aa9b2a999930b13a8d90a80ca65f0cb206b` | MIT |
| B7 | `PQCWorld/pqaudit` | `ef77a5a29489107e3e50d650c2382b5cec5a7df9` | MIT |
| B8 | `Hopline-AI/pqready` | `8ca4eda254b43eceab27607cbcd337834267d9f2` | Apache-2.0 |

> Примечание: значения в Приложении A перенесены из таблиц-паспортов Stage 2/3; при расхождении
> первичным источником считать Stage 2 (`FORK_ARCHITECTURE_REVIEWS.md` §1) и Stage 3
> (`SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md` §1).

## 9. ADR-Stage4: запись архитектурного решения по итогам матрицы

Статус: **предложено и зафиксировано в этом документе (локально, untracked)**; не закоммичено
и не опубликовано по условиям этапа. Отдельный файл `docs/adr/NNNN-*.md` не создавался: Stage 4
ограничен одним документом в согласованном каталоге, а Git-операции и публикация запрещены
до отдельного разрешения.

### 9.1 Контекст и требования

- Вход: 49 механизмов из Stage 2/3 на pinned SHA, `source-level verified`; ни один не проверялся
  в рантайме.
- Ограничения PQReadiness: статический детерминированный сканер; `LICENSE` проприетарный; AD-01/B8 —
  никаких новых runtime-зависимостей (stdlib); AD-02 — границы `static` / `test-assisted`;
  AD-13 — AGPL/EUPL-код не переносится без отдельного лицензионного решения.
- Задача Stage 4: классифицировать каждый механизм по фактическому состоянию PQReadiness
  и зафиксировать решения, не превращая идеи в задачи разработки (Stage 5 не начат).

### 9.2 Сравнение вариантов

| Вариант | Суть | Плюсы | Минусы / риски | Вердикт |
|---|---|---|---|---|
| A. Только матрица без решений | 49 строк классификации, без ADR и фаз | минимальный объём; меньше риска преждевременных выводов | классы не связаны с архитектурными решениями; Stage 5 получает сырой список без границ и обратимости; «дублирует/несовместимо» можно понять двояко | отклонён |
| B. Матрица + встроенный ADR-Stage4 (выбран) | матрица 49 механизмов, разбор по классам, дублирование, флаги ДИН/AD-13, встроенный ADR с вариантами, решениями, фазами и рисками | границы, компромиссы и обратимость зафиксированы в том же артефакте; не требует новых файлов, Git и зависимостей; Stage 5 получает готовые ограничения | документ длиннее; решения по переносу всё равно не принимаются — они за Stage 5 и лицензионным решением | **выбран** |
| C. Отдельные ADR-файлы в `docs/adr/` | каждый механизм/группа — отдельный ADR | привычная структура ADR | выходит за рамки разрешённого Stage 4 (один документ, без новых файлов); дублирует Stage 5; шум в репозитории при 49 механизмах | отклонён |

### 9.3 Решение

1. **Границы системы.** Все 49 механизмов остаются кандидатами вне ядра PQReadiness; в ядро
   ничего не добавляется на Stage 4. Механизмы с классом РЕАЛИЗОВАНО/ДУБЛИРУЕТ считаются закрытыми
   без переноса (S3-04, S3-19, S3-21, S3-23, S3-17, S3-33).
2. **Build vs buy / лицензии.** Для 15 механизмов с копилефт-источником (10 AGPL-3.0 Stage 2 +
   5 EUPL-1.2 A1) допустимо только использование идей поведения до отдельного решения AD-13.
   Для MIT/Apache-2.0 прямой лицензионный барьер снят, но ограничение AD-01/B8 (stdlib, без новых
   runtime-зависимостей) действует независимо от лицензии; Z3, K8s/pydantic и браузерный контур
   в ядро не берутся.
3. **Согласованность, доступность, стоимость.** Выбирается детерминированный статический контур
   с `static-read`-проверяемыми изменениями; динамические возможности (13 механизмов с ДИН)
   не включаются без отдельного решения и не влияют на базовый вердикт; сеть и внешние сервисы
   в базовом контуре не требуются.
4. **Дублирование.** Пары кандидатов из §4.2 в Stage 5 рассматриваются как одна тема с одним
   итоговым механизмом; семейные форки ARTEX-линии не считаются независимыми подтверждениями.

### 9.4 Последствия

- Положительные: Stage 5 получает матрицу с однозначными классами, флагами ДИН/AD-13, ссылками
  `path:line` и явными границами; решения обратимы и не требуют кода.
- Отрицательные/риски: 27 классов ЧАСТИЧНО и 13 ОТСУТСТВУЕТ требуют последующей оценки стоимости
  в Stage 5; без решения по AD-13 и динамическому режиму часть механизмов остаётся нереализуемой;
  все выводы — `static-read (HEAD d84d3dc)`, не runtime.

### 9.5 Фазовая поставка (предложение для Stage 5, не начата; требуется отдельное разрешение)

| Фаза | Содержание | Обратимость / откат | Риск |
|---|---|---|---|
| 0. Подтверждение базовой линии | перепроверить SHA Stage 1–3 и `HEAD`; Stage 5 не начинается без разрешения | нет изменений — откат не нужен | устаревание ссылок `path:line` при смене кода |
| 1. Самый дешёвый не-копилефт вертикальный срез | один механизм класса ЧАСТИЧНО без новых зависимостей и без динамики (кандидат: S3-05 wildcard-область или S3-29 inline-подавления) — отдельный обратимый коммит с тестами | `git revert` одного коммита | неверная оценка повторного использования `scope.py`/`policy.py` |
| 2. Остальные статические не-копилефт механизмы | по одному, с тестами на текущем наборе | `git revert` по коммиту | расползание scope, конфликт с существующими тестами |
| 3. Копилефт-механизмы (AGPL/EUPL) | только после решения AD-13; до него — не начинать | решение не принято — фазы нет | лицензионный риск для проприетарного продукта |
| 4. Динамические механизмы (ДИН) | только после отдельного решения о динамическом режиме и внешнего приёмочного хоста с bwrap/сетью | отключение флага возвращает базовое поведение | ложные срабатывания и выход за модель угроз без политики egress |

**Самое рискованное допущение, проверяемое первым:** что хотя бы один механизм класса ЧАСТИЧНО
улучшает PQReadiness без новых runtime-зависимостей, без копилефт-кода и без динамического режима.
Проверка: узкий spike в фазе 1 на одном не-копилефт механизме с тестами; если допущение не
подтвердится, оставшиеся механизмы остаются кандидатами до решений AD-13/динамики.

### 9.6 Открытые решения

- Нужно отдельное решение по AD-13 для 15 копилефт-механизмов (предлагаемый дефолт: только идеи,
  код не переносить).
- Нужно отдельное решение о включении динамического режима для 13 механизмов с ДИН (предлагаемый
  дефолт: не включать до решения).
- Stage 5 (Integration Plan) не начат; фазовый план выше — только предложение и не является
  разрешением на разработку.
