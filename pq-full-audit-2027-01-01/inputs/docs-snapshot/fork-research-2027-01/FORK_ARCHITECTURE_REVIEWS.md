# FORK_ARCHITECTURE_REVIEWS — Stage 2

Дата исследования: **2027-01-01**.
Исторический snapshot: **2026-12-31** (SHA закреплены в Stage 1, §8 `FORK_RANKING_AND_SELECTION.md`).
Статус: **Stage 2 завершён; Stage 3, Stage 4 и Stage 5 не начаты**.
Основание: отдельное разрешение пользователя на Stage 2; документ Stage 1 остаётся без изменений.

## 0. Границы Stage 2 и метод

Что сделано в этом этапе:

- Разобраны **все 15 Selected** из §8 `FORK_RANKING_AND_SELECTION.md` на их закреплённых commit SHA.
- Чтение только исходников и метаданных через GitHub REST API и `raw.githubusercontent.com` (read-only, по 15 pinned SHA).
- Сторонний код **не запускался**, тесты **не запускались**, зависимости не устанавливались, ничего не собиралось.
- Существующие файлы, `evidence/` и документ Stage 1 не изменялись. Создан только этот файл.

Какие данные запрошены (2027-01-01, токен из Vault, наружу не выводился):

| Запрос | Назначение |
|---|---|
| `GET /repos/{owner}/{repo}` | `parent`, `license`, `stargazers_count`, `archived`, `pushed_at`, `default_branch` |
| `GET /repos/{owner}/{repo}/commits/{pinned_sha}` | HTTP 200, совпадение `sha`, дата коммита, сообщение |
| `GET /repos/{owner}/{repo}/git/trees/{pinned_sha}?recursive=1` | полный список путей (`truncated=false` у всех 15) |
| `GET raw.githubusercontent.com/{owner}/{repo}/{pinned_sha}/{path}` | содержимое конкретных файлов на закреплённом SHA |
| `GET /repos/{owner}/{repo}/compare/{family_commit}...{pinned_sha}` | связь с коммитами F-семейств из `SOURCE_REVIEW_CHANGE_FAMILIES.md` |

Все 15 запросов `commits/{pinned_sha}` вернули HTTP 200 и SHA, совпадающий с §8 Stage 1.

Соглашение обозначений в этом документе:

- `path:line` — путь в репозитории форка и номер строки **на pinned SHA** (то есть на файле, полученном по URL с этим SHA).
- **verified** — утверждение подтверждено чтением указанного файла на pinned SHA.
- **not-run** — тесты/поведение не запускались; выводы сделаны только по тексту кода.
- «не найдено в прочитанном» — утверждение ограничено прочитанными файлами; это не заявление об отсутствии во всём репозитории.

## 1. Сводная таблица 15 Selected

| # | Форк | Pinned SHA | Семейство / F | Лицензия (файл) | Главные механизмы на pinned SHA | Вердикт Stage 2 |
|---:|---|---|---|---|---|---|
| 1 | `HackingByJT/ARTEX` | `3dddf15d32f16498ed982a022084911214ba01ce` | ARTEX / F1 | AGPL-3.0 (`LICENSE`) | контракт области с одобрением оператора, evidence pack с хеш-цепочкой, quality-отчёт | приоритет: границы и evidence; есть дефекты |
| 2 | `Architect8989/ARTEX-RHODAWKAI` | `a647d39a6bb2d70ecd3ff6d698a2010e7dabe7d8` | ARTEX / F2 | AGPL-3.0 (`LICENSE`) | fail-closed каталоги PEP: `Lstat`, symlink, владелец, chmod-before-chown, диагностика health-wait | приоритет: эталон fail-closed путей |
| 3 | `24jov/RedHarness` | `1a6dcfc96e88ac8f5f74acd0acacda227575c4fe` | OpenHack / F7 | AGPL-3.0 (`LICENSE`) | состязательный disprover-проход (3 вердикта, по умолчанию выключен) | приоритет: идея поведения, не код |
| 4 | `barrier-networks/BARTEX` | `553ec84668455bb08b0574c00c7e6b425f9bc479` | ARTEX / F4 | AGPL-3.0 (`LICENSE`) | привязка цитаты к перечитанному доказательству, декодирование Content-Encoding, fail-closed | приоритет: evidence binding |
| 5 | `ZME7777777/software-agent-sdk` | `7cdbd9e80fdcefef4bbe14bd148e6259a70b99a6` | SDK / F6 | MIT (`LICENSE`) | живой прогресс делегирования, `child_task_id`, последовательная фиксация делегаций | приоритет: жизненный цикл субагента |
| 6 | `Vozec/codeql-php` | `448ec77f9d5286d38c20ecc5fa79bd58a4128432` | codeql / F8 | MIT (`LICENSE`) | TypeFlow-барьер числовых DB-колонок в PHP-анализе | фон: вне ядра PQReadiness |
| 7 | `lyuwen/software-agent-sdk` | `123eafa63069003c45f8d40309724c8ccac094c4` | SDK / F3 | MIT (`LICENSE`) | типизированная egress-политика, nftables-сайдкар, сверка подсетей, reconciliation | приоритет: egress allowlist |
| 8 | `MathBorgess/OpenHack` | `dc42327b3e0585c3a728ed3fa61c73c640407a62` | OpenHack / F9, F10 | AGPL-3.0 (`LICENSE`) | изоляция login-браузера, извлечение auth-заголовков, guardrails команд | приоритет: идеи; AGPL и общая линия с ARTEX |
| 9 | `Insider77Circle/REVENANT` | `0891decbb65519d9deee63a55a2c312c8cab5282` | ARTEX / новый | AGPL-3.0 (`LICENSE`) | governor gate над правками, бенчмарк-фальсификация, хеш-цепочка capsule/receipt, pinpack | приоритет: ledger/gate; найден разрыв инварианта |
| 10 | `alex-milla/ARTEX-BT` | `4cb5b8127dc53689345d7aebcd5114de0aa9d707` | ARTEX / новый | AGPL-3.0 (`build/LICENSE`) | coverage ledger с проверкой cited traffic, строгая схема fact_input, fingerprint находок, иерархический бюджет | приоритет: coverage-семантика; fail-open при отсутствии checker |
| 11 | `wxcvm/ARTEX` | `e2f197e852f61c2aaaa70a7f1435770f0d2c9421` | ARTEX / новый | AGPL-3.0 (`LICENSE`) | бюджеты прогона/инструментов, terminal reasons с подсказками, network-access tool, chainskel-verifier | приоритет: terminal reasons и бюджет |
| 12 | `mkilijanek/ARTEX` | `5f114ad4aa30707ce87c5dbae4000d3716a9c2fd` | ARTEX / новый | AGPL-3.0 (`LICENSE`) | проекция контекста запуска, `$ref`-дедупликация, cache-prefix split, единая точка создания сессии | приоритет: контекст и кеш; свежий коммит |
| 13 | `linminer/ARTEX070` | `644633240d6b17382cb7ed7fbf441cb3e12a1a16` | ARTEX / новый | AGPL-3.0 (`LICENSE`) | фоновая компакция холодных узлов, corpus advisor (closed list), bot checkpoint, coverage ledger | приоритет: компакция с liveness-recheck |
| 14 | `Pyromind-Dynamics/software-agent-sdk` | `14627a232e893997d8e6a014c9299de720a6741b` | SDK / новый | MIT (`LICENSE`) | workspace-sandbox с RLIMIT_AS/nproc, regex-политика запретов, реестр субагентов | приоритет: лимиты sandbox; старый pinned |
| 15 | `SmartManoj/Kevin` | `8d543adf107ad7a9abf986a21b24c88b81ac3c72` | OpenHands / новый | MIT (`LICENSE`) | Kubernetes runtime, pydantic-конфиг, remote runtime server | низкий: старый pinned, только конфиг-тесты |

Итог по составу: **10 AGPL-3.0** (все ARTEX-форки и оба OpenHack-форка) и **5 MIT** (три форка software-agent-sdk, codeql-php, OpenHands/Kevin). Лицензионный вывод — §2.

## 2. Лицензии

`LICENSE` в корне PQReadiness — проприетарный (`Copyright (c) 2026 Vladimir Kiyan. All rights reserved. PROPRIETARY AND CONFIDENTIAL.`). Поэтому:

- **AGPL-3.0 (10 из 15):** код копировать и производные работы распространять в проприетарном продукте нельзя без отдельного коммерческого разрешения правообладателя. Для этих проектов в Stage 2 фиксируются только **идеи поведения**, воспроизводимые собственным кодом (как уже сказано в спецификации для F7: «идея поведения, не код»). Открытое решение по AGPL — AD-13 в `AI_AUDIT_ARCHITECTURE_DECISIONS.md`; в этом документе оно не принимается.
- **MIT (5 из 15):** допускают адаптацию кода с сохранением уведомления о copyright и текста лицензии; перед любым переносом нужна файловая сверка и сохранение атрибуции. В Stage 2 код не переносился.

| Форк | Лицензия | Evidence на pinned SHA | Примечание |
|---|---|---|---|
| `HackingByJT/ARTEX` | AGPL-3.0 | `LICENSE` (корень) | — |
| `Architect8989/ARTEX-RHODAWKAI` | AGPL-3.0 | `LICENSE` (корень) | в дереве также `licenses/rhodawk-MIT/LICENSE` и `web/LICENSE` — отдельные компоненты; корневой `LICENSE` определяет основную лицензию |
| `24jov/RedHarness` | AGPL-3.0 | `LICENSE` (корень) | — |
| `barrier-networks/BARTEX` | AGPL-3.0 | `LICENSE` (корень) | — |
| `ZME7777777/software-agent-sdk` | MIT | `LICENSE` (корень) | — |
| `Vozec/codeql-php` | MIT | `LICENSE` (корень) | форк `github/codeql` |
| `lyuwen/software-agent-sdk` | MIT | `LICENSE` (корень) | — |
| `MathBorgess/OpenHack` | AGPL-3.0 | `LICENSE` (корень) | — |
| `Insider77Circle/REVENANT` | AGPL-3.0 | `LICENSE` (корень) | — |
| `alex-milla/ARTEX-BT` | **AGPL-3.0, но GitHub API отдаёт `NOASSERTION`** | `build/LICENSE` (корень репозитория — только `.gitignore`, `README.md`, `install.sh`) | лицензия лежит не в корне; автоматическое определение GitHub её не видит. Для комплаенса считать AGPL-3.0 по пути `build/LICENSE` |
| `wxcvm/ARTEX` | AGPL-3.0 | `LICENSE` (корень) | — |
| `mkilijanek/ARTEX` | AGPL-3.0 | `LICENSE` (корень) | — |
| `linminer/ARTEX070` | AGPL-3.0 | `LICENSE` (корень) | — |
| `Pyromind-Dynamics/software-agent-sdk` | MIT | `LICENSE` (корень) | внешняя зависимость `@anthropic-ai/sandbox-runtime` — лицензия не проверялась |
| `SmartManoj/Kevin` | MIT | `LICENSE` (корень) | — |

## 3. Семейства и происхождение (не считать независимыми подтверждениями)

| Семейство (upstream) | Selected-форки | Что это значит |
|---|---|---|
| `BaaRai/ARTEX` | HackingByJT, Architect8989, barrier-networks, REVENANT, alex-milla, wxcvm, mkilijanek, linminer (8) | общая кодовая база ARTEX; механизмы бюджета, coverage ledger, prompts и evidence переиспользуются между форками и не являются независимыми реализациями |
| `openhackai/OpenHack` | 24jov, MathBorgess (2) | общая база ph4; кроме того, OpenHack связан происхождением промптов/архитектуры с ARTEX (примечание 5 в AD-13) |
| `OpenHands/software-agent-sdk` | ZME7777777, lyuwen, Pyromind-Dynamics (3) | три независимых ветки одной SDK; расстояния от family-коммитов разные |
| `github/codeql` | Vozec (1) | форк CodeQL с PHP-подмножеством |
| `OpenHands/OpenHands` | SmartManoj (1) | форк старого OpenHands (2025-08) |

Связь с коммитами F-семейств (повторная проверка compare на 2027-01-01; `ahead` = коммитов после коммита семейства до pinned SHA, `behind` = 0 у всех):

| Форк | Коммит семейства | Сравнение с pinned SHA | Файлов в diff |
|---|---|---|---:|
| HackingByJT/ARTEX | `02b0ae730d67f106968e966669309b65a5b0758b` (F1) | ahead 11 | 45 |
| HackingByJT/ARTEX | `411108b677dcda524340d0ed99ad6f0cd43614b1` (F1) | ahead 6 | 19 |
| Architect8989/ARTEX-RHODAWKAI | `ac6032133ee583ee24499e03abff48069c1558ef` (F2) | ahead 6 | 19 |
| Architect8989/ARTEX-RHODAWKAI | `f749f3a61545ecf0c0bae6f1ae06c37a5f4568f7` (F2) | ahead 5 | 14 |
| barrier-networks/BARTEX | `0898ff1718c6b63edeb76a589e5a80ab5031348e` (F4) | ahead 27 | 75 |
| ZME7777777/software-agent-sdk | `55c93d4b68ba2649073d53d6267ceab877b89d25` (F6) | ahead 1 | 8 |
| lyuwen/software-agent-sdk | `9cc232dddc439202a304ffbcb046f4a2a468560c` (F3) | ahead 1 | 1 |
| lyuwen/software-agent-sdk | `123eafa63069003c45f8d40309724c8ccac094c4` (F3) | identical (pinned == коммит семейства) | 0 |
| 24jov/RedHarness | `c837fe964043775eb121f1a7b1364e929c180852` (F7) | ahead 5 | 22 |
| MathBorgess/OpenHack | `2f22603538635952c5ca686d7d4eac68af0b7407` (F9) | ahead 65 | 208 |
| MathBorgess/OpenHack | `fc976baa845ebb24a9fac102556ae7a7e5a43b64` (F10) | ahead 43 | 149 |
| Vozec/codeql-php | `3130bc8b324c078db8042bad76cc3688df23fe4b` (F8) | ahead 6 | 9 |
| Vozec/codeql-php | `368f83a468cdaaf7a700fecb50b383e4b3d08019` (F8) | ahead 22 | 16 |

Вывод по семействам: все `F`-механизмы, заявленные в `SOURCE_REVIEW_CHANGE_FAMILIES.md`, **присутствуют на pinned SHA** (проверено чтением файлов ниже). Все 15 репозиториев не archived на дату проверки.

## 4. Разбор по форкам

### 4.1. `HackingByJT/ARTEX` — F1 (входит в Selected как #1)

**Идентификация (pinned SHA `3dddf15d32f16498ed982a022084911214ba01ce`, коммит 2026-12-16T21:20:56Z, parent `BaaRai/ARTEX`, AGPL-3.0, 1 998 файлов в дереве).**

Прочитано на pinned SHA: `server/scope_contract.go` (217 строк), `server/scope_contract_test.go` (91), `server/server.go` (выборки вокруг точек вызова), `cmd/artex-mcp-server/main.go` (520), `cmd/artex-mcp-server/main_test.go` (205), `docs/es/autorizacion-dura.md`, `server/evidence_pack.go` (235), `server/evidence_pack_test.go`, `server/quality.go` (213), `server/local_mode.go` (223), `agent/filetools.go`, `LICENSE`.

**Механизмы (verified):**

- **M1. Контракт области (scope contract) с принудительным TargetGate.** `scopeContractReq.validate` (`server/scope_contract.go:49`) проверяет имя, `autorizado_por`, срок (`vence`), наличие цели и разрешённых хостов; `allowsHost` (`:97`) и `checkMentionedHosts` (`:133`) отбивают URL/IP вне контракта; `applyScopeContract` (`:161`) привязывает контракт к задаче и включает `target_gate`. Обязательность контролируется `scopeContractRequired` (`:41`). В MCP-сервере контракт требуется на входе (`cmd/artex-mcp-server/main.go`).
  - Что улучшает: формальный договор области до запуска действий, одобрение оператора и запрет на «вышедшие за цель» хосты.
  - Чего у PQReadiness пока нет: единого объекта договора для сканируемых целей в `pqreadiness/scope.py` (сейчас `scope.py` проверяет только пути/область файлов, а не сетевую цель с одобрением оператора).
  - Где разместить: `pqreadiness/scope.py` (сетевые цели для будущего динамического режима) — **идея**, не код (AGPL).
  - Что переиспользовать: существующий `pqreadiness/scope.py` и отчёт `report.py` для метаданных контракта.
  - Как проверить: юнит-тесты validate/allowsHost/checkMentionedHosts на граничных URL (userinfo, IDN, IP-литералы, IPv6) + интеграционный тест «контракт без цели → отказ».
  - Коммерческая польза: безопасное расширение на динамическое тестирование без рисков выхода за согласованную область.

- **M2. Evidence pack с хеш-цепочкой.** `server/evidence_pack.go`: пакет содержит тело ответа (редактированное по regex), хеш пакета `chainHash(prev, p.TareaID, p.Alcance)` (`:140`), проверка при верификации (`:140-147`) и хвост цепочки. 
  - Что улучшает: доказуемость и целостность приложенного доказательства для находки.
  - Чего нет: у нас `pqreadiness/verification/evidence.py` уже хранит доказательства; в ARTEX — именно *упаковка* с цепочкой.
  - Где разместить: расширение `pqreadiness/verification/evidence.py` (цепочка/анкер).
  - Как проверить: тест на подмену любого поля пакета и на обрыв цепочки.
  - Польза: доверие к отчёту у заказчика (аудит).

- **M3. Quality-отчёт и маппинг CWE/OWASP.** `server/quality.go:25` (`cweRules`), `:48` (`mapCWE`), `:142` (`taskFindings`).
  - Где разместить: `pqreadiness/report.py` (таблица соответствий CWE/OWASP для криптографических классов).
  - Проверка: сверка вывода на фиксированном наборе находок.
  - Польза: читаемость отчёта для не-криптографических заказчиков.

**Дефекты и ограничения (verified по тексту, not-run):**

1. **Неатомарное создание задачи (дефект).** В обработчике `POST /api/tasks` строка задачи создаётся в `server/server.go:2107`, credentials записываются в `server/server.go:2143`, и только затем вызывается `applyScopeContract` (`server/server.go:2153`). При отказе `applyScopeContract` возвращается 400, но созданная задача и credentials не откатываются — остаётся «осиротевшая» задача без запуска.
2. **Поля контракта не применяются к исполнению (ограничение).** `rutas_permitidas`, `acciones_prohibidas`, `max_peticiones_por_segundo` валидируются и сохраняются в метаданных задачи (`server/scope_contract.go:49-78`, `:185-200`), но в прочитанных файлах (`server/server.go`, `cmd/artex-mcp-server/main.go`, `server/local_mode.go`) нет точек, где эти ограничения проверяются на действиях. То есть контракт реально ограничивает цели (TargetGate, `allowsHost`, `checkMentionedHosts`), но не маршруты/действия/частоту; отсутствие проверки во *всех* файлах репозитория не доказывалось (прочитаны только перечисленные).
3. **Глобальная остановка доступна любому аутентифицированному (ограничение/риск).** `POST /api/tasks/stop-all` зарегистрирован с `perm.Authenticated` (`server/server.go:891`), а не с правом оператора; `stopAllTasks` (`server/scope_contract.go:202`) ставит паузы по циклу и может остановиться частично при ошибке на одной задаче.
4. **Хеш пакета не покрывает метаданные (ограничение).** `chainHash(prev, p.TareaID, p.Alcance)` (`server/evidence_pack.go:140`) не включает `Descripcion`, `Meta`, `Formato`, `GeneradoEn`, `GeneradoPor` — изменение этих полей не ломает проверку.

**Тесты (not-run):** `server/scope_contract_test.go` (валидация и allowlist), `cmd/artex-mcp-server/main_test.go` (требование контракта в MCP), `server/evidence_pack_test.go` (цепочка/подмена).

**Итог Stage 2 по форку:** механизмы подтверждены на pinned SHA; приоритет — M1/M2 как идеи поведения (AGPL-3.0, код не переносить).

### 4.2. `Architect8989/ARTEX-RHODAWKAI` — F2 (Selected #2)

**Идентификация (pinned SHA `a647d39a6bb2d70ecd3ff6d698a2010e7dabe7d8`, коммит 2026-12-31T10:13:58Z, parent `BaaRai/ARTEX`, AGPL-3.0, 3 068 файлов).**

Прочитано: `sandbox/pep_dirs.go` (202), `sandbox/pep_dirs_test.go` (582), `sandbox/pep_health_wait_test.go` (195), `sandbox/docker.go` (выборки), `server/task_llm.go`, `server/task_llm_ratelimit_test.go`, `LICENSE`, `licenses/rhodawk-MIT/LICENSE`.

**Механизмы (verified):**

- **M1. Fail-closed работа с каталогами состояния PEP.** `chmodPEPDir` (`sandbox/pep_dirs.go:75`) начинается с `pepLstat` (`:40`, `os.Lstat`) и отказывает symlink, не-каталогу и чужому владельцу; идемпотентно пропускает уже корректный режим; `pepDirOwnedByPEP` (`:104`) и `repairPEPDirContents` (`:118`) чинят содержимое только при корректном владельце; инъекции `pepChmod`, `pepChown`, `pepReadDir`, `pepLstat`, `pepStat` (`:37-41`) позволяют тестировать живое поведение без root.
- **M2. Порядок chmod-before-chown и отдельная диагностика** (`pep_dirs_test.go:167`, `:473` — сообщение содержит режим и uid; аудит-каталог — исключение 0755).
- **M3. Раздельная диагностика ожидания PEP-здоровья:** 5 тестов в `pep_health_wait_test.go` различают timeout (с пробой), interrupt, unhealthy-до-капа, healthy и parent deadline (`:47`, `:75`, `:106`, `:132`, `:158`).
- **M4. Rate-limit правки в `server/task_llm.go` (с учебным смыслом «не глотать Retry-After»)** — механизм из F2-коммитов по карточке; на pinned SHA тест `server/task_llm_ratelimit_test.go` присутствует.

  - Чего у PQReadiness нет: в `pqreadiness/harness.py` уже есть проверки путей и bwrap, но нет систематического `Lstat`-гейта на *содержимое* рабочих каталогов с проверкой владельца и режима каждого элемента (частично есть `_within_state_root`-подобные проверки в других модулях — неполно).
  - Где разместить: `pqreadiness/harness.py` (рабочий каталог/каталоги состояния, проверка дерева перед запуском и после).
  - Как проверить: тесты на real-symlink, чужого владельца (где возможно), drифт прав после resume; не подменять `Lstat` на `Stat` (`pep_dirs.go:40` — `pepLstat = os.Lstat`, важно сохранить).
  - Польза: устранение TOCTOU/symlink-подмен в рабочем каталоге сканера.

**Дефекты и ограничения:**

1. **TOCTOU между `Lstat` и последующими `chmod/chown`** остаётся (раздельные syscalls; `sandbox/pep_dirs.go:75-103`). Признано в `AI_AUDIT_RUNTIME_ARCHITECTURE_SPEC.md` §5.3 (одно решение по снимку — целевое, а не текущее свойство).
2. **Ремонт (`repairPEPDirContents`) выполняется на старте**; файлы, подложенные во время работы, этим путём не ловятся (ограничение охвата ремонта).
3. **Тесты используют инъекции вместо ядра** (`pep_dirs.go:37-41`) — свойство «проверено на машине с bwrap» это не заменяет; на нашей машине реальный bwrap-прогон не выполнялся (not-run).
4. **`pepStat = os.Stat`** (`:41`) объявлен рядом с `pepLstat`; при переиспользовании важно не перепутать (в текущем `chmodPEPDir` используется именно `pepLstat`, проверено `:76`).

**Тесты (not-run):** `sandbox/pep_dirs_test.go` (15 тестов), `sandbox/pep_health_wait_test.go` (5 тестов), `server/task_llm_ratelimit_test.go`.

**Итог:** эталон fail-closed проверки путей; идея применима к `pqreadiness/harness.py`.

### 4.3. `lyuwen/software-agent-sdk` — F3 (Selected #7)

**Идентификация (pinned SHA `123eafa63069003c45f8d40309724c8ccac094c4`, коммит 2026-12-12T01:38:59Z, parent `OpenHands/software-agent-sdk`, MIT, 853 файла).**

Прочитано: `openhands-workspace/openhands/workspace/docker/network_policy.py` (185), `egress_runtime.py` (629), `nftables_renderer.py` (получен; ключевые части), `tests/workspace/test_egress_runtime.py` (266).

**Механизмы (verified):**

- **M1. Типизированная egress-политика: fail-closed разбор.** `parse_network_mode` (`network_policy.py:31`), `AllowedEndpoint` (`:54`), `WorkspaceNetworkPolicy` (`:111`), `policy_from_env` (`:180`); любое нераспознанное значение — `ValueError`, а не принуждение к public (сообщение и docstring в файле).
- **M2. Runtime-сайдкар с nftables и привязкой к контроллеру.** `EgressRuntime` (`egress_runtime.py:130`), `start_egress_sidecar` (`:325`), `_state_root_is_trustworthy` (`:65-97`: владелец == текущий uid, каталог не world-writable, отказ, а не «починка»), `controller_id` (`:99`), `reconcile_orphans` (`:540`), `subnets_overlap_allowlist` (`:112`).
- **M3. Рендерер правил** `nftables_renderer.py` отдельным модулем (блокировка/разрешение по именованным endpoint, а не по голому IP-литералу в коде).

  - Чего у PQReadiness нет: сканер работает офлайн (bwrap `--unshare-net` / без сети); для будущего динамического/LLM-режима нет типизированной egress-политики с сайдкаром. Если динамика не вводится — заимствовать можно только идею «нераспознанный режим = ошибка».
  - Где разместить: новый небольшой модуль политики сети в `pqreadiness/` (например, рядом с `harness.py`), без внешнего runtime.
  - Переиспользовать: `pqreadiness/scope.py` (хост-разрешения), `pqreadiness/harness.py` (запуск).
  - Как проверить: тесты разбора всех режимов (включая `public`, `allowlist`, пустой список), сверка подсетей, тест «world-writable state root → reconcile отказывает».
  - Польза: контролируемая сетевая экспансия без риска «утечки в public».

**Дефекты и ограничения:**

1. **`_state_root_is_trustworthy` проверяет только владельца и флаг world-writable** (`egress_runtime.py:65-97`); `STATE_ROOT.stat()` следует по symlink (в коде нет `lstat`), групповой канал записи (`g+w`) не проверяется. Для каталога, созданного другим пользователем, отказ есть; тонкости symlink/group не закрыты (на pinned SHA).
2. **Baseline-разрешения (`10.0.0.0/8`) добавляются в не-public режимах** — это зафиксировано в политике как намеренное (документированное поведение), но означает, что «allowlist» не равен «только эти хосты».
3. **Тесты (not-run)** покрывают runtime; реальный nftables не запускался.

**Тесты (not-run):** `tests/workspace/test_egress_runtime.py`, `tests/workspace/test_network_policy.py`, `tests/workspace/test_launcher_egress.py`.

**Итог:** приоритетный механизм для архитектуры границ (MIT — возможен перенос идей с атрибуцией; код не переносился).

### 4.4. `barrier-networks/BARTEX` — F4 (Selected #4)

**Идентификация (pinned SHA `553ec84668455bb08b0574c00c7e6b425f9bc479`, коммит 2026-12-31T16:45:16Z, parent `BaaRai/ARTEX`, AGPL-3.0, 1 004 файла).**

Прочитано: `server/finding_verification.go` (294), `server/finding_verification_test.go` (178), `server/finding_retests_test.go` (407), `db/finding_retests_test.go`, `db/finding_retests_verification_test.go`, `server/finding_retests.go`, `db/finding_retests.go`, `agent/retester.go`, `db/finding_verification.go`, `LICENSE`.

**Механизмы (verified):**

- **M1. Привязка цитаты к перечитанному доказательству.** `readBoundResponse` (`server/finding_verification.go:101`) читает тело из хранилища трафика по `snap` (а не из текста модели); `decodeEvidenceBody` (`:52`) декодирует `Content-Encoding` (только identity или один слой gzip/deflate; иное — ошибка, сырые байты не подставляются); `normalizeEvidenceText` (`:43`) схлопывает пробельные серии в один пробел (регистр не меняет); `quoteInBodies` (`:199`) пропускает не-текстовые записи и проверяет `strings.Contains`.
- **M2. Fail-closed на нечитаемом/усечённом/не-текстовом доказательстве** — не подтверждение, а отказ; это покрыто тестами `server/finding_verification_test.go` (включая усечение и неподдерживаемый Content-Encoding).
- **M3. Уровень подтверждения POE ≥ L3** как условие перепроверки (гейт по уровню) и отдельная кнопка/перепроверка `finding_retests` (`server/finding_retests.go`, `db/finding_retests.go`).

  - Чего у PQReadiness нет: в `pqreadiness/verification/` находки подтверждаются, но привязка *заявленной цитаты* к сохранённому сырому ответу с отдельным декодированием и нормализацией — более жёсткая, чем у нас.
  - Где разместить: `pqreadiness/verification/evidence.py` и `pqreadiness/verification/` (функция `quote_in_bodies`/`decode_body`).
  - Переиспользовать: `pqreadiness/llm/` (не доверять ответу модели), `pqreadiness/verification/` (цитаты находок).
  - Как проверить: тесты на gzip/deflate/stacked coding, обрезанное тело, пустой quote, `strings.Contains` через границу пробелов; property-based на нормализацию.
  - Польза: ложные находки с «выдуманной цитатой» перестают проходить подтверждение.

**Дефекты и ограничения:**

1. **`normalizeEvidenceText` (`:43-45`) схлопывает все пробельные серии, а не требует байтового совпадения** — цитата может совпасть, если в теле были другие переносы/отступы. Это осознанный компромисс, но строгость «verbatim» ниже, чем кажется.
2. **`strings.Contains` по всему декодированному телу** (`quoteInBodies`, `:199` и далее) не привязывает цитату к утверждаемому эффекту: короткая фраза может встретиться в эхо/комментарии/скрытом поле. Семантическая привязка остаётся за вердиктом проверяющего.
3. **После коммита семейства `0898ff17` до pinned 27 дополнительных коммитов (75 файлов)**, включая изменения вне верификации; разбор ограничен перечисленными файлами.
4. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `server/finding_verification_test.go`, `server/finding_retests_test.go`, `db/finding_retests_test.go`, `db/finding_retests_verification_test.go`.

### 4.5. `ZME7777777/software-agent-sdk` — F6 (Selected #5)

**Идентификация (pinned SHA `7cdbd9e80fdcefef4bbe14bd148e6259a70b99a6`, коммит 2026-12-31T12:56:37Z, parent `OpenHands/software-agent-sdk`, MIT, 2 036 файлов).**

Семейство: `55c93d4b68ba2649073d53d6267ceab877b89d25` → pinned — **ahead 1 коммит** (ровно 8 файлов), то есть pinned SHA — прямой потомок коммита F6. Проверено сравнением и чтением на pinned SHA.

Прочитано: patch-ы сравниваемого коммита + файлы на pinned SHA: `openhands-agent-server/openhands/agent_server/conversation_service.py`, `server_details_router.py`, `openhands-sdk/openhands/sdk/agent/agent.py`, `openhands-sdk/openhands/sdk/event/task_progress.py`, `openhands-tools/openhands/tools/task/execution.py`, `openhands-tools/openhands/tools/workflow/impl.py`, `tests/agent_server/stress/test_parallel_subagents.py`, `tests/tools/task/test_task_tool_set.py`.

**Механизмы (verified):**

- **M1. Живой прогресс делегирования.** `TaskProgressEvent.child_task_id: str | None` (`task_progress.py:31`), заполняется в `TaskExecution._progress` (`execution.py:102`: `child_task_id=self.task_id if self.task_id != "unknown" else None`); capability `live_delegation_progress_v1` (`server_details_router.py:84`); `get_conversation` подхватывает живой `leaf_event_id` из append-only журнала, не сериализуя мутабельное состояние (`conversation_service.py:1332-1343`).
- **M2. Фиксация завершённой делегации при concurrency=1.** В `agent.py:711-726`: при `self.tool_concurrency_limit == 1` (`:718`), `len(action_events) > 1` и пакете только из `task`/`workflow` («Leave mixed batches and parallel execution unchanged») действия выполняются последовательно, с проверкой `conversation.cancel_token.is_cancelled` перед каждой следующей делегацией (`:723-725`), чтобы завершённая делегация пережила отмену следующей.
- **M3. Workflow-фабрика TaskExecution** в `workflow/impl.py` (передача `_execution_factory`) и тесты.

  - Что улучшает: живой статус подзадачи и корректность завершённых подзадач при прерывании.
  - Чего у PQReadiness нет: длительных субагентов в текущем ядре; механизм нужен только для будущего мультиагентного режима из `AI_AUDIT_RUNTIME_ARCHITECTURE_SPEC.md` §3.5.
  - Где разместить: будущий runtime-слой (`pqreadiness/agents/` — при включении субагентов).
  - Как проверить: тесты на отмену (`conversation.cancel_token.is_cancelled`) посреди последовательного пакета `task`/`workflow` (`agent.py:723-725`) и на отсутствие `child_task_id` при `"unknown"` (`execution.py:102`).
  - Польза: не терять завершённую работу агента при отмене брата.

**Дефекты и ограничения:**

1. **Последовательное выполнение включается только для `task`/`workflow`** (`agent.py:718`) — для других инструментов и для смешанных пакетов отмена по-прежнему может «съесть» завершённое соседнее действие; это осознанное сужение.
2. **Механизм MIT, но это форк SDK без явного теста на `CancelledError`-после-делегации?** — тесты присутствуют (`tests/agent_server/stress/test_parallel_subagents.py`, `tests/tools/task/test_task_tool_set.py`), их содержимое и запуск не проверялись (not-run).

**Тесты (not-run):** `tests/agent_server/stress/test_parallel_subagents.py`, `tests/tools/task/test_task_tool_set.py` (другие файлы патча — `conversation_service.py`, `server_details_router.py`, `task_progress.py`, `execution.py`, `workflow/impl.py`).

**Итог:** подтверждён на pinned SHA; applicability — только для будущего субагентного runtime.

### 4.6. `24jov/RedHarness` — F7 (Selected #3)

**Идентификация (pinned SHA `1a6dcfc96e88ac8f5f74acd0acacda227575c4fe`, коммит 2026-12-31T01:43:04Z, parent `openhackai/OpenHack`, AGPL-3.0, 302 файла).**

Семейство: `c837fe964043775eb121f1a7b1364e929c180852` → pinned ahead 5 (22 файла).

Прочитано: `src/harnesses/pentest/engine/src/ph4/disprove.py` (174), `src/harnesses/pentest/engine/tests/test_disprove.py` (227), `pentest.py` (выборки вызовов), `loop.py`, `validate.py`, `report.py`, `guardrails.py` (выборки), `LICENSE`.

**Механизмы (verified):**

- **M1. Состязательный disprover-проход.** `disprove.py` — свежий агент с задачей «доказать, что подтверждённая находка — ложная»; вердикты `DISPROOF_VERDICTS = ("upheld", "disproved", "inconclusive")` (`:21`), `parse_disproof` (`:73`), `disprove_finding` (`:83`); удаляет находку только `disproved`, `inconclusive` ничего не меняет, `upheld` сохраняет (`:1-12`); disprover не переписывает находку.
- **M2. По умолчанию выключен, отказ fail-open.** Включается по engagement (`disprove=False` по умолчанию — по карточке F7 и тестам `test_disproof_is_parsed_and_off_unless_the_engagement_asks_for_it` `:85`, `test_with_disproving_off_no_adversarial_check_runs` `:139`); при нечитаемом ответе проверяющего все подтверждённые находки сохраняются (`:151`).
- **M3. Приоритет проверки:** проход по validator-выходу до отчёта (`test_workers_run_the_adversarial_check_on_the_validator_and_skip_proofs_for_disproved_findings` `:170`).

  - Что улучшает: снижение ложных срабатываний без потери находок при сбое проверяющего.
  - Чего у PQReadiness нет: в `pqreadiness/verification/` есть перепроверка, но нет отдельного агента-`disprover` с тремя вердиктами и правилом «inconclusive = без изменений».
  - Где разместить: `pqreadiness/verification/` (будущая роль `critic` после promotion, см. SPEC §8.2) — **идея поведения**, не код.
  - Как проверить: тесты «disproved удаляет», «inconclusive не меняет», «исключение проверяющего сохраняет все находки».
  - Польза: меньше ложных тревог в платном отчёте без риска потерять реальную находку.

**Дефекты и ограничения:**

1. **Вердикт `disproved` опирается на JSON-схему ответа LLM, а `evidence` — свободный текст** (`VERDICT_SCHEMA`: `verdict/reason/evidence`, `disprove.py:22-30`), машиной не проверяется против записанного артефакта. Следовательно, это архитектурная идея, а не детерминированный контроль; в PQReadiness сочетать только с перечисленными проверками (см. F4).
2. **Дополнительный LLM-цикл на каждую подтверждённую находку** — стоимость и латентность (отмечено в карточке F7).
3. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `tests/test_disprove.py` (5 тестов).

### 4.7. `Vozec/codeql-php` — F8 (Selected #6)

**Идентификация (pinned SHA `448ec77f9d5286d38c20ecc5fa79bd58a4128432`, коммит 2026-10-18T17:42:26Z, parent `github/codeql`, MIT, 4 235 файлов в дереве).**

Семейство: `3130bc8b324c078db8042bad76cc3688df23fe4b` → ahead 6 (9 файлов); `368f83a468cdaaf7a700fecb50b383e4b3d08019` → ahead 22 (16 файлов).

Прочитано: `php/ql/src/Security/VariableInjection.ql`, `php/ql/lib/codeql/php/security/FlowSources.qll` (выборка добавления, строки 1401–1471), `shared/typeflow/codeql/typeflow/TypeFlow.qll`, `shared/typeflow/codeql/typeflow/internal/TypeFlowImpl.qll` (по дереву), `LICENSE`.

**Механизм (verified):**

- **M1. TypeFlow-вывод числовых DB-колонок как барьеров taint.** В `FlowSources.qll:1401` — комментарий `NUMERIC DB-COLUMN` (`a DB-ROW access $row['<key>'] at a conventionally-INTEGER column name`), вызов `dbFetchDerivedBase` в `:1413` и сам предикат в `:1471` (добавление коммита F8, по patch-у compare: 57 строк, 3 контекста). В `VariableInjection.ql` — query-обёртка над потоком переменной-переменной в sink.
- **M2. Идея переноса:** форма выражения (числовая колонка, `_id`, `LIMIT`, `OFFSET`) как доказуемый барьер, а не эвристика «по имени переменной».

  - Чего у PQReadiness нет: анализа PHP/Web-потоков нет (ядро — криптография и зависимости); применимо только как образец «барьер по форме источника» для будущего расширения анализаторов (`pqreadiness/detect/`).
  - Где разместить: `pqreadiness/detect/` (правила-барьеры) — если/когда появится PHP-анализатор.
  - Как проверить: QL-тесты query-tests; но их на pinned SHA для этой query **не найдено** (см. ниже).
  - Польза: низкая для криптографического продукта; оставить в фоне.

**Дефекты и ограничения:**

1. **QL-тесты (expected output) для `VariableInjection` в дереве pinned SHA не найдены** — при поиске путей по `VariableInjection`/`FlowSources` найден только `php/ql/src/Security/VariableInjection.ql` и `FlowSources.qll`; точность query не подтверждена тестами репозитория.
2. **Ветка — PHP-подмножество CodeQL**, не общий продукт; вне криптографического ядра.
3. **MIT**, но перенос QL-кода требует отдельной оценки совместимости лицензий и инфраструктуры CodeQL.

**Тесты:** для заявленной query не найдены на pinned SHA; общая инфраструктура CodeQL не рассматривалась (not-run).

### 4.8. `MathBorgess/OpenHack` — F9 и F10 (Selected #8)

**Идентификация (pinned SHA `dc42327b3e0585c3a728ed3fa61c73c640407a62`, коммит 2026-12-30T17:26:50Z, parent `openhackai/OpenHack`, AGPL-3.0, 1 053 файла).**

Семейство: `2f22603538635952c5ca686d7d4eac68af0b7407` (F9) → pinned ahead 65 (208 файлов); `fc976baa845ebb24a9fac102556ae7a7e5a43b64` (F10) → pinned ahead 43 (149 файлов). Два семейства на одном форке читаются вместе.

Прочитано: `src/harnesses/pentest/engine/src/ph4/assets/session_login.py` (1 125), `src/harnesses/pentest/engine/src/ph4/guardrails.py` (640), `src/harnesses/pentest/engine/src/ph4/pentest.py` (5 244, выборки), `poc.py` (393), `validate.py` (319), `loop.py` (1 342, выборки), `tests/test_auth_diff.py` (288), `tests/test_session_login.py` (856), `tests/test_guardrails.py` (274), `tests/test_poc.py`, `LICENSE`.

**Механизмы F9 (verified):**

- **M1. Изоляция login-браузера от рабочей сессии и проверка состояния аутентификации.** `verify_authenticated_state` (`session_login.py:92`), `_cookie_pairs` (`:79`), `looks_like_login_error` (`:74`), `looks_like_captcha` (`:182`), `extract_login_code` (`:237`), `_host_matches_scope` (`:204`), `extract_observed_auth_headers` (`:286`), `auth_headers_from_state` (`:337`). Логика: браузер используется только для входа, auth-состояние извлекается в заголовки/куки и передаётся рабочему инструменту.
- **M2. Сверка домена и внешних email** (`_registrable_domain` `:199`, `_is_external_email` `:229`) — ограничение области при входе.
- **M3. Тесты:** `test_session_login.py` (856 строк), `test_auth_diff.py` (288) — сценарии login/2FA/коды/редиректы (not-run).

**Механизмы F10 (verified):**

- **M1. Guardrails на команды и записи файлов.** `guardrails.py`: классификация составных команд `_command_units` (`:282`), обработка heredoc (`_unwrap_safe_note_heredoc` `:225`, `_unwrap_safe_sh_heredoc` `:255`), разрешённые пути скриптов/заметок (`_is_safe_sh_script_path` `:213`, `_is_safe_note_path` `:219`), локальные scratch-записи (`_is_safe_local_scratch_path` `:110`), read-only `/etc/passwd` проба (`_is_readonly_etc_passwd_probe` `:354`, правило и комментарий `:73-80`), `describe_refusal` (`:362`) — отказ с объяснением, а не молчаливый обрыв.
- **M2. Политика «что считается записью»**: `_has_write` (`:142`), `_split_top_level` (`:148`), `_strip_benign_local_py_writes` (`:116`).
- **M3. Тесты:** `test_guardrails.py` (274), `test_poc.py` (not-run).

  - Чего у PQReadiness нет: сейчас ядро сканера — статический анализ/песочница без браузерного login; эти механизмы нужны только при введении динамики с аутентификацией.
  - Где разместить (если динамика появится): `pqreadiness/harness.py` (изоляция профиля браузера) и отдельный `pqreadiness/scope.py` (домены входа), не в текущее ядро.
  - Как проверить: тесты на подмену `origin`/redirect, на 2FA-код из inbox, на отказ guardrail без объяснения.
  - Польза: безопасный динамический режим без смешивания учётных сессий.

**Дефекты и ограничения:**

1. **Guardrail — эвристический разбор shell-текста** (`guardrails.py:282-362`): при таком количестве случаев (heredoc, вложенные кавычки, `sh -c`) обход по конструкции возможен; защита требует фаззи-тестирования, а не только примеров. Это не заявление о найденном обходе — динамически не проверялось (not-run).
2. **AGPL-3.0** и общая линия с ARTEX (примечание 5 AD-13): проекты не независимы по промптам и архитектуре.
3. **65 и 43 коммита после коммитов F9/F10**: часть кода могла измениться; читались только названные файлы на pinned SHA.
4. **F5 (отрицательный пример, `dqxorg/chloe-sentinel`)** в Selected не входит и здесь не пересматривается.

### 4.9. `Insider77Circle/REVENANT` — новый кандидат (Selected #9)

**Идентификация (pinned SHA `0891decbb65519d9deee63a55a2c312c8cab5282`, коммит 2026-12-27T14:25:39Z, parent `BaaRai/ARTEX`, AGPL-3.0, 1 120 файлов).**

Прочитано: `loopc/README.md` (39), `loopc/governor/gate.go` (436), `loopc/governor/gate_test.go` (326), `loopc/bench/bench.go` (118), `bench_test.go` (101), `falsification_test.go` (133), `runner.go` (128), `loopc/capsule/capsule.go` (243), `capsule_test.go` (115), `loopc/build/promote.go` (148), `promote_test.go` (87), `loopc/extract/extract.go` (178), `extract_test.go` (128), `loopc/knowledge/knowledge.go` (185), `loopc/ingest/ingest.go` (291), `redteam/pinpack/pinpack.py` (437), `test_pinpack.py` (253), `go.mod`.

**Механизмы (verified):**

- **M1. Governor gate над изменением промптов/поведения.** `Gate.Review` (`loopc/governor/gate.go:267`) принимает `Proposal`, `*bench.Result`, `*Approval` и выдаёт `Receipt`; проверяет поверхность правки, отсутствие регрессии на бенчмарке (must-not-worsen), наличие capsule и одобрение; `Receipt.Seal` (`:209`) подписывает запись; журнал — хеш-цепочка (`receiptID` включает предыдущий хеш), `VerifyLedger` (`:418`).
- **M2. Фальсификация как часть бенчмарка.** `loopc/bench/falsification_test.go` проверяет, что заявленный выигрыш можно опровергнуть; в паре с `bench.Result` даёт сдержку от «улучшения по одному набору».
- **M3. Capsule registry с цепочкой.** `capsule.go`: `Capsule.Seal` (`:69`), `HashOK` (`:80`), `Registry.Append` (`:165`, `ErrDuplicate`), `Registry.Find` (`:209`), `Registry.Verify` (`:225`) — журнал капсул с проверкой хешей.
- **M4. Pinpack — Python-перечитывание Go-JSON для байт-идентичных дайджестов** (`redteam/pinpack/pinpack.py`): fail-closed при отсутствии журнала/непарсимой строке; exit-коды 1/2 зафиксированы в тестах.

  - Что улучшает: доказуемость изменения эвристик агента (кто одобрил, что улучшилось, где капсула) и запрет «молчаливой» правки поверхности.
  - Чего у PQReadiness нет: в `pqreadiness/research/gate.py` есть цепочка аудита (`_entry_hash`, `verify_audit_chain`), но нет capsule/receipt-модели с одобрением и бенчмарк-гейтом; в `canonical.py` есть каноникализация, но нет журнала изменений правил.
  - Где разместить: расширение `pqreadiness/research/gate.py` + `pqreadiness/canonical.py` (хеш-цепочка изменений правил детектирования) — идея.
  - Переиспользовать: `pqreadiness/research/gate.py:46-55, 82-125` (как указано в SPEC §11/§12), `pqreadiness/canonical.py`.
  - Как проверить: тесты подмены receipt, обрыва цепочки `VerifyLedger`, дубля capsule; тест «правка без capsule_id отклонена»; тест «регрессия бенчмарка отклонена».
  - Польза: аудируемость эволюции детекторов — сильный аргумент для корпоративного заказчика.

**Дефекты и ограничения:**

1. **Разрыв заявленного инварианта: `Gate.Review` не проверяет соответствие `CapsuleHash` зарегистрированной капсуле.** В `gate.go:297` проверяется только `if p.CapsuleHash == ""`; `Registry.Find`/`Registry.Verify` (`capsule.go:209`, `:225`) в `Review` не вызываются; `Gate` хранит лишь `Config` и `LedgerPath`. README (`loopc/README.md:40`: «a capsule hash that matches») говорит об одобрении с совпадающим хешем капсулы, но на pinned SHA гейт принимает любой непустой хеш. Это расхождение документа и кода (verified по чтению; not-run).
2. **`evidence *bench.Result` и `approval *Approval` — указатели, переданные вызывающим кодом**; `Review` не сверяет их с сохранённым артефактом бенчмарка и не проверяет владельца одобрения по реестру (`gate.go:267-...`). Доверие к гейту ограничено доверием к процессу-вызывающему.
3. **Pinpack дублирует Go-JSON-маршалинг в Python** — риск дрейфа при изменении Go-структур; нужна защита golden-векторами (тесты есть, но корректность дрейфа не проверялась).
4. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `loopc/governor/gate_test.go`, `loopc/bench/bench_test.go`, `falsification_test.go`, `loopc/capsule/capsule_test.go`, `loopc/build/promote_test.go`, `loopc/extract/extract_test.go`, `redteam/pinpack/test_pinpack.py`.

### 4.10. `alex-milla/ARTEX-BT` — новый кандидат (Selected #10)

**Идентификация (pinned SHA `4cb5b8127dc53689345d7aebcd5114de0aa9d707`, коммит 2026-12-22T17:57:35Z, parent `BaaRai/ARTEX`, 2 334 файла).** Корень репозитория: `.gitignore`, `README.md`, `install.sh`; Go-проект и лицензия — в подкаталоге `build/` (`build/LICENSE` — AGPL-3.0; `build/go.mod` — module `github.com/Autumn-27/artex`). GitHub API возвращает `license: null` (отсюда `NOASSERTION` в Stage 1) — для комплаенса лицензия всё равно AGPL-3.0.

Прочитано (пути относительно `build/`): `agent/coverage_ledger.go` (269), `coverage_ledger_test.go` (479), `agent/fact_input.go` (234), `fact_input_test.go` (520), `agent/finding_fingerprint.go`, `finding_fingerprint_test.go`, `agent/budget.go` (801), `agent/budget_test.go`, `db/coverage_ledger.go`, `server/engine_budget.go`, `go.mod`, `LICENSE`.

**Механизмы (verified):**

- **M1. Coverage ledger с проверкой cited traffic.** `checkCitedTraffic` (`agent/coverage_ledger.go:87`) извлекает `[0-9]{10}-[0-9]{4}`-идентификаторы обмена из `evidence` (`:80`, `:115`) и требует, чтобы каждый существовал в записанном трафике задачи (`:118-127`, ошибка «not in the recorded traffic for this task»). Вызывается только для `Outcome == no_issue_found` (`:57-61`); схема `record_coverage` требует `reason` для `ruled_out` и `not_applicable`, а для `route_discovery`-исхода `no_issue_found`/`ruled_out` — `discovery_artifact` (`recordCoverageSchema` `:131`, инструмент `recordCoverage` `:22`). Комментарий в коде (`:82-86`) прямо фиксирует: evidence без traffic-id не проверяется, как и tool set без capture.
- **M2. Строгая схема `fact_input`** с ограничениями длины (`fact_input.go:153` `decodeRecordFactInput`, `:195` `checkBatchTopLevel`) — валидация входа до записи.
- **M3. Канонический fingerprint находки** (`finding_fingerprint.go:43 FindingFingerprint`, `:61 normalizeFingerprintToken`, `:75 canonicalFindingAssetKey`, `:112 canonicalFindingEndpointKey`, `:185 normalizeEndpointPath`, `:246 fingerprintDuplicate`) — дедупликация по нормализованному активу/endpoint/параметрам.
- **M4. Иерархический бюджет:** `budgetCap` (`budget.go:76`), `EffectiveBudget` (`:85`: «ребёнок никогда не получает больше, чем осталось у родителя»), маркер-`Unlimited` для неположительного.

  - Что улучшает: закрывает «я ничего не нашёл» без доказанного свидетельства и дубли находок.
  - Чего у PQReadiness нет: в `pqreadiness/correlation.py`/`canonical.py` есть дедупликация и хеши, но нет coverage ledger с обязательным cited evidence на каждый «clean» результат; `fact_input`-схемы для промежуточных фактов нет.
  - Где разместить: `pqreadiness/canonical.py` (fingerprint), `pqreadiness/verification/` (coverage ledger), `pqreadiness/scope.py` (бюджет проверок).
  - Переиспользовать: `pqreadiness/canonical.py`, `pqreadiness/report.py` (сводка coverage).
  - Как проверить: тест «clean без record_id → ошибка», тест дубля fingerprint при разных формах URL (порт, query, trailing slash), тест child>parent бюджета.
  - Польза: полнота проверки (доказуемо покрытое/непокрытое) и отсутствие дублей в отчёте.

**Дефекты и ограничения:**

1. **`checkCitedTraffic` fail-open при отсутствии проверяющего (документировано в коде):** `if check == nil { return nil }` (`coverage_ledger.go:111-113`); комментарий `:82-86` прямо говорит, что tool set без capture wired и evidence без traffic-id не проверяются. В конфигурации без traffic-proof checker цитируемый ID вообще не проверяется — это осознанное ограничение, но оно означает, что защита включается только при подключённом checker.
2. **Проверяются только ID, совпадающие с regex `\b[0-9]{10}-[0-9]{4}\b`** (`:80`, `:115`); произвольный текст в `evidence` без такого ID не проверяется на существование (валидация ограничена схемой). Также проверка выполняется только для `no_issue_found`, а не для `ruled_out`/`not_applicable`.
3. **Лицензия лежит только в `build/LICENSE`**, корень репозитория без `LICENSE` — автоматическое определение GitHub (`NOASSERTION`) вводит в заблуждение; комплаенс-процесс должен знать путь.
4. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `agent/coverage_ledger_test.go`, `agent/fact_input_test.go`, `agent/finding_fingerprint_test.go`, `agent/budget_test.go`.

### 4.11. `wxcvm/ARTEX` — новый кандидат (Selected #11)

**Идентификация (pinned SHA `e2f197e852f61c2aaaa70a7f1435770f0d2c9421`, коммит 2026-12-17T17:14:18Z, parent `BaaRai/ARTEX`, AGPL-3.0, 4 098 файлов).** `go.mod`: module `github.com/Autumn-27/artex`, `replace github.com/Autumn-27/norma => github.com/BaaRai/Norma v0.4.14` — форк сохраняет путь модуля upstream и подменяет зависимость на форк `BaaRai/Norma`.

Прочитано: `agent/budget.go` (586), `budget_test.go` (406), `agent/tool_budget.go` (220), `agent/noa_budget.go` (194), `noa_budget_test.go`, `agent/cadence_budget_test.go`, `agent/terminalreason.go`, `agent/terminalreason_test.go`, `agent/network_access.go` (145), `network_access_test.go` (279), `agent/chainskel/chainskel.go` (227), `chainskel/verifier.go` (107), `chainskel/pivot.go` (93), `chainskel_wire_test.go` (71), `go.mod`, `LICENSE`.

**Механизмы (verified):**

- **M1. Бюджеты прогона и инструментов.** `ErrTaskBudgetExhausted` (`budget.go:42`), отдельные `tool_budget.go` и `noa_budget.go`, тесты `budget_test.go`, `noa_budget_test.go`, `cadence_budget_test.go` (каденция/периодичность бюджета).
- **M2. Терминальные причины с объяснением и подсказкой действия.** `terminalText` (`terminalreason.go:52`), `terminalReasonLabel` (`:138`), `terminalReasonHint` (`:145`); строковые тексты для `ReasonMaxTurns`, `ReasonModelError`, `ReasonImageError` (объясняют, исчерпана ли цель и что делать дальше). Это превращает «агент остановился» в машиночитаемую причину + рекомендацию.
- **M3. Явный запрос сетевого доступа.** `ToolSet.networkAccess` (`network_access.go:26`), `declareNetworkAccess` (`:48`) — инструмент декларирует сетевую область; проверка/согласование — на стороне хранилища `networkScopeStore`.
- **M4. Chainskel verifier:** `normalizeVerifierClass` (`chainskel/verifier.go:74`), `VerifierChecklist` (`:94`), роутинг по 9 классам (web/ad/app/priv/pwn/recon/rev/pivot/meta) в `chainskel/chainskel.go`; промпты-скелеты лежат в `.md` (на китайском).

  - Что улучшает: прозрачность причины остановки агента, бюджет на инструменты и «дорогие» прогоны, единый чек-лист проверки по классу уязвимости.
  - Чего у PQReadiness нет: в `pqreadiness/llm/client.py` есть endpoint-классификация и учёт вызовов, но нет типизированных terminal reasons и «verifier checklist» по классу находки; `report.py` не показывает причину остановки скана.
  - Где разместить: `pqreadiness/llm/client.py` (бюджет/причины) и `pqreadiness/report.py` (вывод terminal reason), `pqreadiness/verification/` (чек-лист по классу).
  - Переиспользовать: `pqreadiness/llm/client.py:78-86, 219, 227, 358` (классификация и протокол), `pqreadiness/report.py`.
  - Как проверить: тест «исчерпан tool-бюджет → terminal reason=X и hint», тест «неизвестная причина → безопасный default», тест счётчиков на границе.
  - Польза: диагностика и воспроизводимость отчёта, контроль стоимости LLM.

**Дефекты и ограничения:**

1. **Сохранение module path upstream (`github.com/Autumn-27/artex`) при собственном коде + `replace` на `BaaRai/Norma`** — риск путаницы происхождения и цепочки поставки (зависимость указывает на форк, а не на исходный модуль); для аудита важно фиксировать `replace` как изменение supply chain.
2. **Chainskel-роутинг — эвристическая классификация по `vulnclass` с промптами-скелетами на китайском** (`chainskel/chainskel.go`, `agent/chainskel/*.md`); качество маршрутизации не проверено (not-run).
3. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `agent/budget_test.go`, `agent/noa_budget_test.go`, `agent/cadence_budget_test.go`, `agent/terminalreason_test.go`, `agent/network_access_test.go`, `agent/chainskel_wire_test.go`, `agent/chainskel/chainskel_test.go`.

### 4.12. `mkilijanek/ARTEX` — новый кандидат (Selected #12)

**Идентификация (pinned SHA `5f114ad4aa30707ce87c5dbae4000d3716a9c2fd`, коммит 2026-12-31T23:38:52Z — за 5 минут до фиксации snapshot 23:44 UTC — parent `BaaRai/ARTEX`, AGPL-3.0, 2 459 файлов).** `go.mod`: module `github.com/mkilijanek/artex` (переименован относительно upstream). Коммит очень свежий: изменения до него в этом разборе не читались.

Прочитано: `agent/context_projection.go` (429), `context_projection_test.go`, `agent/context_dedup.go` (278), `context_dedup_test.go`, `agent/cache_prefix.go` (49), `cache_prefix_test.go`, `agent/session_guard.go` (479), `session_guard_test.go`, `agent/task_scope.go`, `agent/sandbox.go`, `agent/adversarial_lab_test.go` (762), `server/asm_projection.go` (686), `go.mod`, `LICENSE`. По дереву pinned SHA у `server/asm_projection.go` есть 4 тест-файла: `asm_projection_test.go`, `asm_projection_sources_test.go`, `asm_projection_conflict_test.go`, `asm_projection_candidates_cap_test.go`.

**Механизмы (verified):**

- **M1. Проекция контекста запуска.** `projectOverview` (`context_projection.go:24`), `workerContext` (`:154`), `workerLaunchContext` (`:302`), `scopedWorkerContext` (`:338`), `projectAssets` (`:404`), флаги `compactWorkerLaunchEnabled` (`:163`), `workerAssetProjectionEnabled` (`:181`), `addWorkerDependencyEvidence` (`:200`). Проекция меняет только контекст запуска, не исходный граф/доказательства (по docstring в файле).
- **M2. Дедупликация контекста через `$ref`-фрагменты** (`context_dedup.go`, тесты `context_dedup_test.go`): неизменные шаблоны выносятся в ссылки.
- **M3. Cache-prefix split** (`cache_prefix.go`, 49 строк): системный промпт делится на стабильный префикс и хвост по границе абзаца/строки; склейка возвращает исходный текст (тесты `cache_prefix_test.go`).
- **M4. Единая точка создания сессии.** `newSession` (`session_guard.go:68`), `executionCapable` (`:166`), `dropScopeUnenforceable` (`:190`: инструменты, у которых область не может быть принудительно ограничена, удаляются из сессии), `refuseSession` (`:242`); отдельный `adversarial_lab_test.go` (762 строки) — состязательные сценарии границ.
- **M5. Проекция ASM-данных** (`server/asm_projection.go`, 686 строк, 4 тест-файла).

  - Что улучшает: управляемый контекст агента без потери «неприкосновенных» (mandatory) данных, экономия токенов и стабильность кеша промпта, а также запрет запуска сессии без явного списка инструментов (`session_guard.go`).
  - Чего у PQReadiness нет: `pqreadiness/context.py` и `pqreadiness/llm/` не имеют ни проекции графа в контекст, ни cache-prefix split, ни единого конструктора сессии с проверкой инструментов.
  - Где разместить: `pqreadiness/context.py` (проекция/`$ref`) и `pqreadiness/llm/client.py` (cache-prefix), `pqreadiness/agents/` (единая точка сессии).
  - Переиспользовать: `pqreadiness/context.py`, `pqreadiness/llm/client.py`, `pqreadiness/agents/`.
  - Как проверить: тест «mandatory-список никогда не усекается», тест «склейка cache-prefix == исходный промпт», тест «инструмент с непринуждаемой областью удаляется из сессии», инвариант «проекция не мутирует граф».
  - Польза: дешевле и стабильнее LLM-контекст, меньше утечки лишних данных в промпт.

**Дефекты и ограничения:**

1. **Pinned-коммит сделан за 5 минут до отсечения snapshot** (`2026-12-31T23:38:52Z`) — самый свежий разбор; ранняя история и возможные регрессии последнего коммита остаются вне прочитанного объёма (не найдено в прочитанном ≠ отсутствует).
2. **Проекция контекста — код, а не данные:** семантическая корректность «что именно выкинуто» проверяется тестами (`adversarial_lab_test.go`), которые не запускались (not-run).
3. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `agent/context_projection_test.go`, `context_dedup_test.go`, `cache_prefix_test.go`, `session_guard_test.go`, `adversarial_lab_test.go`, 4 теста `server/asm_projection`.

### 4.13. `linminer/ARTEX070` — новый кандидат (Selected #13)

**Идентификация (pinned SHA `644633240d6b17382cb7ed7fbf441cb3e12a1a16`, коммит 2026-12-24T16:31:27Z, parent `BaaRai/ARTEX`, AGPL-3.0, 2 034 файла).** `go.mod`: upstream-путь модуля + `replace` на форк Norma (как у wxcvm/ARTEX).

Прочитано: `agent/compaction.go` (636), `compaction_thinking_test.go`, `agent/corpus_advisor.go` (183), `corpus_brief.go` (262), `corpus_dispatch.go` (76), `ask_corpus.go` (153), `agent/coverage_ledger.go` (193), `coverage_ledger_test.go`, `egress/checkpoint.go` (98), `egress/checkpoint_test.go`, `server/task_scratch_compaction.go` (236), `db/migrations/0049_task_scratch_compaction.sql`, `go.mod`, `LICENSE`.

**Механизмы (verified):**

- **M1. Фоновая компакция холодных узлов графа LLM-сводками.** `NewCompactor` (`compaction.go:59`), `OnPlannerRound` (`:97`), `maintain` (`:139`), `minor` (`:179`), `major` (`:226`), `foldBlock` (`:287`), `tryStart` (`:342` — один запуск на эксперимент, `finish` `:355`), `digestPayload` (`:417`), `digestSigGen` (`:435` — подпись поколения сводки), `digestMemberIDs` (`:444`), `buildCompressionInput` (`:504`), `isThinkingBetweenToolsError` (`:572`).
- **M2. Corpus advisor — closed-list выбор.** `corpus_advisor.go` (комментарий: «выбор из `{none} ∪ {finding ids}`, вероятности, без генерации текста; ошибка/отсутствие advisor → детерминированный откат; advisor не может добавить цели или подавить находку»): `corpus_brief.go`, `corpus_dispatch.go`, `ask_corpus.go`.
- **M3. Bot checkpoint egress.** `egress/checkpoint.go` (98): `BotCheckpoint.Error()`, проверка контроллера и `egress/checkpoint_test.go`.
- **M4. Coverage ledger** (`coverage_ledger.go`, 193) — та же идея, что у alex-milla (см. §5 о повторениях).

  - Что улучшает: длинный прогон не раздувает контекст; сводки получают подпись/поколение и перепроверку на «оживших» узлах; выбор релевантного корпуса без свободной генерации.
  - Чего у PQReadiness нет: в `pqreadiness/context.py`/`llm/` нет фоновой компакции с recheck; в `pqreadiness/corpus.py` выборка детерминированная, но нет advisor-выбора из закрытого списка (у нас нет LLM-advisor вовсе).
  - Где разместить: `pqreadiness/context.py` (компакция), `pqreadiness/corpus.py` (advisor-контракт при появлении LLM), `pqreadiness/verification/evidence.py` (checkpoint).
  - Переиспользовать: `pqreadiness/corpus.py`, `pqreadiness/context.py`, `pqreadiness/research/gate.py` (аудит).
  - Как проверить: тест «сводка активного узла отбрасывается liveness-recheck», тест «подпись поколения не совпала → не переиспользовать», тест «advisor вернул не-ID списка → fallback».
  - Польза: длинные пакетные прогоны без деградации контекста и без роста стоимости.

**Дефекты и ограничения:**

1. **Семантическая верность LLM-сводки не проверяется автоматически:** защита — подпись/поколение и перепроверка активных членов (`compaction.go:435-455`); если сводка исказила смысл, это не ловится (на pinned SHA).
2. **`coverage_ledger` повторяет реализацию alex-milla/ARTEX-BT** — это не два независимых подтверждения (см. §5).
3. **`replace` зависимости на форк `BaaRai/Norma`** — то же замечание supply chain, что и для wxcvm/ARTEX.
4. **AGPL-3.0** — только идеи.

**Тесты (not-run):** `agent/compaction_thinking_test.go`, `agent/coverage_ledger_test.go`, `egress/checkpoint_test.go`, тесты corpus-модулей.

### 4.14. `Pyromind-Dynamics/software-agent-sdk` — новый кандидат (Selected #14)

**Идентификация (pinned SHA `14627a232e893997d8e6a014c9299de720a6741b`, коммит 2026-09-29T03:02:53Z, parent `OpenHands/software-agent-sdk`, MIT, 1 861 файл).** Pinned коммит старше остальных (3 месяца до даты исследования).

Прочитано: `harness-adapter/pi-runtime/src/workspace-sandbox.ts` (495), `harness-adapter/pi-runtime/src/workspace-policy.ts` (178), `harness-adapter/pi-runtime/test/workspace-sandbox.test.ts`, `openhands-agent-server/openhands/agent_server/pyromind_subagent.py` (668), `openhands-sdk/openhands/sdk/subagent/load.py` (159), `registry.py` (455), `schema.py` (362), `openhands-tools/openhands/tools/delegate/impl.py` (384), `tests/agent_server/test_pyromind_subagent.py` (447), `tests/sdk/subagent/test_subagent_loader.py` (210), `tests/tools/delegate/test_delegation.py` (551), `LICENSE`.

**Механизмы (verified):**

- **M1. Sandbox-адаптер с ресурсными лимитами.** `workspace-sandbox.ts`: константы `DEFAULT_SANDBOX_VMEM_LIMIT = "500M"` (`:44`), `DEFAULT_SANDBOX_NPROC_LIMIT = 2` (`:46`) с переопределением через `OH_SANDBOX_VMEM_LIMIT`/`OH_SANDBOX_NPROC_LIMIT` (`:43-46`); `sandboxVmemKb` (`:63`), `sandboxNprocLimit` (`:82`), `commandWithResourceCaps` (`:92`: `ulimit -v`/RLIMIT_AS), `createWorkspaceSandbox` (`:135`), `wrapWithPrivateTemp` (`:247`), `assertWorkspaceCwd` (`:272`), `sandboxUnavailable` (`:288`). Используется `SandboxManager` из `@anthropic-ai/sandbox-runtime` (bubblewrap/seatbelt — по коду).
- **M2. Политика запрета путей рабочей области:** `workspacePolicyDenyPaths` (`workspace-sandbox.ts:304`), `workspace-policy.ts` (178).
- **M3. Реестр субагентов и делегирование:** `pyromind_subagent.py` (блокирующие conversation-scoped субагенты и специалист по базе знаний), `subagent/load.py`, `registry.py`, `schema.py`, `delegate/impl.py`.

  - Что улучшает: ограничение ресурсов sandbox-процесса (адресное пространство, число процессов) и явная политика запрещённых путей.
  - Чего у PQReadiness нет: в `pqreadiness/harness.py` уже есть `RLIMIT_AS` (MAX_COMMAND_MEMORY_MB, см. `.mlai/CONVENTIONS.md`) и bwrap, но нет политики запрета путей в самом sandbox-адаптере и нет субагентного реестра (он пока и не нужен).
  - Где разместить: `pqreadiness/harness.py` (лимиты nproc + deny-path паттерны), при включении субагентов — `pqreadiness/agents/`.
  - Переиспользовать: `pqreadiness/harness.py` (`RLIMIT_AS`, `PQR_LIMIT_MEM`), `pqreadiness/scope.py` (пути).
  - Как проверить: тест «процесс, резервирующий > лимит виртуальной памяти, убивается», тест «deny-path запрещает запись», тест «при отсутствии sandbox-runtime — явный отказ, не тихий запуск без ограничений» (`sandboxUnavailable` `:288`).
  - Польза: контроль ресурсов и запрет выхода за рабочую область для вложенных процессов.

**Дефекты и ограничения:**

1. **Дефолты `500M` RLIMIT_AS и `nproc=2` (`:44-46`) очень жёсткие:** JVM/Go компиляторы резервируют гигабайты виртуальной памяти, сборщики с потоками ломаются — для PQReadiness это переиспользуемо только как идея с настраиваемыми значениями (наш `harness.py` уже знает отличие `RLIMIT_AS` от RSS, см. `.mlai/CONVENTIONS.md`).
2. **Внешняя зависимость `@anthropic-ai/sandbox-runtime`**: её доступность и лицензия в этом разборе не проверялись.
3. **Pinned-коммит 2026-09-29 старше остальных** — часть механизмов могла измениться в upstream за 3 месяца.
4. **MIT**, но код адаптера привязан к Node/TS-инфраструктуре SDK, а не к Python PQReadiness; переносима идея.

**Тесты (not-run):** `harness-adapter/pi-runtime/test/workspace-sandbox.test.ts`, `tests/agent_server/test_pyromind_subagent.py`, `tests/sdk/subagent/test_subagent_loader.py`, `tests/tools/delegate/test_delegation.py`.

### 4.15. `SmartManoj/Kevin` — новый кандидат (Selected #15)

**Идентификация (pinned SHA `8d543adf107ad7a9abf986a21b24c88b81ac3c72`, коммит 2025-08-09T09:54:32Z, parent `OpenHands/OpenHands`, MIT, 2 019 файлов).** Pinned коммит самый старый в выборке (октябрь 2025 → 16 месяцев к дате исследования).

Прочитано: `openhands/runtime/impl/kubernetes/kubernetes_runtime.py` (752), `openhands/core/config/kubernetes_config.py` (86), `tests/unit/test_kubernetes_config.py` (62), `containers/k8s-sandbox/create_sandbox.py` (73), `containers/k8s-sandbox/remote_runtime_server.py` (61), `openhands/runtime/impl/remote/remote_runtime.py` (604), `LICENSE`.

**Механизмы (verified):**

- **M1. Kubernetes-рантайм:** создание PVC/Pod/Service/Ingress для sandbox-сессии (`kubernetes_runtime.py`: `_get_pvc_name` `:172`, `_get_pod_name` `:177`, `_attach_to_pod` `:277` и т. д.), ограничение памяти Pod (`resource_memory_limit`, default `2Gi`), опциональный `privileged` security-context.
- **M2. Конфиг на pydantic:** `KubernetesConfig` (`kubernetes_config.py:4`) с `namespace` default `'default'` (`:22-25`), `pvc_storage_size` default `2Gi`, `resource_cpu_request` default `'1'`, `resource_memory_request` default `1Gi`, `resource_memory_limit` default `2Gi`; неизвестные поля — `extra='forbid'` (`:65`).
- **M3. Remote runtime server:** `containers/k8s-sandbox/create_sandbox.py`, `remote_runtime_server.py` (61), `openhands/runtime/impl/remote/remote_runtime.py` (604).

  - Что улучшает: вынос исполнения в изолированный Kubernetes-pod вместо локального процесса.
  - Чего у PQReadiness нет: сейчас `pqreadiness/harness.py` запускает bwrap локально; k8s-рантайм мог бы быть альтернативой для облачного исполнения.
  - Где разместить: будущий модуль-исполнитель рядом с `pqreadiness/harness.py` (абстракция «исполнитель команды»), не в текущее ядро.
  - Как проверить: тесты конфигурации, тест «privileged=False по умолчанию», интеграционный тест создания/удаления Pod на тестовом кластере (вне текущей машины).
  - Польза: масштабирование и удалённая изоляция; низкая актуальность — коммит старый, архитектура во многом заменена в OpenHands.

**Дефекты и ограничения:**

1. **Задаётся только memory limit, без CPU limit** (`kubernetes_runtime.py:522`: `limits={"memory": ...}`); `resource_cpu_request` есть, но `resource_cpu_limit` в конфиге отсутствует (`kubernetes_config.py`).
2. **`namespace` по умолчанию `'default'`** (`kubernetes_config.py:22-25`) — без явной настройки ресурсы создаются в общем namespace; `privileged`-флаг (default `False`) позволяет включить привилегированный pod — это должно быть запрещено на уровне политики, а не доверять конфигу.
3. **Тесты покрывают только валидацию конфигурации** (`tests/unit/test_kubernetes_config.py` — 3 теста); создание Pod/PVC не покрыто, динамически не проверялось (not-run).
4. **Pinned-коммит 2025-08-09** — устаревшая ветка OpenHands; рекомендация Stage 1 («шум в путях...») подтверждается возрастом.

**Тесты (not-run):** `tests/unit/test_kubernetes_config.py` (3 теста).

## 5. Пересечения, повторения и что не считать независимым

| Механизм | Где встречается | Какие Selected дублируют друг друга |
|---|---|---|
| Coverage ledger | alex-milla/ARTEX-BT (`agent/coverage_ledger.go`), linminer/ARTEX070 (`agent/coverage_ledger.go`) | один и тот же механизм в двух ARTEX-форках — считать одной реализацией |
| Бюджет LLM/инструментов | alex-milla (budget.go), wxcvm (budget.go, tool_budget.go, noa_budget.go, cadence_budget_test.go), linminer (compaction outputCap) | развитая в ARTEX-линии идея — одна линия |
| Проверка «clean»-результата | barrier-networks (цитата к evidence), alex-milla (cited traffic), 24jov (disprover), MathBorgess (guardrails) | разные по смыслу: evidence binding, coverage evidence, disprover, авторизация команд; не взаимозаменяемы |
| Практика prompt/эвристик | ARTEX-форки (chainskel, context_projection), OpenHack-форки (ph4 prompts) | связаны происхождением (AD-13, примечание 5) |
| Subagent lifecycle | ZME (F6), Pyromind (реестр субагентов), mkilijanek (session_guard) | три разных среза; ZME ближе к OpenHands runtime, Pyromind — свой реестр |

F5 (`dqxorg/chloe-sentinel`, отрицательный пример) в Selected не входит и в этом документе не пересматривался.

## 6. Сводка механизмов для следующих этапов (для матрицы Stage 4 и плана Stage 5)

Для каждого перспективного механизма — ответы на шесть вопросов (что улучшает; чего у нас нет; где разместить; что переиспользовать; как проверить; коммерческая польза) даны в разделах §4.1–§4.15. Сводка для переноса:

| # | Механизм (источник, pinned SHA) | Идея/код | Целевой модуль PQReadiness | Приоритет | Проверка интеграции |
|---:|---|---|---|---|---|
| 1 | Scope contract + evidence pack (HackingByJT, `3dddf15d`) | идея (AGPL) | `pqreadiness/scope.py`, `pqreadiness/verification/evidence.py` | высокий | validate/allowsHost/целостность цепочки |
| 2 | Fail-closed Lstat/owner/mode для каталогов (Architect8989, `a647d39a`) | идея (AGPL) | `pqreadiness/harness.py` | высокий | real-symlink, чужой владелец, идемпотентность |
| 3 | Egress policy fail-closed + nftables (lyuwen, `123eafa6`) | идея (MIT) | `pqreadiness/scope.py` + `harness.py` | средний (только при динамике) | разбор режимов, сверка подсетей |
| 4 | Evidence binding + decode Content-Encoding (barrier-networks, `553ec846`) | идея (AGPL) | `pqreadiness/verification/evidence.py` | высокий | gzip/deflate/truncated/quote |
| 5 | Live subagent progress + sequential delegation commit (ZME, `7cdbd9e8`) | идея (MIT) | `pqreadiness/agents/` (будущее) | средний | CancelledError-сценарий |
| 6 | Adversarial disprover (24jov, `1a6dcfc9`) | идея поведения (AGPL) | `pqreadiness/verification/` (critic) | высокий | 3 вердикта, fail-open |
| 7 | TypeFlow numeric DB-column barrier (Vozec, `448ec77f`) | фон (MIT) | `pqreadiness/detect/` (если PHP) | низкий | QL-тесты отсутствуют |
| 8 | Login browser isolation + guardrails (MathBorgess, `dc42327b`) | идея (AGPL) | `pqreadiness/harness.py` (при динамике) | низкий/средний | redirect/origin, guardrail-фаззинг |
| 9 | Governor gate + receipt ledger + capsule registry + pinpack (REVENANT, `0891decb`) | идея (AGPL) | `pqreadiness/research/gate.py`, `canonical.py` | средний | VerifyLedger, capsule match (дефект D9.1) |
| 10 | Coverage ledger + fact schema + fingerprint + budget (alex-milla, `4cb5b812`) | идея (AGPL) | `canonical.py`, `verification/`, `scope.py` | высокий | clean без record, дубли URL, fail-open checker |
| 11 | Terminal reasons + tool/noa budgets + network-access tool (wxcvm, `e2f197e8`) | идея (AGPL) | `llm/client.py`, `report.py` | средний | граница бюджета, неизвестная причина |
| 12 | Context projection + `$ref` dedup + cache-prefix + session guard (mkilijanek, `5f114ad4`) | идея (AGPL) | `context.py`, `llm/client.py`, `agents/` | средний | mandatory не усекается, склейка prefix, инструмент без scope удалён |
| 13 | Background compaction + liveness recheck + corpus advisor closed list + checkpoint (linminer, `64463324`) | идея (AGPL) | `context.py`, `corpus.py`, `verification/evidence.py` | средний | recheck активного узла, подпись поколения, fallback advisor |
| 14 | Workspace sandbox RLIMIT_AS/nproc + deny paths (Pyromind, `14627a23`) | идея (MIT) | `harness.py` | средний | лимит виртуальной памяти, deny-path, missing runtime → отказ |
| 15 | Kubernetes runtime + pydantic config (SmartManoj, `8d543adf`) | фон (MIT) | будущий исполнитель рядом с `harness.py` | низкий | privileged=False, CPU limit |

Важно: ни один пункт этой таблицы **не является задачей на разработку** и не приводит к изменению кода. Это вход для Stage 4 (матрица) и Stage 5 (план внедрения) — оба этапа требуют отдельного разрешения.

## 7. Дефекты и ограничения, найденные при чтении (сводка)

| # | Форк (path:line) | Что именно | Тип |
|---:|---|---|---|
| D1.1 | HackingByJT `server/server.go:2107, 2143, 2153` | задача и credentials создаются до `applyScopeContract`; при отказе 400 — без отката | дефект (атомарность) |
| D1.2 | HackingByJT `server/scope_contract.go:49-78, 185-200` | `rutas_permitidas`/`acciones_prohibidas`/`max_peticiones_por_segundo` валидируются и сохраняются, но в прочитанных файлах не применяются к действиям | ограничение (в прочитанном) |
| D1.3 | HackingByJT `server/server.go:891`, `scope_contract.go:202` | `stop-all` — только `perm.Authenticated`; пауза по циклу может быть частичной | риск/ограничение |
| D1.4 | HackingByJT `server/evidence_pack.go:140` | хеш пакета не покрывает `Descripcion`, `Meta`, `Formato`, `GeneradoEn`, `GeneradoPor` | ограничение |
| D2.1 | Architect8989 `sandbox/pep_dirs.go:75-103` | TOCTOU между `Lstat` и `chmod`/`chown` (раздельные syscalls) | ограничение (по SPEC §5.3) |
| D2.2 | Architect8989 `sandbox/pep_dirs.go:118` | ремонт содержимого — на старте, не в рантайме | ограничение |
| D3.1 | lyuwen `openhands-workspace/.../docker/egress_runtime.py:65-97` | проверка state-root: владелец и world-writable; `stat()` следует symlink, `g+w` не проверяется | ограничение |
| D3.2 | lyuwen `network_policy.py` / `egress_runtime.py` | baseline `10.0.0.0/8` в не-public режимах (намеренно) | ограничение (документировано) |
| D4.1 | barrier-networks `server/finding_verification.go:43-45` | нормализация схлопывает пробельные серии (не байтовый verbatim) | ограничение |
| D4.2 | barrier-networks `server/finding_verification.go:199+` | `strings.Contains` по всему телу не привязывает цитату к утверждаемому эффекту | ограничение |
| D6.1 | ZME `openhands-sdk/openhands/sdk/agent/agent.py:718` | последовательная фиксация только для `task`/`workflow` и только `concurrency_limit == 1` | ограничение |
| D7.1 | 24jov `ph4/disprove.py:26-40` | вердикт/evidence — свободный текст LLM, не машинно-проверяемый артефакт | ограничение |
| D8.1 | Vozec `php/ql/src/Security/VariableInjection.ql` | QL-тестов (expected output) для query в дереве pinned SHA не найдено | ограничение доказательности |
| D9.1 | REVENANT `loopc/governor/gate.go:297` | `CapsuleHash` проверяется только на непустоту; соответствие зарегистрированной капсуле не проверяется (`Registry.Find`/`Verify` не вызываются) | дефект (инвариант не enforced) |
| D9.2 | REVENANT `loopc/governor/gate.go:267` | `evidence` и `approval` — доверенные указатели вызывающего, не сверяются с сохранёнными артефактами/реестром | ограничение |
| D9.3 | REVENANT `redteam/pinpack/pinpack.py` | повторная реализация Go-JSON в Python — риск дрейфа | риск |
| D10.1 | alex-milla `build/agent/coverage_ledger.go:111-113` | `if check == nil { return nil }` — fail-open без traffic-checker (документировано в коде, `:82-86`) | ограничение (fail-open) |
| D10.2 | alex-milla `build/agent/coverage_ledger.go:115` | проверяются только ID формата `[0-9]{10}-[0-9]{4}`, только для `no_issue_found`; произвольный текст evidence не проверяется | ограничение |
| D10.3 | alex-milla `build/LICENSE` | лицензия только в `build/`, GitHub API — `NOASSERTION`; фактически AGPL-3.0 | комплаенс |
| D11.1 | wxcvm `go.mod` | module path upstream + `replace` на `BaaRai/Norma` (форк-зависимость) | supply chain |
| D12.1 | mkilijanek `5f114ad4` | коммит за 5 минут до отсечения snapshot | ограничение актуальности |
| D13.1 | linminer `agent/compaction.go:435-455` | семантическая верность LLM-сводки не проверяется, только подпись/поколение и liveness | ограничение |
| D14.1 | Pyromind `harness-adapter/pi-runtime/src/workspace-sandbox.ts:44-46` | дефолты `RLIMIT_AS=500M` и `nproc=2` слишком жёсткие (JVM/Go) | ограничение |
| D14.2 | Pyromind `workspace-sandbox.ts:144+` | внешняя зависимость `@anthropic-ai/sandbox-runtime` не проверена | ограничение |
| D15.1 | SmartManoj `openhands/runtime/impl/kubernetes/kubernetes_runtime.py:522` | только memory limit, нет CPU limit | ограничение |
| D15.2 | SmartManoj `openhands/core/config/kubernetes_config.py:22-25` | `namespace` по умолчанию `'default'` | ограничение |
| D15.3 | SmartManoj `tests/unit/test_kubernetes_config.py` | только конфиг-тесты (3), создания Pod/PVC нет | ограничение доказательности |

Все выводы о дефектах сделаны по чтению кода на pinned SHA; **динамически ничего не проверялось** (not-run). Ни один дефект не исправлялся — Stage 2 read-only.

## 8. Что проверено, что нет, и открытые вопросы

**Проверено (verified на pinned SHA):**

- 15/15 pinned SHA существуют и совпадают с §8 Stage 1 (`GET /repos/{o}/{r}/commits/{sha}` → 200).
- Деревья всех 15 скачаны полностью (`truncated=false`), файлы механизмов и тестов прочитаны по pinned SHA.
- Механизмы F1, F2, F3, F4, F6, F7, F8, F9, F10 присутствуют на pinned SHA; связь с коммитами семейств подтверждена `compare` (таблица §3).
- Лицензии: 10 AGPL-3.0 (включая alex-milla — `build/LICENSE`, API-chaos `NOASSERTION`), 5 MIT.

**Не проверено (not-run / вне объёма):**

- Ни один тест не запускался, код не компилировался, сторонние зависимости не устанавливались (ограничение Stage 2).
- Не читалась история коммитов до pinned SHA (кроме compare-метаданных); не оценивалась корректность кода вне названных файлов.
- `@anthropic-ai/sandbox-runtime` (лицензия/доступность), инфраструктура CodeQL, работа Kubernetes-кластера — вне объёма.
- Реальный bwrap/nftables/сеть не проверялись.

**Открытые вопросы для следующих этапов (не решаются здесь):**

1. **AGPL-решение (AD-13):** для 10 AGPL-форков код недоступен без коммерческого разрешения; в матрице и плане (Stage 4/5) фиксировать только идеи. Требует отдельного решения владельца.
2. **Целесообразность динамического режима:** механизмы F3, F9, F10 (egress, login-браузер, guardrails) нужны только если PQReadiness выйдет за статический анализ; без этого — не включать.
3. **Stage 3 (специализированные проекты волны B), Stage 4 (матрица), Stage 5 (план внедрения)** не начаты; каждый — по отдельному разрешению.
4. **Повторный контроль W-1…W-4 и hidden check** остаётся отдельной read-only задачей и не входит в Stage 2.

## 9. Итог Stage 2

- Создан один локальный untracked-документ: `docs/ai-audit-2026-12/fork-research-2027-01/FORK_ARCHITECTURE_REVIEWS.md`.
- `FORK_RANKING_AND_SELECTION.md`, `evidence/`, код, тесты и существующие документы не изменялись.
- Commit, push, PR, merge и публикация не выполнялись.
- Изменений кода по итогам Stage 2 нет: только идеи, дефекты и ограничения, зафиксированные для следующих этапов.
