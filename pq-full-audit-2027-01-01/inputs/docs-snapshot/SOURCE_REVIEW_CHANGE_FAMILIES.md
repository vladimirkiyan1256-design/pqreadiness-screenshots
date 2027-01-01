# Source review: change families (2026-12-31)

Статус: исследовательский документ этапа сбора внешних материалов.
Репозиторий: `vladimirkiyan1256-design/pqreadiness`, `HEAD` `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9` (ветка `feat/stage6-dependency-reporting`).
Документ создан как единственный untracked-файл; код, тесты, коммиты и публикации не менялись.

Цель этапа: по согласованному bounded source-review плану проверить по исходникам ограниченный набор
изменений в форках AI-security-инструментов, сгруппировать их в change families и оценить применимость
к архитектуре PQReadiness. После этого сбор внешних материалов прекращается; следующий шаг —
архитектурная спецификация AI Audit Runtime (без реализации).

## 1. Бюджет и происхождение кандидатов

| Параметр | План | Использовано |
|---|---|---|
| Первичный отбор (метаданные + diff) | ≤ 40 коммитов | 40 коммитов из 18 форков |
| Углублённый source review | ≤ 20 представительных коммитов | 14 коммитов |
| Файлов на представительный коммит | ≤ 5 | ≤ 5 |
| Семейств | целевой диапазон 8–10 | 10 (9 выше порога 3.5, 1 ниже) |

Происхождение кандидатов:

- короткий список 60 форков (`/tmp/ai-audit/tier3_shortlist.json`, Stage 3) и данные сравнения
  `/tmp/ai-audit/level3-compare-2026-12-31.json` — сохранённые метаданные и списки изменённых файлов;
- 40 отобранных коммитов распределены по направлениям: gates 5, sandbox 4, egress 4, evidence 4,
  auth 4, delegation 4, verification 4, detectors 4, reporting 4, prompts 3;
- полные патчи 40 коммитов получены через GitHub REST API `GET /repos/{fork}/commits/{sha}`;
- из 40 отобранных патчи неполные у двух: `syrex1013/ARTEX` `3578befd6c` (38 из 149 файлов без `patch`)
  и `renaesop/ARTEX` `9153102bc4` (1 из 28). Оба не продвинуты в углублённый review; неполные данные
  не трактуются как отсутствие механизма.

## 2. Дедупликация (три уровня)

1. **Точное совпадение нормализованного патча.** Сигнатура — sha256 по отсортированному списку
   `(имя файла, отсортированные добавленные строки, отсортированные удалённые строки)` из `files[].patch`.
   Результат по 40 коммитам: **0 пар-дубликатов**.
2. **Близкое совпадение.** Для пар с общими файлами — Jaccard множеств изменённых строк (общие файлы)
   ≥ 0.8. Результат: **0 пар**. Пересечение множеств изменённых файлов ≥ 0.6 найдено только для одной
   пары одного и того же форка: `Architect8989/ARTEX-RHODAWKAI` `ac6032133e` ↔ `f749f3a615`
   (6 общих файлов из 7 и 6) — это два последовательных коммита одного семейства F2, объединённых
   вручную в одну family card, а не межфорковое дублирование.
3. **Семантические кандидаты.** Похожие механизмы в разных проектах не объединяются автоматически.
   Зафиксированы как отдельные семейства/наблюдения: ограничение области (scope/allowlist) в F1
   (ARTEX) и F3 (software-agent-sdk), а также контекстные gate-механизмы в OpenHack (не продвинуты
   в детальный review). Каждое семейство ниже — самостоятельный кандидат.

Неполнота исходных данных Stage 3 (не менялась): у 9 форков история ограничена 250 коммитами, у 22 —
список файлов ограничен 300, 1754 коммита остались в heuristic-корзине «unclassified». Эти ограничения
переносятся и на данный обзор.

## 3. Оценка и статусы

Критерии (1–5): **S** — значимость для безопасности (35%), **A** — архитектурная применимость к
PQReadiness (30%), **N** — новизна механизма (20%), **V** — возможность проверить исходный код и
поведение (15%). `score = 0.35·S + 0.30·A + 0.20·N + 0.15·V`. Порог: ≥ 3.5.

Статусы:
- `verified` — прочитан исходный код на закреплённом SHA (патч/содержимое файла), поведение
  подтверждено конкретными строками; подтверждается поведение данного коммита, а не безопасность
  проекта в целом;
- `partially verified` — код прочитан частично или V < 3;
- `inconclusive` — патч или код надёжно не восстановимы.

| # | Семейство | Направление | Форк(и) | Представительный SHA | Файлов / строк | S | A | N | V | Score | Статус |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| F1 | Договор области (scope contract) + egress allowlist + глобальная остановка | gates | HackingByJT/ARTEX | `02b0ae730d67f106968e966669309b65a5b0758b` (+ `411108b677dcda524340d0ed99ad6f0cd43614b1`) | 17 (+500/−13); 3 (+73/−7) | 5 | 5 | 4 | 5 | 4.80 | verified |
| F2 | Fail-closed содержания PEP-каталогов (symlink, TOCTOU, диагностика) | sandbox | Architect8989/ARTEX-RHODAWKAI | `ac6032133ee583ee24499e03abff48069c1558ef` (+ `f749f3a61545ecf0c0bae6f1ae06c37a5f4568f7`) | 7 (+888/−26); 6 (+357/−49) | 5 | 5 | 4 | 5 | 4.80 | verified |
| F3 | Инфраструктурные egress-исключения и общий лимит endpoint'ов | egress | lyuwen/software-agent-sdk | `9cc232dddc439202a304ffbcb046f4a2a468560c` (+ `123eafa63069003c45f8d40309724c8ccac094c4`) | 2 (+77/−9); 1 (+14/−9) | 4 | 4 | 3 | 5 | 3.95 | verified |
| F4 | Привязка retest-вывода к версии доказательств (`evidence_version`) | evidence | barrier-networks/BARTEX | `0898ff1718c6b63edeb76a589e5a80ab5031348e` | 10 (+52/−35) | 4 | 4 | 4 | 5 | 4.15 | verified |
| F5 | Вход по display name для break-glass аккаунта | auth | dqxorg/chloe-sentinel | `df0e15d8987b146a05565b70fb5b7c873ed3c322` | 4 (+49/−2) | 3 | 2 | 2 | 5 | 2.80 | verified (ниже порога) |
| F6 | Ограничение зависшей async-делегации и публикация прогресса | delegation | ZME7777777/software-agent-sdk | `55c93d4b68ba2649073d53d6267ceab877b89d25` | 10 (+571/−14) | 4 | 4 | 4 | 5 | 4.15 | verified |
| F7 | Adversarial disprover pass для подтверждённых находок | verification | 24jov/RedHarness | `c837fe964043775eb121f1a7b1364e929c180852` | 24 (+641/−34) | 4 | 4 | 5 | 5 | 4.35 | verified |
| F8 | TypeFlow: числовая барьерная инференция + sink для variable-variable | detectors | Vozec/codeql-php | `3130bc8b324c078db8042bad76cc3688df23fe4b` (+ `368f83a468cdaaf7a700fecb50b383e4b3d08019`) | 1 (+75/−1); 2 (+42/−1) | 4 | 4 | 4 | 4 | 4.00 | verified |
| F9 | Изоляция login-браузера от ambient session headers | prompts | MathBorgess/OpenHack | `2f22603538635952c5ca686d7d4eac68af0b7407` | 4 (+157/−13) | 4 | 3 | 3 | 5 | 3.65 | verified |
| F10 | Ужесточение triage-ready отчётов и контроль PoC-скриптов | reporting | MathBorgess/OpenHack | `fc976baa845ebb24a9fac102556ae7a7e5a43b64` | 15 (+507/−69) | 4 | 3 | 3 | 5 | 3.65 | verified |

Выше порога 3.5: **9 семейств** (F1–F4, F6–F10). Ниже порога: **F5** (2.80) — изменение ослабляет
предположение об однозначности имени пользователя при входе и скорее является риском, чем защитным
механизмом; оставлено в таблице как проверенный отрицательный результат. Целевой диапазон 8–10
не заполнялся искусственно.

## 4. Family cards

### F1. Договор области (scope contract), egress allowlist и глобальная остановка

- Проект: `HackingByJT/ARTEX` (форк `Autumn-27/ARTEX`). Коммиты: `02b0ae730d67f106968e966669309b65a5b0758b`
  (2026-12-15, EAdamesJ, «Fase 2: autorización dura (contrato de alcance, allowlist egress, parada global)»);
  `411108b677dcda524340d0ed99ad6f0cd43614b1` (2026-12-15, EAdamesJ, тот же механизм для MCP-инструмента).
- Файлы и строки: `server/scope_contract.go` (новый, 217 строк), `server/server.go` (hunks у `:888`, `:2008`,
  `:2037`, `:2119`), `docs/es/autorizacion-dura.md`, `server/scope_contract_test.go`; во втором коммите
  `cmd/artex-mcp-server/main.go` (hunks у `:196`, `:284`, `:307`).
- Изменённое поведение (по коду):
  - `POST /api/tasks` принимает `scope_contract` (`nombre`, `autorizado_por`, `vence` RFC3339, `objetivos`,
    `rutas_permitidas`, `acciones_prohibidas`, `max_peticiones_por_segundo`); `validate` проверяет
    непустые поля, будущую дату `vence`, неотрицательный лимит и форму целей
    (`scopeRowForObjetivo`: IP, CIDR, домен, `*.домен`; мусор отклоняется).
  - `checkMentionedHosts` извлекает URL и IP из `Description + Goal` и отклоняет задачу (400), если
    упомянутый хост не покрыт `allowsHost` (точное имя, поддомен, `*.суффикс`, IP, CIDR).
  - При наличии контракта принудительно выставляются `TargetGate = true` и `Turbo = false`
    (`server/server.go`, hunk `:2037`), цели регистрируются как строки operator scope через
    `AddOperatorScope` (та же allowlist, что использует egress песочницы), `applyScopeContract` пишет
    событие активности `scope_contract` с автором и утвердившим.
  - `ARTEX_REQUIRE_SCOPE_CONTRACT=1` делает контракт обязательным (400 без него).
  - `POST /api/tasks/stop-all` (`stopAllTasks`) ставит на паузу все нетерминальные задачи, пишет событие
    `stop_all` и возвращает `{paused, skipped, by}`.
  - MCP-инструмент `artex_create_task` пробрасывает `scope_contract` в API без собственной валидации
    (сервер — единственный источник проверки).
- Проблема безопасности: прямая проверка области до запуска задачи и принудительное включение target gate;
  единая allowlist для декларации и egress; глобальный kill switch.
- Риски/регрессии: `scopeRowForObjetivo` не поддерживает wildcard по TLD и пути; `allowsHost` сопоставляет
  только hostname (пути из `rutas_permitidas` не участвуют в проверке упомянутых URL); `stop-all` доступен
  любому `perm.Authenticated` (в коде маршрута нет отдельной роли); ошибка регистрации scope возвращает
  400 уже после создания задачи (порядок: проверка → создание → `applyScopeContract` → `launchTask`).
- Применимость к PQReadiness: паттерн трёхуровневой авторизации сканирования (что разрешено, до каких
  пределов, до какого времени) и аварийной остановки — прямо переносим для оркестрации сканов/агентов.
- Статус: `verified` (код прочитан).
- Patch-equivalence: два коммита одного форка, один механизм (API + MCP-клиент); с F3 — семантически
  близок по цели (ограничение egress), но не дубликат (другой проект, другой слой).

### F2. Fail-closed содержания PEP-каталогов

- Проект: `Architect8989/ARTEX-RHODAWKAI`. Коммиты: `ac6032133ee583ee24499e03abff48069c1558ef`
  (2026-12-31, Z CLI) и `f749f3a61545ecf0c0bae6f1ae06c37a5f4568f7` (2026-12-31, Z CLI, polish).
- Файлы и строки: `sandbox/pep_dirs.go` (hunks у `:41-98`, `:147+`), `sandbox/docker.go` (hunks у
  `:waitPEPHealthy`), `sandbox/pep_dirs_test.go`, `sandbox/pep_health_wait_test.go`, `server/task_llm.go`
  (переработка 429-retry, +197/−4) и тесты.
- Изменённое поведение:
  - `chmodPEPDir`: symlink отклоняется по `Lstat` (fail closed, «refusing symlinked PEP state dir»),
    не-каталог отклоняется; в polish-коммите один `pepLstat` питает все решения (устранение окна
    TOCTOU между проверкой symlink и чтением mode/owner); для приватного режима (0700) совместимы
    только режимы с сохранёнными owner rwx и нулевыми group/world битами; при ошибке `chmod` ошибка
    содержит текущий режим, требуемый режим, owner uid, `PEPUID` и uid раннера.
  - `waitPEPHealthy`: диагностируемые fail-closed ошибки при выходе PEP, прерывании контекста,
    истечении дедлайна (в polish — «parent-deadline verdict» и границы для 429).
- Проблема безопасности: состояние PEP (приватный ключ CA, hash-chained audit ledger) не должно
  выходить за пределы runner-local дерева `_pep`; symlink-атака и TOCTOU — классические векторы обхода
  контейнерного/каталожного разделения.
- Риски/регрессии: изменения затрагивают и `server/task_llm.go` (rate limit ретраев) — в карточке не
  разбирается детально, т.к. относится к устойчивости, а не к границе безопасности; усиление строгости
  может ломать существующие развёртывания с нестандартными владельцами каталогов.
- Применимость к PQReadiness: образец fail-closed проверки путей и режимов для временных/рабочих
  каталогов агентов и sandbox-процессов; диагностика с uid/режимом — хороший шаблон сообщения.
- Статус: `verified` (код прочитан; полировка Lstat-дисциплины подтверждена diff'ом).
- Patch-equivalence: две пары коммитов одного форка с пересечением файлов 6/7 — одна семья F2.

### F3. Инфраструктурные egress-исключения и общий лимит endpoint'ов

- Проект: `lyuwen/software-agent-sdk` (OpenHands SDK). Коммиты: `9cc232dddc439202a304ffbcb046f4a2a468560c`
  (2026-12-12, Lyuwen Fu) и `123eafa63069003c45f8d40309724c8ccac094c4` (2026-12-12, Lyuwen Fu).
- Файлы и строки: `openhands-workspace/openhands/workspace/docker/network_policy.py` (hunks у
  `:115-176`), `openhands-workspace/openhands/workspace/docker/egress_runtime.py` (hunks у `:325`),
  `tests/workspace/test_network_policy.py`.
- Изменённое поведение:
  - В `WorkspaceNetworkPolicy` добавлено поле `infrastructure_endpoints`, которое не меняет `mode`;
    `public` с такими endpoint'ами запрещён (валидатор), общий предел `MAX_ENDPOINTS` считается как
    `len(allowed_endpoints) + len(infrastructure_endpoints)`, иначе `ValueError("too many endpoints: ...")`.
  - `resolved_endpoints`: для `no-network` сохраняются baseline + инфраструктурные, для
    `strict-no-network` — только инфраструктурные (baseline не добавляется), `public` — пусто.
  - `egress_runtime.py`: сайдкар egress может работать без опубликованного host-порта (проверка
    `extra_ports requires a published host_port`), что позволяет runner'у обойтись одним точным
    инфраструктурным endpoint'ом (например, rollout-manager proxy).
- Проблема безопасности: явное разделение пользовательских и инфраструктурных исключений egress
  с сохранением семантики `no-network`/`strict-no-network` и одним бюджетом на количество endpoint'ов.
- Риски/регрессии: инфраструктурные endpoint'ы — доверенное дополнение к политике; ошибка в классификации
  (что является инфраструктурой) может расширить доступ. В `strict-no-network` сайдкар получает ровно
  один endpoint, но без baseline.
- Применимость к PQReadiness: модель политики сетевого доступа агентов/сканеров (доверенные
  инфраструктурные направления отдельно от пользовательских, общий лимит) полезна для архитектурной
  спецификации.
- Статус: `verified`.
- Patch-equivalence: два коммита одного автора/дня в одном пакете; второй — точечное дополнение
  (`egress_runtime.py`) к первому; рассматриваются как одна семья.

### F4. Привязка retest-вывода к версии доказательств

- Проект: `barrier-networks/BARTEX`. Коммит: `0898ff1718c6b63edeb76a589e5a80ab5031348e`
  (2026-12-30, Jordan Craig, «Bind analyst retest conclusions to the reviewed evidence version»).
- Файлы и строки: `db/finding_retests.go` (hunk `:30-50`), `db/manual_retest.go` (hunks `:44-70`),
  `db/finding_followup.go` (hunks `:162-172`, `:249-255`), `report/clientreport.go` (hunks `:51-55`,
  `:144-155`), `report/clientreport_tmpl.go`, `server/report_client.go`, `docs/assessment-coverage.md`.
- Изменённое поведение:
  - `RecordManualRetest` читает `evidence_version` из `findings` и сохраняет его в
    `snapshot.evidence_version`; также запрещает наблюдение раньше создания находки («the retest
    observation predates the finding»).
  - `ListFindingFollowups`: если в snapshot есть `reviewed_by` и `evidence_version` отличается от
    текущего `findings.evidence_version`, `finished_at` последнего retest маскируется в NULL.
  - `SaveFindingFollowup`: closure retest считается действительным только при совпадении
    `evidence_version` (условие в SQL).
  - `server/report_client.go` вычисляет `EvidenceChanged` (`IS DISTINCT FROM`), `clientreport.go`
    передаёт флаг в `retestReference`, `latestInconclusive` включает `EvidenceChanged`, шаблон выводит
    «The finding evidence has changed since this review.».
- Проблема безопасности: не позволять старому подтверждению/закрытию опираться на устаревшие
  доказательства; версия доказательств становится частью контракта retest/closure.
- Риски/регрессии: старые retest-записи без `snapshot.reviewed_by`/`evidence_version` трактуются
  fail-closed только там, где условие явно проверяет наличие `reviewed_by`; нужно проверить миграцию
  существующих записей (в коммите не видно).
- Применимость к PQReadiness: прямая аналогия с `evidence_id`/версиями доказательств и снятием
  подтверждения при изменении артефакта; хороший пример «версия — часть инварианта».
- Статус: `verified`.
- Patch-equivalence: один коммит; уникален.

### F5. Вход по display name для break-glass аккаунта (ниже порога)

- Проект: `dqxorg/chloe-sentinel`. Коммит: `df0e15d8987b146a05565b70fb5b7c873ed3c322`
  (2026-12-29, Imaduddin Haris, «fix(auth): accept the display name for the break-glass account»).
- Файлы и строки: `db/users.go` (hunk `:172-196`), `server/auth.go` (hunks `:371`, `:1241-1248`),
  `reset-password.sh`, тесты.
- Изменённое поведение: `GetUserByUsernameOrDisplayName` сначала ищет по username, затем по
  `lower(display_name)=lower($1) ORDER BY id LIMIT 1`; `login` вызывает новый метод; пароль по-прежнему
  обязателен (bcrypt-проверка остаётся).
- Проблема безопасности / риск: заявленный мотив — оператор вводит отображаемое имя («Chloe Sentinel»)
  вместо логина «CHLOE-SENTINEL». При этом в коде нет ограничения уникальности `display_name` и нет
  привязки алиаса только к break-glass аккаунту: любой пользователь с совпадающим display_name может
  перехватить вход (LIMIT 1 по id), а знание отображаемого имени (публичного) становится достаточным для
  адресации учётной записи. Это ослабляет предположение об однозначности имени при аутентификации.
- Применимость к PQReadiness: скорее антипаттерн для спецификации (не допускать неоднозначных
  идентификаторов входа; алиасы — только при явной уникальности).
- Статус: `verified`; score 2.80 < 3.5 — в положительный набор не входит.
- Patch-equivalence: один коммит; уникален.

### F6. Ограничение зависшей async-делегации и публикация прогресса

- Проект: `ZME7777777/software-agent-sdk`. Коммит: `55c93d4b68ba2649073d53d6267ceab877b89d25`
  (2026-12-26, mengen.zheng, «fix(task): bound stalled async delegation and publish native child progress»).
- Файлы и строки: `openhands-tools/openhands/tools/task/execution.py` (новый, 189 строк),
  `openhands-sdk/openhands/sdk/conversation/impl/local_conversation.py` (hunks `:5-40`),
  `openhands-sdk/openhands/sdk/event/task_progress.py`, `openhands-tools/openhands/tools/task/execution.py`,
  TS-клиент и `server_details_router.py`.
- Изменённое поведение (по `execution.py`):
  - исполнение scoped на один native Task-вызов в асинхронном родителе; фоновый поток с отдельным
    contextvar/loop; периодическая публикация progress-событий в родительскую беседу;
  - при отсутствии прогресса `IDLE_SECONDS = 600` — зависшая делегированная работа ограничивается;
  - отмена с `CANCEL_GRACE_SECONDS = 5`, затем принудительное завершение; финальный итог публикуется
    только явным путём; ошибки дочернего запуска транслируются в родителя (`tool_failed`, `error`).
- Проблема безопасности/надёжности: неконтролируемо висящая дочерняя сессия больше не блокирует
  родителя и не оставляет «тихих» успехов; прогресс и итог имеют явный контракт.
- Риски/регрессии: отмена по бездействию может прерывать легитимно долгие операции без прогресс-событий;
  порог 600 с захардкожен.
- Применимость к PQReadiness: паттерн ограничения времени жизни подзадач агентов и явного контракта
  отмены/итога — релевантен для оркестрации LLM-агентов.
- Статус: `verified`.
- Patch-equivalence: один коммит; уникален.

### F7. Adversarial disprover pass для подтверждённых находок

- Проект: `24jov/RedHarness`. Коммит: `c837fe964043775eb121f1a7b1364e929c180852` (2026-12-26, 24jov,
  «feat(pentest): adversarial disprover pass (v0.5.0)»).
- Файлы и строки: `src/harnesses/pentest/engine/src/ph4/disprove.py` (новый, 174 строки),
  `src/harnesses/pentest/engine/src/ph4/pentest.py` (hunks у `:265+` и место вызова disprover),
  `src/harnesses/pentest/engine/src/ph4/engagement.py`, `report.py`, тесты.
- Изменённое поведение:
  - отдельный агент-«disprover» получает подтверждённую валидатором находку и пытается её опровергнуть
    свежими запросами (публичные данные, тот же аккаунт/тенант, статические данные, намеренное поведение,
    эхо значения, артефакт сессии);
  - три вердикта `upheld` / `disproved` / `inconclusive`; только `disproved` с конкретным benign-объяснением
    удаляет находку из отчёта (переносит в `rejected`); `upheld` оставляет, `inconclusive` ничего не меняет;
  - в `pentest.py` сбой disprover'а трактуется fail-open («a broken disprover never rejects or loses a
    finding»), disprover не переписывает находку; опция включается только по engagement (`disprove=False`
    по умолчанию, см. тесты).
- Проблема безопасности: снижение false positive в подтверждённых находках через состязательную проверку,
  без потери находок при сбоях.
- Риски/регрессии: дополнительные вызовы модели и запросы к цели; стоимость; при включении опции
  возможна задержка отчёта.
- Применимость к PQReadiness: паттерн второго независимого проверяющего для подтверждённых
  vulnerabilities/находок детекторов (в т.ч. в Verification Engine), с явным контрактом «удаляет только
  доказанное опровержение».
- Статус: `verified`.
- Patch-equivalence: один коммит; уникален.

### F8. TypeFlow: числовая барьерная инференция и sink для variable-variable

- Проект: `Vozec/codeql-php`. Коммиты: `3130bc8b324c078db8042bad76cc3688df23fe4b` (2026-08-08, Vozec,
  TypeFlow numeric inference) и `368f83a468cdaaf7a700fecb50b383e4b3d08019` (2026-08-08, Vozec,
  ternary-whitelist + variable-variable FN).
- Файлы и строки: `php/ql/lib/codeql/php/security/FlowSources.qll` (hunks `:1333-1412`, `:1568-1576`;
  во втором коммите `:1178-1210`), `php/ql/src/Security/VariableInjection.ql` (hunks `:13-38`).
- Изменённое поведение:
  - `producesNumericValue(Expr e)` — рекурсивный предикат: числовые/bool-литералы, касты
    `int|float|double|real|bool`; арифметические и бинарные операции, возвращающие число/bool (конкатенация
    `.` исключена); унарные `- + ~ !`; курированный список `numericBuiltin` (count, strlen, intval,
    array_sum, preg_match и т.д.; намеренно исключены `max/min/dechex/gettype`); скобки; тернарный
    оператор при числовых обеих ветвях; phpBB-акцессоры `variable/untrimmed_variable/request_var` с
    числовым default (не пересекает DB-fetch: `variable('x', $row['id'])` остаётся tainted);
  - `NumericValueSanitizer extends Sanitizer` регистрируется как `isNumericValueBarrier`, тем самым
    численное значение становится общим барьером для инъекций, при этом барьер виден и access-control
    анализу (IDOR не подавляется);
  - `TernaryWhitelistBarrier`: THEN-ветвь `in_array($x, <constant array>) ? $x : $default` (или
    sanitizer-guard) очищает только проверенное значение при совпадении access path;
  - в `VariableInjection.ql` добавлен sink: `$$name = …` / `${$name} = …` — выражение имени в
    `DynamicVariableName` (CWE-621, mass assignment через перезапись существующей переменной).
- Проблема безопасности: систематическая замена ad-hoc числовых барьеров общим правилом и закрытие
  false negative по variable-variable инъекции.
- Риски/регрессии: расширение списка numericBuiltin требует ручной поддержки; эвристика «число не несёт
  payload» приемлема для строковых sink'ов, но не для числовых IDOR — что учтено сохранением
  `isNumericValueBarrier`; качество правила подтверждено только чтением QL-кода (CodeQL CLI в обзоре
  не запускался).
- Применимость к PQReadiness: для детекторов на основе AST/потоков данных — подход «свойство выражения
  (тип/форма результата) как барьер» и учёт access-control при барьерах; полезно для архитектурной
  спецификации модуля detectors.
- Статус: `verified` (V = 4: код прочитан, исполнение не проверялось).
- Patch-equivalence: два коммита одного форка/дня/файла, разные подмеханизмы, объединены в одну семью
  по общему слою (QL-барьеры в FlowSources.qll); не дубликаты.

### F9. Изоляция login-браузера от ambient session headers

- Проект: `MathBorgess/OpenHack`. Коммит: `2f22603538635952c5ca686d7d4eac68af0b7407`
  (2026-12-27, MathBorgess).
- Файлы и строки: `src/harnesses/pentest/engine/src/ph4/assets/session_login.py` (hunks `:563-600`,
  `:818-822`), `src/harnesses/pentest/engine/src/ph4/pentest.py` (hunk `:265-286`),
  `tests/test_auth_diff.py`, `tests/test_session_login.py`.
- Изменённое поведение:
  - перед OTP-шагом снимается снимок уже наблюдённых auth-заголовков; после отправки OTP «свежими»
    считаются только заголовки, появившиеся после `otp_submit_idx`, и только если присутствует новый
    primary auth header, отсутствовавший в снимке; иначе список пуст;
  - `open_page` выставляет `OPENHACK_NO_SESSION_AUTH=1`, отключая ранее инжектированные ambient-заголовки
    внутри login-браузера (маркер `X-OpenHack-Engagement` сохраняется);
  - `_resolve_endpoint_url(base, raw)` корректно разрешает абсолютные, корневые (`/api/me`) и
    относительные маршруты и отбрасывает шаблоны вида `/users/{id}`;
  - тесты: повторный логин с «протухшим» токеном от предыдущей сессии не пропускает Stage 2 SMS и
    захватывает только новый токен.
- Проблема безопасности: старый ambient-токен мог дать ложное срабатывание «сессия получена» и
  пропустить многофакторный этап; изоляция login-браузера закрывает этот класс.
- Риски/регрессии: логика «свежести» опирается на эвристику ключевых заголовков
  (`_PRIMARY_AUTH_HEADERS`); маршруты с путями при разрешении относительных URL требуют аккуратности
  (тесты покрывают `/api/me`, `/v2/orders`, `profile`).
- Применимость к PQReadiness: паттерн изоляции состояния браузера/сессии для инструментов проверки и
  «свежести» артефактов аутентификации — релевантно для агентов с браузерными инструментами.
- Статус: `verified`.
- Patch-equivalence: один коммит; уникален.

### F10. Ужесточение triage-ready отчётов и контроль PoC-скриптов

- Проект: `MathBorgess/OpenHack`. Коммит: `fc976baa845ebb24a9fac102556ae7a7e5a43b64`
  (2026-12-27, MathBorgess).
- Файлы и строки: `src/harnesses/pentest/engine/src/ph4/guardrails.py` (hunk `:395-415`),
  `src/harnesses/pentest/engine/src/ph4/poc.py` (hunks `:15-50`, `:60-120`, `:214-284`),
  `src/harnesses/pentest/engine/src/ph4/validate.py` (hunks `:82-160`), `loop.py` (hunks `:306-356`),
  `pentest.py` (hunk `:835-886`), `report.py`, SKILL.md (`finding-evidence`, `report-writing`), web и тесты.
- Изменённое поведение:
  - `audit_poc_script(source, finding)` — статический контроль PoC: отклоняет control-ветви bash/python,
    которые выходят с ненулевым кодом без HTTP/сетевого запроса; для state-changing заявлений
    (delete/remove/modify/update/create/revoke) отклоняет одношаговый скрипт, проверяющий только HTTP 200
    без проверки состояния до/после или тела ответа; вызывается из `check_script` до запуска скрипта;
  - `guardrails.py`: `redact_secrets` дополнительно вычищает внутренние флаги/переменные
    (`OPENHACK_NO_SESSION_AUTH`, `CURL_HOME=...openhack...`, `X-OpenHack-No-Session`), тестовые
    worker-токены/метки и упоминания операторского mailbox, заменяя их нейтральными формулировками;
  - `validate.py`: в схему вердикта добавлены `title` и `description`, в промпт — правила
    «STATE-CHANGE PROOF RULE» (без подтверждения изменения состояния — не подтверждать state change) и
    «TRIAGER-CLEAN WRITING RULE» (без внутренних имён и путей);
  - `loop.py`: `description` стал опциональным полем находки; `pentest.py` (`finding_entry`,
    `_normalize_steps`) нормализует шаги воспроизведения и подставляет очищенный title/description в
    отчёт.
- Проблема безопасности: не допускать в отчёт «доказательства», основанные на голом HTTP 200 или
  заглушках control-ветви, и не утекать внутреннюю инфраструктуру тестов в triage-отчёт.
- Риски/регрессии: статические regex-проверки PoC могут давать ложные отказы на нестандартных
  скриптах; sanitize-редирект может скрывать важные для воспроизведения детали, если они попали в
  отчёт по ошибке.
- Применимость к PQReadiness: для Verification Engine важны оба паттерна — механический gate качества
  PoC/доказательства и очистка отчёта от внутренних артефактов стенда.
- Статус: `verified`.
- Patch-equivalence: один коммит; уникален.

## 5. Кандидаты, не продвинутые в углублённый review

Отсеяны на первичном отборе (не входят в 10 семейств; приводятся с причиной):

- `syrex1013/ARTEX` `3578befd6c` (149 файлов, 38 без patch) — неполный патч, статус `inconclusive`;
- `renaesop/ARTEX` `9153102bc4` (28 файлов, 1 без patch) — неполный патч, в т.ч. крупный iOS-клиент;
- `rickqi/ARTEX` `b04f3b4b72` — только SKILL.md (документация);
- `Merovea/joern` `3a746aa890` (+2/−1), `8dbb774dcc` (в основном docs) — незначительный объём;
- `GiggleHacks/ARTHEHX` `59e70f650f` — точечный regex-фикс (37 строк), по значимости ниже порога;
- `mbelsis/ARTEX` `92b9696e71` — пул адресов Docker-сети (855 строк) — не продвинут из-за бюджета;
- `Pyromind-Dynamics/software-agent-sdk` `4fee925d76`, `1c150a3e1c` — bwrap/namespace и subagent
  support — не продвинуты из-за бюджета;
- `renaesop/ARTEX` `6162f24eed` — mobile token auth — не продвинут;
- `shaoyifei96/OpenHands` `c8acfb11f7`, `b8a2320f6f` — делегирование; пересекается с F6 по смыслу, но
  другой проект/механизм; не продвинут (семья F6 уже представлена);
- `barrier-networks/BARTEX` `2459f33b2a`, `f14f69d82f` — крупные изменения (97 и 22 файла), в т.ч.
  engagement-авторизация; не продвинуты из-за бюджета (F4 уже представляет BARTEX);
- `Vozec/codeql-php` `7896364ae8` — три red-team фикса, не продвинут (F8 уже представляет проект);
- `dqxorg/chloe-sentinel` `fc0278737e` — методология black-box (скрипты/docs); не продвинут;
- `wxcvm/ARTEX` `ec84c1ef70` — terminal task teardown и budget epochs; не продвинут;
- `MathBorgess/OpenHack` `dc42327b3e`, `9ab3d71605`, `af6dea37ff`, `d7cfe1eba6`, `9304b98165`,
  `e4d42be25b`, `6a015ea14e`, `bd54a7ea8f`, `ecc78f0882` — крупные gate/evidence/report изменения;
  F9 и F10 уже представляют проект, остальные не продвинуты из-за бюджета 40/20.

Неполные патчи этих кандидатов не означают отсутствия механизма; для будущих раундов они остаются
кандидатами, если появятся новые свидетельства.

## 6. Stage 2 (hidden-check изменения) — статус, не открывался повторно

Четыре изменения, сделанные в Stage 2 после hidden acceptance check, уже полностью просмотрены в
предыдущем этапе (это не выборочная проверка):

- `tests/test_p1c_process_isolation.py`, `pqreadiness/harness.py` (docstring/контракт),
  `tests/test_git.py`, `tests/test_llm.py` — история: `eb87228` (первые три), `ed4aad4` (последний);
- подтверждённый прогон: `70 passed` относится только к трём тестовым файлам
  (`tests/test_p1c_process_isolation.py`, `tests/test_git.py`, `tests/test_llm.py`), а не ко всему suite;
- отдельный backlog item: слабая проверка в `tests/test_llm.py:161`;
- три пробела в контрактной документации: семантика memory cap, HEAD-only git history, политика
  согласия LLM.

Без новых свидетельств эти четыре изменения не переоткрываются. В текущем обзоре ничего в них не
менялось.

## 7. Наблюдения для архитектуры PQReadiness

Без проектирования реализации, только выводы, пригодные для спецификации:

1. **Жёсткая авторизация области и kill switch** (F1): контракт с целями, сроком и подписантом,
   принудительное включение ограничительных режимов и глобальная пауза; единый источник allowlist для
   декларации и egress.
2. **Fail-closed работа с путями и владельцами** (F2): отказ от symlink, один `Lstat` на все решения,
   диагностика uid/режима; применимо к рабочим каталогам агентов и sandbox-процессов.
3. **Сетевые политики с явными инфраструктурными исключениями** (F3): отдельное поле для
   инфраструктурных endpoint'ов, сохранение семантики `no-network`/`strict-no-network`, общий лимит.
4. **Версия доказательств как инвариант** (F4): retest/closure/отчёт должны сверять версию
   доказательств и инвалидировать устаревшие подтверждения.
5. **Однозначность идентификаторов входа** (F5, отрицательный пример): не вводить неоднозначные
   алиасы (display name) без уникальности и привязки к конкретной учётной записи.
6. **Ограничение времени жизни подзадач** (F6): inactivity-timeout, явная отмена с grace-периодом и
   контракт публикации прогресса/итога.
7. **Независимый состязательный проверяющий** (F7): disprover для подтверждённых находок, удаление
   только по доказанному benign-объяснению, fail-open при сбое проверяющего.
8. **Свойства выражений как барьеры в детекторах** (F8): анализ формы/типа результата как барьер,
   с сохранением видимости для access-control анализа; обработка variable-variable sink.
9. **Изоляция окружения аутентификации** (F9): login-браузер без ambient-сессий, учёт только «свежих»
   заголовков после OTP-шага.
10. **Механический контроль доказательств и очистка отчёта** (F10): статический аудит PoC на заглушки и
    голый HTTP 200 для state-changing заявлений; редактирование внутренних артефактов стенда.

## 8. Ограничения

- Первичный отбор — 40 коммитов из 18 форков; это не полное покрытие 60 shortlisted форков и не
  исчерпывающая выборка по 4127 строкам коммитов Stage 3.
- У 9 форков история ограничена 250 коммитами, у 22 — список файлов 300; 1754 коммита остались в
  heuristic-корзине «unclassified» прошлого прохода.
- Два из 40 отобранных коммитов имеют неполные патчи (`syrex1013/ARTEX` `3578befd6c` — 38 файлов;
  `renaesop/ARTEX` `9153102bc4` — 1 файл); они не продвинуты.
- Дедупликация: точных и near-дубликатов не найдено; семантическое объединение выполнялось только
  вручную (и не выполнялось для межфорковых кандидатов).
- Статус `verified` означает подтверждение поведения конкретного коммита по прочитанному исходному
  коду на закреплённом SHA; он не означает аудита проекта в целом. Для F8 QL-правила не исполнялись
  (CodeQL CLI не запускался), поэтому V = 4.
- Исходные файлы вне патчей (например, полные файлы на SHA через Contents API) отдельно не
  запрашивались, кроме случаев, где новый файл целиком присутствует в патче
  (`scope_contract.go`, `disprove.py`, `execution.py`).

## 9. Решение о завершении этапа

Сбор внешних материалов на этом завершается. Дальнейшие действия — архитектурная спецификация AI Audit
Runtime на основе этого обзора и ранее согласованных границ (findings[] и dependencies[] — раздельные
наборы; unknown вместо доказанного отсутствия; отказ от реализации на данном этапе). Исправления
формулировок Stage 4 и backlog, публикация любых документов и открытие новых внешних исследований
требуют отдельных решений.
