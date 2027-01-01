# AI_AUDIT_ECOSYSTEM_REVIEW — экосистема AI-security-агентов, инструментов, форков и лицензий

Снимок: **2026-12-31 (UTC)**, GitHub REST API (read-only). Аудит выполнен без изменений кода, без установки и запуска изучаемых проектов, без сканов и без Git-операций. Все числа — из API-снимка этого дня; снимок сведён в таблицы и приложения этого документа.

Парный документ: `AI_AUDIT_ARCHITECTURE_DECISIONS.md` (реестр архитектурных решений для `ai_audit/`).

## 1. Резюме

- В каталоге 25 живых репозиториев (26 строк: `Autumn-27/ARTEX` отдаёт 404 — исходный репозиторий ARTEX снят с публикации; продолжение живёт в `BaaRai/ARTEX`). Группы: 8 AI-security агентов/скиллов, 4 фреймворка оркестрации, 5 code-intel/спецификаций, 1 стандарт, 4 cloud-security, 3 ресурса знаний.
- Ядро для изучения: **ARTEX** (60 810 ★, 21 943 форка, AGPL-3.0, Go, v0.7.3 от 2026-12-30), **OpenHack** (6 701 ★, 1 011 форков, AGPL-3.0, v2.1.1; релизы ≤ v2.0.0 — MIT), **Decepticon** (33 016 ★, 5 819 форков, Apache-2.0, v2.2.2), **Claude-Red** (13 760 ★, 2 007 форков, MIT, v0.3.0), **HexBrain** (два зеркала без лицензии, общий HEAD `17efc766bbe2`), плюс `duozokker/bridge-anything` (MIT) и `dalpan/Pretexta` (MIT).
- Форк-анализ проведён для **всех** проектов независимо от лицензии. Уровень 1 (метаданные): 69 008 листингов форков из 71 586 `forks_count` (два репозитория отдают неполный список — см. §6.5). Уровень 2 (`compare`): 744 кандидата, у **138** форков есть уникальные коммиты поверх upstream. Уровень 3 (чтение исходников форков): сформирован шорт-лист из 138 форков с флагами security-relevant файлов и топ-кандидатами на чтение; исходники форков в этом проходе не читались (read-only, «никаких Git-операций»).
- **ARTEX**: 127 security advisories в репозитории на 2026-12-31 (7 critical, 44 high, 62 medium, 14 low); это готовая threat-model-чек-лист для AI-агента (egress/SSRF, secrets, prompt injection, tool gating, filesystem, supply chain) и для наших собственных строк (delegation, evidence).
- **Decepticon**: 1 critical advisory (`GHSA-g5f9-3xfg-p9mf`, 2026-06-24) — подделка границы роли через литералы ChatML special-tokens в выводе веб-краулера, `decepticon-core <= 1.1.16`.
- В examined-проектах нет ни одного, который закрывал бы все четыре области, которых ждём от PQReadiness: **Knowledge Base с provenance**, **криптографическая специализация**, **независимая (детерминированная) верификация находок**, **Impact Analysis**. Ближайшие частичные аналоги — см. §9.
- Лицензионный вывод: код ARTEX и OpenHack (≥ v2.1.0) — AGPL-3.0, только изучение и независимая реализация; код Decepticon (Apache-2.0), Claude-Red (MIT), bridge-anything (MIT), Pretexta (MIT) — кандидаты на адаптацию после проверки конкретных файлов; HexBrain, CryptoBook, HackTricks — без лицензии, только чтение; Hacking the Cloud — CC BY-NC-SA 4.0 (исключён из коммерческих артефактов); OWASP — CC BY-SA 4.0.

## 2. Метод, снимок и границы

Что делалось:

1. Каталог: `GET /repos/{owner}/{repo}` и `/releases/latest` для 26 кандидатов; поля `license.spdx_id`, `stargazers_count`, `forks_count`, `created_at`, `pushed_at`, `default_branch`, `archived`.
2. Advisory-снимок: `GET /repos/{owner}/{repo}/security-advisories` (постранично, курсор `Link: rel="next"`) для всех 24 найденных репозиториев; для ARTEX — все 127 записей (2 страницы).
3. Форки: `GET /repos/{owner}/{repo}/forks?per_page=100&sort=newest` постранично (для всех 24 репозиториев), поля `full_name, created_at, pushed_at, stargazers_count, default_branch, size, archived`. Метрика «изменён» = `pushed_at − created_at > 1 ч` (у нетронутого форка GitHub ставит `pushed_at = created_at`). Кандидат уровня 2: «изменён > 24 ч».
4. Сравнение: `GET /repos/{upstream}/compare/{base}...{owner}:{branch}` для кандидатов: у core-проектов — все форки с `★ > 0` из изменённых плюс до 30 свежих изменённых; у остальных — топ-40 по звёздам из изменённых плюс до 10 свежих. Сохранены `status`, `ahead_by`, `behind_by`, до 120 путей файлов, флаг усечения (compare отдаёт максимум 300 файлов).
5. Исходники основных проектов: дерево (`git/trees/{sha}?recursive=1`) и чтение файлов через `contents` API; ссылки на файлы — по ветке по умолчанию на момент снимка (SHA HEAD зафиксированы в приложении B.2).
6. Упоминания форков в upstream: `GET /search/issues?q=repo:{upstream}+author:{owner}` для топ-кандидатов.

Чего не делалось (сознательно, по условиям ТЗ): клонирование и запуск проектов, сканы, `llm-eval`, пилоты, изменения кода, коммиты/push. Ограничения метода — в §10.

## 3. Каталог (снимок 2026-12-31)

| Проект | Класс | Лицензия | ★ | Форки | Создан | Push | Релиз | Что это |
|---|---|---|---:|---:|---|---|---|---|
| [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) | core | AGPL-3.0 | 60810 | 21943 | 2026-10-08 | 2026-12-31 | v0.7.3 (2026-12-30) | AI-пентест: planner + worker-агенты, sandbox, evidence-backed findings |
| `Autumn-27/ARTEX` | — | — | — | — | — | — | — | 404 на 2026-12-31 (исходный репозиторий снят с публикации) |
| [openhackai/OpenHack](https://github.com/openhackai/OpenHack) | core | AGPL-3.0 | 6701 | 1011 | 2026-05-23 | 2026-12-28 | v2.1.1 (2026-12-18) | pentest harness: движок ph4 (Python) + TypeScript-оболочка, sandbox, swarm |
| [BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon) | core | Apache-2.0 | 33016 | 5819 | 2025-06-06 | 2026-12-31 | v2.2.2 (2026-10-28) | автономный red-team агент на LangGraph; роли-агенты, KG, HITL |
| [SnailSploit/Claude-Red](https://github.com/SnailSploit/Claude-Red) | core | MIT | 13760 | 2007 | 2026-03-04 | 2026-11-17 | v0.3.0 (2026-08-30) | библиотека SKILL.md для Claude (offensive security skills), без рантайма |
| [zWorldDz/hexbrainai](https://github.com/zWorldDz/hexbrainai) | core | нет LICENSE | 436 | 96 | 2026-11-14 | 2026-11-14 | — (—) | HexBrain: Next.js-база знаний по баг-баунти/уязвимостям |
| [hackerspider1/hexbrainai.com](https://github.com/hackerspider1/hexbrainai.com) | core | нет LICENSE | 211 | 183 | 2026-11-12 | 2026-11-14 | — (—) | тот же HexBrain (HEAD совпадает с zWorldDz/hexbrainai) |
| [duozokker/bridge-anything](https://github.com/duozokker/bridge-anything) | core | MIT | 574 | 36 | 2026-11-20 | 2026-11-20 | — (—) | agent skill: строит REST/MCP/CLI-мост к софту без API |
| [dalpan/Pretexta](https://github.com/dalpan/Pretexta) | core | MIT | 54 | 10 | 2025-12-02 | 2026-11-10 | — (—) | лаборатория симуляции социнженерии (фишинг), backend+frontend |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | orchestration | MIT | 47064 | 8220 | 2023-08-09 | 2026-12-31 | checkpointpostgres==3.3.1 (2026-12-29) | фреймворк графов агентов: checkpointing, HITL, subgraph |
| [microsoft/agent-framework](https://github.com/microsoft/agent-framework) | orchestration | MIT | 571 | 2733 | 2025-04-28 | 2026-12-31 | python-1.29.0 (2026-12-18) | фреймворк агентов и multi-agent workflows (Python/.NET) |
| [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | orchestration | MIT | 96779 | 13056 | 2024-03-13 | 2026-12-31 | v1.60.0 (2026-12-24) | AI-разработчик: sandbox-рантайм, GUI/CLI |
| [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) | orchestration | MIT | 1578 | 957 | 2025-08-23 | 2026-12-31 | v1.73.1 (2026-12-18) | SDK OpenHands V1: агенты, condensers, tools |
| [joernio/joern](https://github.com/joernio/joern) | code-intel | Apache-2.0 | 3743 | 489 | 2019-03-14 | 2026-12-29 | v4.0.722 (2026-12-29) | CPG-платформа анализа кода |
| [github/codeql](https://github.com/github/codeql) | code-intel | MIT | 10585 | 2191 | 2018-07-31 | 2026-12-31 | — (—) | библиотеки и запросы CodeQL (SARIF, code scanning) |
| [semgrep/semgrep](https://github.com/semgrep/semgrep) | code-intel | LGPL-2.1 | 18620 | 1280 | 2019-12-13 | 2026-12-31 | v1.190.0 (2026-12-17) | pattern-based SAST (Open Source Engine) |
| [google/osv-scanner](https://github.com/google/osv-scanner) | code-intel | Apache-2.0 | 12316 | 963 | 2022-11-14 | 2026-12-30 | v2.8.1 (2026-12-22) | сканер уязвимостей по данным OSV.dev |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | code-intel | Apache-2.0 | 28595 | 2152 | 2025-12-16 | 2026-11-04 | — (—) | спецификация и документация Agent Skills (SKILL.md) |
| [OWASP/www-project-top-10-for-large-language-model-applications](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications) | standards | CC BY-SA 4.0 (LICENSE.md) | 1575 | 393 | 2023-05-16 | 2026-08-05 | 2024 (2024-11-18) | OWASP Top 10 для LLM-приложений (GenAI Security Project) |
| [prowler-cloud/prowler](https://github.com/prowler-cloud/prowler) | cloud | Apache-2.0 | 15550 | 2639 | 2016-08-24 | 2026-12-31 | 5.55.0 (2026-12-11) | cloud security/compliance платформа (CSPM, multi-cloud) |
| [RhinoSecurityLabs/pacu](https://github.com/RhinoSecurityLabs/pacu) | cloud | BSD-3-Clause | 5442 | 810 | 2018-06-13 | 2026-11-19 | v1.7.0 (2026-03-23) | AWS exploitation framework |
| [RhinoSecurityLabs/cloudgoat](https://github.com/RhinoSecurityLabs/cloudgoat) | cloud | BSD-3-Clause | 3854 | 790 | 2018-07-17 | 2026-11-19 | v2.5.0 (2026-03-20) | vulnerable-by-design AWS deployment tool |
| [Hacking-the-Cloud/hackingthe.cloud](https://github.com/Hacking-the-Cloud/hackingthe.cloud) | cloud | CC BY-NC-SA 4.0 (LICENSE) | 2827 | 503 | 2020-07-20 | 2026-12-08 | v2.4.19 (2026-05-05) | энциклопедия offensive/defensive cloud security |
| [cryptohack/cryptohack-docker](https://github.com/cryptohack/cryptohack-docker) | knowledge | GPL-3.0 | 115 | 15 | 2020-04-10 | 2026-12-23 | — (—) | Docker-образ для CryptoHack CTF |
| [cryptohack/CryptoBook](https://github.com/cryptohack/CryptoBook) | knowledge | нет LICENSE | 79 | 14 | 2021-04-26 | 2026-06-25 | — (—) | community-учебник по криптографии |
| [HackTricks-wiki/hacktricks](https://github.com/HackTricks-wiki/hacktricks) | knowledge | нет LICENSE (README → FAQ) | 13067 | 3276 | 2020-07-15 | 2026-12-31 | searchindex-ja (2025-10-01) | wiki техник пентеста |

Примечания к таблице:
- `microsoft/agent-framework`: API сегодня отдаёт 571 ★ и 2 733 форка (в более раннем брифе фигурировало ~6,5 тыс. ★ — расхождение зафиксировано как факт снимка); список форков через API отдаёт только 141 из 2 733 (см. §6.5).
- `HackTricks-wiki/hacktricks`: файла LICENSE в репозитории нет, README отсылает к FAQ; до явного ответа владельцев — без права переиспользования.
- `HackTricks-wiki/hacktricks` и `cryptohack/CryptoBook` имеют звёзды/форки, но лицензии на код/контент в репозитории не заявлено.
- `zWorldDz/hexbrainai` и `hackerspider1/hexbrainai.com` — два зеркала одного дерева (одинаковый HEAD `17efc766bbe2`, 2026-11-14), лицензии нет ни у одного.

## 4. Ядро: AI-security агенты и скиллы

### 4.1 ARTEX (`BaaRai/ARTEX`)

**Что это.** Self-hosted, model-agnostic автономная пентест-система: Go-сервис (3 300 файлов в дереве на снимке), веб-панель, четыре языковых README. Создан 2026-10-08, за неполные три месяца — 60 810 ★, 21 943 форка и 127 опубликованных advisories (v0.7.3 от 2026-12-30). Исходный `Autumn-27/ARTEX` — 404; изучение велось по `BaaRai/ARTEX`.

**Как устроено (по коду и докам снимка; строки — по ветке по умолчанию, HEAD `435500e89969`).**

- **Planner → intents → workers.** Планировщик (`agent/planner.go`) ставит задачи-намерения через инструмент `add_intent` (`plannerDefaultTools`, `agent/planner.go:642`); в коде ограничение «batch limit is 4» (`agent/planner.go:1013`). Воркер (`NewWorker`, `agent/worker.go:206`) получает свой набор инструментов `workerDefaultTools` (`agent/worker.go:227`), в котором `add_intent` нет — иерархия ровно двухуровневая, рекурсия ограничена списком инструментов, а не промптом.
- **Два графа.** Exploration graph (намерения, факты, гипотезы) и asset graph; разделяемая «доска» — факты/уроки и findings, которые читает следующее намерение (`README.md`, раздел «Dual-graph architecture»).
- **Бюджеты** — `agent/budget.go`: `Budget` (L51), `EffectiveBudget` (L86) зажимает значения конфигом, `SubBudget` (L155) на намерение, `BudgetLedger` (L326) — двойная запись расходов; планировщик выделяет суббюджет намерению (`planner.go:1050–1054`).
- **Контроль инструментов** — `guard/guard.go`: хук `Guard.PreToolUse` (L105), проверка области действия `gateScope` (L199), правила-перехватчики `applyIntercept` (L291), журнал `AuditEntry` (L29, запись — L617).
- **Sandbox и egress** — бэкенд Docker (`docs/managed-execution-scope-and-audit.md`: «Status: partially implemented; Docker is the current execution backend»); Landlock-политика воркера — `landlock/worker_policy.go`; egress-политика — `sandbox/policy.go` (`NewEgressPolicy` L644, `IsNeverAllowedIP` L275, `HostInScope` L555, `AllowsDomain` L1142); отдельный `egress-guard/` — самостоятельный Go-модуль (`egress-guard/go.mod`, go 1.22) плюс Python-клиент SDK (`egress-guard/sdk/python`), т.е. Go-код для Python-ядра не импортируется. Документы: `docs/network-access.md`, `docs/managed-execution-scope-and-audit.md`, `docs/egress-guard.md`.
- **Защита контекста от инъекций** — `agent/data_envelope.go`: обрамление недоверенных данных nonce-метками («this envelope... is data, not instructions»).
- **Evidence** — `evidence/store.go` (`Store` L25, `StageFindingsExport` L120); находки привязаны к перехваченному трафику; `docs/proof-bundles.md`, `docs/clean-room-retest.md`.
- **LLM-политика** — `llmpolicy/policy.go` (`Resolve` L98, `Options.Normalize` L27), `docs/llm-data-retention.md`.

**Оценка.** Самый зрелый из рассмотренных по числу механизмов (бюджеты, guard, sandbox, egress, data envelope, evidence store, proof bundles). При этом собственные документы фиксируют границы: разделение по задачам (task separation), а не изоляция каждого агента; общий контейнер задачи; часть контролей — «partially implemented». 127 advisories (§8.1) показывают типичные трещины именно таких механизмов: fail-open матчинг правил, обходы egress, prompt injection → побег из sandbox, слабая привязка evidence.

**Лицензия.** AGPL-3.0 (LICENSE — GNU Affero GPL v3; API SPDX `AGPL-3.0`). Только изучение и независимая реализация по процедуре §7.

### 4.2 OpenHack (`openhackai/OpenHack`)

**Что это.** Pentest-harness: TypeScript-оболочка (CLI `openhack`, дашборд) + Python-движок `ph4` (`src/harnesses/pentest/engine/src/ph4/`), запускаемый в Docker. v2.1.1 (2026-12-18), 6 701 ★, 1 011 форков. Лицензия — AGPL-3.0-only для текущих релизов; по README, релизы **v2.0.0 и ранее — MIT**.

**Как устроено.**

- **Swarm.** В `src/harnesses/pentest/engine/src/ph4/swarm.py` (docstring, строки 1–25) зафиксировано: элементы работы (intents) пишет **код, а не модель**; воркер берёт следующий открытый intent через lease графа (`Swarm`, L228; `assignments`, L122), ведёт его в свежей беседе и закрывает; общие заметки и находки — через файлы sandbox и mailbox (`mailbox.py`).
- **Sandbox.** `sandbox.py` (docstring, строки 1–10): контейнер агента без выхода в сеть, unprivileged, read-only, без capabilities, без host mounts и без docker socket; единственный выход — proxy с allowlist хостов engagement и ограничением частоты запросов. В README: «the sandbox's only exit is a proxy that allows the hosts in scope»; у каждого запроса заголовок-маркер `X-OpenHack-Engagement`; лимит времени и расходов.
- **Reviewer.** `supervise.py` (docstring): после каждых `REVIEW_EVERY` ответов проверяющего читает, что тот запускал, и решает, продолжать ли (защита от зависшего checker-агента).
- **Guardrails, граф, дедупликация** — `guardrails.py`, `graph.py`, `dedupe.py`, `issues.py`, `coverage.py`, `engagement.py`.

**Оценка.** Лучшая реализация среди трёх: «intents пишет код», а не LLM; прозрачная модель угроз sandbox; reviewer-надзиратель. Число свойств, нужных PQReadiness (evidence graph, роли, бюджеты), закрывает частично.

**Security findings.** Владелец не опубликовал ни одного advisory (`security-advisories` — 0 записей на 2026-12-31).

### 4.3 Decepticon (`BitterSecurity/Decepticon`)

**Что это.** Автономный red-team агент на LangGraph: Python-пакет `decepticon-core` (3 816 файлов, 333 `SKILL.md`), v2.2.2 (2026-10-28), 33 016 ★, 5 819 форков, Apache-2.0.

**Как устроено (по `docs/agents.md`, `docs/architecture.md`, `docs/security/sandbox-isolation.md` и коду).**

- **Роли.** Оркестратор `Decepticon` рассылает objectives специалистам-субагентам (`docs/agents.md:14`): `recon`, `exploit`, `postexploit`, `analyst`, `reverser`, `contract_auditor`, `cloud_hunter`, `ad_operator`, `phisher`, `mobile_operator`, `wireless_operator`, `osint_operator`, `iot_operator`, `ics_operator`, `forensicator`, `supply_chain_operator`, `finding_verifier`, `finding_reporter`; отдельный планировщик `Soundwave`, `Vulnresearch` (5 стадий через граф знаний), `Blue Cell`. Каждый агент стартует со свежим контекстом (`docs/agents.md:5`), находки сохраняются на диск (`workspace/`) и в knowledge graph.
- **Делегирование** — `SubAgentMiddleware` (слот `subagent`, `docs/agents.md:123`): субагентов вызывает только оркестратор (Decepticon, Vulnresearch) через `task()`.
- **Контроли** — middleware-слоты: `TimeWindowMiddleware` (L103), `BudgetEnforcementMiddleware` (L107, `middleware/budget.py`: `BudgetExceeded` L88, `BudgetSpendUntracked` L101), `HITLApprovalMiddleware` (L115, **opt-in**, по умолчанию выключен), `DecepticonFilesystemMiddleware` (L122, вырезает `execute` и `delete`), `DecepticonSkillsMiddleware` (L121, фильтр SKILL.md по роли), `SAFETY_CRITICAL_SLOTS` (L133, включает `untrusted-output`, `prompt-injection-shield`). Код: `middleware/_roe_rules.py`, `middleware/_injection_detector.py`, `core/subagent_streaming.py`.
- **Изоляция** — `docs/security/sandbox-isolation.md`: Kali-sandbox под root (нужны raw sockets), но `cap_drop: ALL` + 10 явных capability, `no-new-privileges`, 4 GiB памяти, 4096 pid (L28–53); сеть per-engagement `sandbox-net-<engagement-slug>`, при сбое создания сети демон отказывает (L107–117). Архитектура: сервис агента не монтирует docker socket (`docs/architecture.md`), LangGraph-сервис в сети `decepticon-net`/`sandbox-net`.

**Security findings.** 1 advisory: **critical** `GHSA-g5f9-3xfg-p9mf` (2026-06-24) — «Role-boundary forgery via ChatML special-token literals in web crawl output composed into LLM context», пакет `decepticon-core <= 1.1.16`. Урок для нас: разделение ролей, держащееся на шаблоне чата модели, ломается недоверенным текстом со спец-токенами; границу роли надо держать структурой (JSON/поля) и нейтрализацией спец-токенов.

**Оценка.** Самая полная ролевая декомпозиция направленного агента и лучший пример «security-critical middleware»; но HITL опционален, общий Kali-контейнер один на хост (один process namespace на хост, L60), а critical advisory ровно про границу роли.

### 4.4 Claude-Red (`SnailSploit/Claude-Red`)

**Что это.** 96 файлов: 79 `SKILL.md` в 23 категориях (offensive security skills для Claude) плюс shell/Python/json-скрипты скиллов; MIT; v0.3.0; 13 760 ★, 2 007 форков. Нет собственного рантайма: исполняет всё сам клиент Claude.

**Оценка.** Полезен как таксономия скиллов и образец формата `SKILL.md` (совместим со спецификацией Agent Skills), а не как архитектура. Advisories — 0.

### 4.5 HexBrain (`zWorldDz/hexbrainai`, зеркало `hackerspider1/hexbrainai.com`)

**Что это.** Next.js-приложение (SQLite `data/hexbrain.db`, импорт открытого датасета HackerOne reports, 15 000+ отчётов в README, поддомены из Chaos, ночной refresh 03:30 UTC) — карта раскрытых отчётов по классам уязвимостей и программам. Оба репозитория — одно дерево (HEAD `17efc766bbe2`); **лицензии нет**. Advisories — 0.

**Оценка.** Это база знаний (данные + UI), а не аудитор. Для PQReadiness: применимо как пример структуры «знание по классам уязвимостей», но без права копирования контента (нет лицензии).

### 4.6 bridge-anything (`duozokker/bridge-anything`)

**Что это.** MIT, 574 ★, 36 форков, один файл-инструкция (SKILL.md, 43 строки) + README/лицензия; описывает, как агент строит REST/MCP/CLI-обёртку к софту без API. Не аудит-инструмент; полезен только как образец компактного скилла.

### 4.7 Pretexta (`dalpan/Pretexta`)

**Что это.** MIT, 54 ★, 10 форков. Обучающая лаборатория и симулятор социальной инженерии (AI roleplay-сценарии, квизы, живые кампании через GoPhish с AI-персоной), основана на 6 принципах влияния Чалдини. К аудиту кода/криптографии отношения не имеет; тематически близка к «человеческому» вектору (phishing), вне ядра AI-аудита.

### 4.8 Сводная таблица восьми механизмов (по коду/докам снимка)

| Механизм | ARTEX | OpenHack | Decepticon | Claude-Red | HexBrain |
|---|---|---|---|---|---|
| Авторизация запуска агента | planner ставит intents (`planner.go:642`); у воркера `add_intent` нет (`worker.go:227`) | intents пишет код, воркер берёт intent по lease графа (`swarm.py:1–25`, `assignments` L122) | `SubAgentMiddleware` — только оркестраторы вызывают `task()` (`docs/agents.md:123`) | нет (клиент Claude) | нет |
| Наследование прав/инструментов | у воркера свой список инструментов + guard (`guard.go:105`, `:199`), Landlock (`landlock/worker_policy.go`) | sandbox: unprivileged, read-only, no caps, proxy-only egress (`sandbox.py:1–10`) | `SAFETY_CRITICAL_SLOTS` (`docs/agents.md:133`), файловые операции без `execute`/`delete` (L122) | нет | нет |
| Изоляция контекста | data envelope с nonce (`agent/data_envelope.go`, `agent/prompt.go:139`) | свежая беседа на intent (`swarm.py:13–15`) | свежий контекст на objective (`docs/agents.md:5`), `untrusted-output` слот (L133) | нет | нет |
| Принудительный бюджет | `Budget`/`EffectiveBudget`/`SubBudget`/`BudgetLedger` (`agent/budget.go:51,86,155,326`) | лимит времени/расходов run (README §Pentests) | `BudgetEnforcementMiddleware` (`middleware/budget.py:88,101`) | нет | нет |
| Рекурсивное делегирование | нет: глубина 1 (у воркера нет `add_intent`) | нет: intents пишет код | ограничено: вызывает оркестратор (`docs/agents.md:123,147`) | нет | нет |
| Передача evidence | `evidence/store.go:25`, `:120`; привязка к трафику; `docs/proof-bundles.md` | общие файлы findings в sandbox (`swarm.py:15`) | `workspace/` и knowledge graph (`docs/agents.md:5`); `finding_reporter` пишет отчёт (L22) | нет | нет |
| Обработка конфликтов | дедупликация/«ошибки» (advisory `GHSA-c4g9-gpj4-px9c`) | `dedupe.py`, `issues.py`, reviewer (`supervise.py`) | `finding_verifier` в ростере (L14) | нет | нет |
| Аудит-след | `AuditEntry` (`guard.go:29,617`), transcript store, llmpolicy | «Nothing the model writes ever runs on the host»; транскрипты прогона | `untrusted-output`/`opscontrol-notification` слоты (L133) | нет | нет |

## 5. Остальные группы

- **Фреймворки оркестрации** (все MIT): `langchain-ai/langgraph` (47 064 ★; чекпойнты, HITL, subgraphs), `microsoft/agent-framework` (571 ★ по API, 2 733 форка — счётчики расходятся, см. §6.5), `OpenHands/OpenHands` (96 779 ★, 13 056 форков; sandbox-рантайм, GUI/CLI), `OpenHands/software-agent-sdk` (1 578 ★, v1.73.1). Advisories: langgraph — 14, agent-framework — 8, OpenHands — 1, software-agent-sdk — 2 (в основном зависимостные, в т.ч. `Microsoft.Agents.AI.Workflows`); из них `langgraph-cli` — печать registry push token в `--verbose`. Вывод: как ядро не берутся (см. AD-01), интересны как референс паттернов: subgraph/супервизор, чекпойнтинг и HITL, sandbox OpenHands, стек конденсации контекста SDK.
- **Code-intel и спецификации**: `joernio/joern` (3 743 ★, Apache-2.0, CPG-платформа), `github/codeql` (10 585 ★, MIT), `semgrep/semgrep` (18 620 ★, LGPL-2.1, v1.190.0), `google/osv-scanner` (12 316 ★, Apache-2.0, v2.8.1), `agentskills/agentskills` (28 595 ★, Apache-2.0 — спецификация SKILL.md). Роль для PQReadiness: внешние детерминированные источники фактов (SARIF/OSV/CPG), интеграция — отдельно от AI-слоя.
- **Стандарты**: OWASP Top 10 for LLM Applications (LLM01 Prompt Injection, ..., LLM10 Unbounded Consumption; CC BY-SA 4.0, LICENSE.md) — язык для описания AI-угроз в отчётах.
- **Cloud**: `prowler-cloud/prowler` (15 550 ★, Apache-2.0, 6 advisories), `RhinoSecurityLabs/pacu` (5 442 ★, BSD-3), `RhinoSecurityLabs/cloudgoat` (3 854 ★, BSD-3), `Hacking-the-Cloud/hackingthe.cloud` (2 827 ★, CC BY-NC-SA 4.0). Прямого отношения к AI-аудиту нет; cloudgoat — пример «vulnerable-by-design» полигона.
- **Знания**: `cryptohack/cryptohack-docker` (GPL-3.0), `cryptohack/CryptoBook` (без LICENSE), `HackTricks-wiki/hacktricks` (без LICENSE). Крипто-специализированных аудит-инструментов в каталоге нет; CryptoBook — учебник, не источник правил.

## 6. Форк-анализ (независимо от лицензии)

Форки изучаются для всех 24 живых репозиториев каталога без отбора по лицензии: лицензия определяет, можно ли взять код в PQReadiness (§7), но не то, представляет ли форк исследовательский интерес. Схема из запроса — три уровня: метаданные для всех форков, сравнение для форков с признаками содержательной активности, чтение исходников только для форков с уникальными полезными изменениями.

### 6.1 Уровни и критерии

**Уровень 1 — метаданные всех форков.** Для каждого репозитория получен список `GET /repos/{owner}/{repo}/forks?sort=newest` (100 записей на страницу); для каждого форка записаны `created_at`, `pushed_at`, `stargazers_count`, `archived`, `default_branch`. Признак «изменён» — `pushed_at − created_at > 1 ч`, то есть в форк пушили после создания. Пороги: > 1 ч — любой след активности, > 24 ч — сильный признак; «★>0 (из изменённых)» — активный форк с хотя бы одной звездой; «Push ≤30 дн» — `pushed_at` не старше 30 дней от 2026-12-31.

**Уровень 2 — сравнение с upstream.** Кандидаты: форки с изменением > 24 ч и ★>0 (для восьми репозиториев ядра — ARTEX, OpenHack, Decepticon, Claude-Red, оба зеркала HexBrain, bridge-anything, Pretexta — все такие форки, для остальных — до 40 по числу звёзд) плюс K самых свежих форков с изменением > 24 ч без звёзд (K = 30 для ядра, 10 для остальных). Каждый кандидат сравнивался с веткой по умолчанию upstream через `GET /repos/{upstream}/compare/{base}...{owner}:{branch}`: статус (`ahead`, `behind`, `diverged`, `identical`), `ahead_by`, `behind_by`, список изменённых файлов. API отдаёт не более 300 файлов на сравнение, поэтому `files=300` (в приложении C помечено «300+») означает обрезанный список. Сравнено 744 форка, `ahead_by > 0` — у 138.

**Уровень 3 — чтение исходников.** Из 138 форков с уникальными коммитами отобран шорт-лист: в списке изменённых файлов есть хотя бы один путь, совпадающий с `sandbox|egress|guard|secur|isolat|auth|permission|scope|delegat|budget|evidence|policy|firewall|network|proxy|inject|prompt|leak`. Совпадение 60 из 138. Полный шорт-лист из 138 форков (репозиторий, форк, звёзды, ahead, файлы, дата push, число путей) — приложение C. Само чтение исходников отобранных форков в этом проходе не выполнялось: шорт-лист — это вход для следующего шага, а не его результат.

**Упоминания в upstream.** Для владельцев верхних кандидатов шорт-листа выполнен поиск `GET /search/issues?q=repo:{upstream}+author:{owner}` (issues и PR, снимок 2026-12-31): Insider77Circle — issue #486 (open, «Introducing REVENANT — a learning layer on top of ARTEX (fork)») и issue #242 (closed); pepsi133 — PR #2587 (closed, `fix(server,db): refuse a public suffix as the initial goal scope`); mkilijanek — PR #1023 (closed, `test(mcphttp): parity of MCP result rendering with Norma stdio client`); cos7, linminer, ZanderoDev/Oh-My-OpenHack, MathBorgess, abdulwahed-sweden, HCuri1 — 0 совпадений; запрос по nyconx завершился ошибкой и не повторялся (лимит поискового API — 30 запросов в минуту).

**Упоминания в релизах.** Релизные заметки upstream (снимок 2026-12-31): ARTEX — 8 релизов, среди владельцев 138 ahead-форков упомянуты `pepsi133` (v0.7.3, в списке благодарностей контрибьюторам), `renaesop` (v0.7.2, v0.7.1, v0.7.3; форк `renaesop/ARTEX` — 15 ahead, 6 файлов) и `mkilijanek` (v0.7.1, «for the reports»). OpenHack (12 релизов), Decepticon (88), Claude-Red (2) — совпадений нет. Релизные заметки и теги самих форков не проверялись.

**Упоминания в advisories.** Описания всех 127 advisories ARTEX получены через `GET /repos/BaaRai/ARTEX/security-advisories`; ни один владелец ahead-форка не встречается ни среди 36 логинов в `credits`, ни в текстах. Слово «fork» есть в 13 описаниях и означает `os.fork()`, fork-бомбу или временный приватный форк GitHub для патча (например, `GHSA-f7fv-h52r-8xj6` ссылается на `BaaRai/ARTEX-ghsa-f7fv-h52r-8xj6#1`) — это не пользовательские форки. Тела описаний advisory в документ не включались; сохранены идентификаторы, severity и даты (приложение A).

### 6.2 Сводная статистика

| Репозиторий | forks_count (API) | Листенд форков | Изменён >1 ч | >24 ч | ★>0 (из изменённых) | Push ≤30 дн (изменённые) | Сравнено | Ahead>0 (уникальные коммиты) | Behind / Identical / Diverged | 404 compare |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BaaRai/ARTEX` | 21943 | 22000 | 2599 | 2264 | 96 | 1934 | 126 | 29 | 85 / 12 / 28 | 0 |
| `All-Hands-AI/OpenHands` | 13056 | 12972 | 2883 | 2482 | 194 | 256 | 50 | 14 | 31 / 5 / 14 | 0 |
| `langchain-ai/langgraph` | 8220 | 8300 | 1457 | 1185 | 71 | 312 | 50 | 10 | 31 / 9 / 10 | 0 |
| `BitterSecurity/Decepticon` | 5819 | 5900 | 406 | 349 | 22 | 268 | 52 | 4 | 46 / 2 / 4 | 0 |
| `HackTricks-wiki/hacktricks` | 3276 | 3137 | 499 | 455 | 71 | 13 | 50 | 4 | 15 / 0 / 4 | 31 |
| `prowler-cloud/prowler` | 2639 | 2637 | 739 | 626 | 47 | 84 | 50 | 8 | 41 / 1 / 8 | 0 |
| `agentskills/agentskills` | 2152 | 2200 | 214 | 191 | 26 | 23 | 36 | 12 | 14 / 9 / 9 | 1 |
| `github/codeql` | 2191 | 2200 | 617 | 562 | 86 | 47 | 50 | 11 | 34 / 3 / 11 | 2 |
| `SnailSploit/Claude-Red` | 2007 | 2024 | 122 | 116 | 15 | 23 | 45 | 6 | 12 / 27 / 2 | 0 |
| `semgrep/semgrep` | 1280 | 1300 | 276 | 235 | 22 | 24 | 32 | 3 | 21 / 7 / 3 | 1 |
| `openhackai/OpenHack` | 1011 | 1012 | 95 | 75 | 6 | 72 | 36 | 10 | 10 / 16 / 9 | 0 |
| `google/osv-scanner` | 963 | 994 | 268 | 227 | 16 | 44 | 26 | 5 | 13 / 8 / 5 | 0 |
| `OpenHands/software-agent-sdk` | 957 | 970 | 469 | 391 | 17 | 108 | 27 | 4 | 21 / 2 / 4 | 0 |
| `RhinoSecurityLabs/pacu` | 810 | 802 | 112 | 106 | 13 | 2 | 23 | 5 | 17 / 1 / 3 | 0 |
| `RhinoSecurityLabs/cloudgoat` | 790 | 778 | 165 | 150 | 13 | 7 | 23 | 2 | 14 / 7 / 2 | 0 |
| `Hacking-the-Cloud/hackingthe.cloud` | 503 | 507 | 61 | 54 | 7 | 5 | 17 | 0 | 12 / 4 / 0 | 1 |
| `joernio/joern` | 489 | 499 | 126 | 112 | 7 | 15 | 17 | 4 | 10 / 2 / 4 | 1 |
| `OWASP/www-project-top-10-for-large-language-model-applications` | 393 | 376 | 106 | 87 | 8 | 3 | 18 | 3 | 10 / 5 / 3 | 0 |
| `microsoft/agent-framework` | 2733 | 141 ⚠ (141 из 2733) | 31 | 27 | 2 | 26 | 12 | 2 | 10 / 0 / 2 | 0 |
| `zWorldDz/hexbrainai` | 96 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| `hackerspider1/hexbrainai.com` | 183 | 87 ⚠ (87 из 183) | 1 | 1 | 0 | 1 | 1 | 1 | 0 / 0 / 0 | 0 |
| `duozokker/bridge-anything` | 36 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| `cryptohack/CryptoBook` | 14 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| `cryptohack/cryptohack-docker` | 15 | 15 | 3 | 1 | 1 | 0 | 1 | 1 | 0 / 0 / 1 | 0 |
| `dalpan/Pretexta` | 10 | 10 | 2 | 2 | 1 | 1 | 2 | 0 | 1 / 1 / 0 | 0 |
| **Итого** | **71586** | **69008** | **11251** | **9698** | **741** | **3268** | **744** | **138** | **448 / 121 / 126** | **37** |

Пояснения к таблице:

- `forks_count` — счётчик GitHub на 2026-12-31; «Листенд форков» — число записей, реально полученных из списка `/forks`. Обычно они близки, но список бывает и больше счётчика (ARTEX: 22000 против 21943; langgraph: 8300 против 8220; agentskills: 2200 против 2152), и меньше: у `microsoft/agent-framework` получено 141 из 2733, у `hackerspider1/hexbrainai.com` — 87 из 183, у HackTricks — 3137 из 3276. Уровень 1 для первых двух покрывает только полученную часть; причина расхождения не установлена (§6.5).
- Сумма по строкам равна итогу по каждой колонке: каждый форк учтён один раз (25 репозиториев, 69008 полученных записей).
- «★>0 (из изменённых)» — форки с изменением > 24 ч и хотя бы одной звездой (всего форков со звёздами, без условия изменения, — 2841). «Push ≤30 дн» — форки с изменением > 24 ч, у которых `pushed_at` не старше 30 дней от 2026-12-31.
- «Ahead>0» — сравнения с `ahead_by > 0`, то есть в форке есть коммиты, которых нет в upstream. Он складывается из статусов `diverged` (126) и `ahead` (12, строго впереди); в колонке «Behind / Identical / Diverged» статус `ahead` не показан. Для каждой строки Behind + Identical + Ahead>0 + 404 = Сравнено; итого 448 + 121 + 138 + 37 = 744.
- 37 сравнений с 404 — ветка по умолчанию форка не найдена (удалена или переименована); у HackTricks это 31 из 50 сравнений. Это не означает отсутствия изменений в форке.
- Архивных форков среди полученных — 206. `ahead_by > 0` — признак уникальных коммитов, а не их полезности: форк мог просто отставать от старой базы или содержать мёртвую ветку. Поэтому отбор для чтения — по путям (§6.3).

### 6.3 Шорт-лист уровня 3

Из 138 форков с уникальными коммитами у 60 есть хотя бы один путь с ключевым словом безопасности. По upstream:

| Upstream | Ahead | С ключевыми словами | Верхние кандидаты (fork — ahead, файлов, ★, push, число путей) |
|---|---:|---:|---|
| BaaRai/ARTEX | 29 | 21 | `mkilijanek/ARTEX` — 2219, 300+, ★5, 2026-12-31, 18; `wxcvm/ARTEX` — 559, 300+, ★1, 2026-12-17, 20; `linminer/ARTEX070` — 427, 300+, ★6, 2026-12-28, 10; `Insider77Circle/REVENANT` — 51, 85, ★19, 2026-12-27, 2; `cos7/ARTEX-claude-bughunter` — 30, 102, ★37, 2026-12-30, 8; `pepsi133/ARTEX` — 23, 84, ★1, 2026-12-29, 20; `ProjectZeroDays/ARTEX` — 13, 300+, ★2, 2026-11-24, 13 |
| openhackai/OpenHack | 10 | 3 | `MathBorgess/OpenHack` — 138, 300+, ★0, 2026-12-31, 20; `ZanderoDev/Oh-My-OpenHack` — 13, 49, ★5, 2026-12-26, 1; `24jov/RedHarness` — 12, 164, ★0, 2026-12-31, 4 |
| BitterSecurity/Decepticon | 4 | 1 | `abdulwahed-sweden/Hirbaa` — 40, 300+, ★1, 2026-12-30, 20 |
| SnailSploit/Claude-Red | 6 | 4 | `ansulev/claude-red` — 18, 45, ★0, 2026-12-12, 2; `HCuri1/Claude-Red` — 6, 69, ★1, 2026-11-09, 6 |
| All-Hands-AI/OpenHands | 14 | 5 | `SmartManoj/Kevin` — 2299, 300+, ★32, 2026-06-30, 8; `ParentSquare/OpenHands` — 341, 300+, ★2, 2026-12-26, 6; `coki101/AsterForge` — 188, 300+, ★0, 2026-12-31, 7; `lehcode/oppendevin` — 39, 122, ★7, 2024-05-15, 12 |
| OpenHands/software-agent-sdk | 4 | 3 | `Pyromind-Dynamics/software-agent-sdk` — 2644, 300+, ★0, 2026-12-31, 4; `lyuwen/software-agent-sdk` — 78, 93, ★1, 2026-12-14, 9 |
| langchain-ai/langgraph | 10 | 1 | `ai-forever/gigagraph` — 97, 50, ★17, 2024-10-29, 1 |
| github/codeql | 11 | 5 | `microsoft/codeql` — 1707, 300+, ★28, 2026-12-30, 1; `Vozec/codeql-php` — 356, 300+, ★5, 2026-10-18, 2 |
| prowler-cloud/prowler | 8 | 4 | `ksecai/prowler-fast` — 412, 300+, ★1, 2025-01-10, 11; `trycompai/prowler` — 25, 8, ★13, 2026-08-17, 1 |
| joernio/joern | 4 | 2 | `Privado-Inc/joern` — 233, 188, ★1, 2026-12-30, 1; `Merovea/joern` — 23, 300+, ★0, 2026-12-28, 20 |
| semgrep/semgrep | 3 | 2 | `aryx/osemgrep` — 247, 300+, ★4, 2026-11-24, 2; `vivekkhimani/semgrep` — 45, 6, ★1, 2025-08-05, 1 |
| google/osv-scanner | 5 | 2 | `Wbaker7702/osv-scanner` — 25, 31, ★1, 2026-06-26, 1 |
| agentskills/agentskills | 12 | 2 | `Rik-li-abawua/agentskills` — 1, 182, ★1, 2026-12-22, 2; `iamcaglardogan/agentskills` — 1, 6, ★1, 2026-11-03, 2 |
| microsoft/agent-framework | 2 | 1 | `jpalvarezl/agent-framework` — 5, 24, ★0, 2026-12-23, 1 |
| OWASP/www-project-top-10-for-large-language-model-applications | 3 | 2 | `mayflower/…` — 2, 12, ★1, 2024-04-27, 4; `QueBallSharken/…` — 2, 1, ★0, 2026-09-06, 1 |
| RhinoSecurityLabs/pacu | 5 | 2 | — |
| остальные (HackTricks — 4, cloudgoat — 2, cryptohack-docker — 1, hexbrainai.com — 1) | 8 | 0 | — |

Что видно из шорт-листа:

- **Старые форки несут уникальные изменения.** `lehcode/oppendevin` (форк OpenHands под старым именем oppendevin, push 2024-05-15) имеет 39 уникальных коммитов и 122 файла, среди путей — `agenthub/planner_agent/prompt.py`, Docker-файлы sandbox; это ровно тот случай, о котором говорилось в запросе. Аналогично `ai-forever/gigagraph` (langgraph, 2024) и `KushalVenkatesh/prowler` (2022, в приложении C, не в таблице выше).
- **Повторное использование между проектами.** `MathBorgess/OpenHack` (форк OpenHack, 138 уникальных коммитов) добавляет пути `src/harnesses/pentest/engine/src/ph4/assets/artex/agent/prompt.go`, `promptcatalog.go`, `untrusted_prompt.go`, каталог `assets/artex/prompts/*` и `src/harnesses/pentest/engine/docker/egress_proxy.py` — то есть переносит в OpenHack промпты и egress-прокси ARTEX. Обе лицензии — AGPL-3.0 (совместимы), но для нас это пример перекрёстного заимствования: при изучении форка OpenHack нужно помнить, что часть кода там происхождением из ARTEX.
- **Прямые связи с upstream.** `Insider77Circle/REVENANT` — форк, о котором автор открыл issue #486 в ARTEX; `pepsi133/ARTEX` — форк с PR #2587 в upstream про scope-guard (отказ публичного суффикса в качестве начальной цели); `mkilijanek/ARTEX` — PR #1023 (паритет рендеринга MCP). Эти три случая — самый дешёвый вход в уровень 3: часть изменений уже обсуждалась в upstream.
- **Форки не только агентов.** У инструментов (codeql, semgrep, joern, prowler, osv-scanner) форки впереди — это в основном внутренние ветки вендоров (например, `microsoft/codeql` — это собственный репозиторий Microsoft, форк github/codeql; `ParentSquare/OpenHands`, `trycompai/prowler` — корпоративные форки). Они получают статус «изучено на уровне 2», но вряд ли содержат исправления безопасности, полезные для PQReadiness.
- **Форки без сигнала.** У hexbrainai.com и обоих зеркал HexBrain форков с изменениями мало, а лицензии нет (§7) — изучение ограничивается метаданными и, при желании, чтением.

### 6.4 Чего в форк-анализе не делалось

- Чтение исходников форков уровня 3 не выполнялось — только отбор по путям; шорт-лист из 60 форков ждёт следующего прохода.
- Сравнение обрезано на 300 файлах (`trunc: true`); `ahead_by` при этом полный (число коммитов), а список файлов — нет.
- Релизные заметки и теги самих форков не проверялись; у upstream проверены релизные заметки четырёх агентов (ARTEX, OpenHack, Decepticon, Claude-Red) и описания 127 advisories ARTEX. Описания advisories в документ не включены.
- Поиск упоминаний в issues/PR сделан по девяти владельцам форков; запрос по nyconx вернул ошибку и не повторялся.
- Список форков `microsoft/agent-framework` и `hackerspider1/hexbrainai.com` неполный (см. §6.5).

### 6.5 Уточнения, появившиеся при форк-анализе

1. `microsoft/agent-framework`: счётчик `forks_count` — 2733, а список `/forks` отдал 141 запись; звёзд при этом 571 (отношение форков к звёздам — 4,8, нетипичное для остальных репозиториев каталога). Оба числа — из ответа API на 2026-12-31; причина расхождения не выяснялась. Прежняя оценка «~6,5 тыс. звёзд» из раннего обзора не подтверждается снимком — в документах используется снимок API.
2. 37 сравнений из 744 вернули 404 — ветка по умолчанию форка не найдена (удалена или переименована). Почти все — у HackTricks (31 из 50); ещё по 1–2 у agentskills, codeql, semgrep, joern, hackingthe.cloud. У Decepticon 404 нет: сравнено 52 форка, статусы 46 behind / 2 identical / 4 diverged (из них 4 с `ahead_by > 0`). Отсутствие данных о ветке не является выводом «изменений нет»; такие форки остаются в уровне 1.
3. «Листенд форков» может превышать `forks_count` (Decepticon +81, langgraph +80, ARTEX +57, agentskills +48, osv-scanner +31, semgrep +20, Claude-Red +17, software-agent-sdk +13, joern +10, hackingthe.cloud +4, CryptoBook +1) и быть меньше (HackTricks −139, OpenHands −84, cloudgoat −12, pacu −8). Список `/forks` и счётчик обновляются не синхронно; для итогов это несущественно: в таблице 71586 — сумма счётчиков, 69008 — число реально полученных записей.

## 7. Лицензии и переиспользование

### 7.1 Лицензии проектов каталога

Лицензия — метаданное поле, проверяемое на этапе каталога (одно поле API), но она ограничивает только переиспользование кода, не исследование (§6). Где GitHub API отдаёт `NOASSERTION` или «нет лицензии», указано, что найдено в репозитории.

| Проект | Лицензия (снимок 2026-12-31) | Режим для PQReadiness |
|---|---|---|
| BaaRai/ARTEX | AGPL-3.0 | только изучение и независимая реализация (§7.3); копирование кода — отдельное юридическое решение |
| openhackai/OpenHack | AGPL-3.0 (текущие релизы, v2.1.1); по README релизы ≤ v2.0.0 — MIT | текущий код — только изучение; адаптация из тега ≤ v2.0.0 возможна после проверки LICENSE в самом теге |
| BitterSecurity/Decepticon | Apache-2.0 | кандидат на адаптацию после проверки конкретных файлов и зависимостей (сохранить LICENSE/NOTICE, пометить изменённые файлы) |
| SnailSploit/Claude-Red | MIT | кандидат на адаптацию (сохранить copyright) |
| zWorldDz/hexbrainai, hackerspider1/hexbrainai.com | лицензии нет (LICENSE отсутствует) | только чтение и ссылки; копирование кода и заявленной базы отчётов HackerOne без разрешения нельзя |
| duozokker/bridge-anything | MIT | кандидат (вне ядра аудита) |
| dalpan/Pretexta | MIT | кандидат (вне ядра аудита) |
| langchain-ai/langgraph | MIT | кандидат/референс |
| microsoft/agent-framework | MIT | кандидат/референс |
| All-Hands-AI/OpenHands | MIT | кандидат/референс |
| OpenHands/software-agent-sdk | MIT | кандидат/референс |
| joernio/joern | Apache-2.0 | кандидат/референс |
| github/codeql | MIT | кандидат (проверить лицензии queries-компонентов) |
| semgrep/semgrep | LGPL-2.1 | запуск как отдельного инструмента — да; линковка/модификация библиотеки — отдельное решение |
| google/osv-scanner | Apache-2.0 | кандидат/референс |
| agentskills/agentskills | Apache-2.0 | референс формата skills |
| OWASP/www-project-top-10-for-large-language-model-applications | в API `NOASSERTION`; в `LICENSE.md` — CC BY-SA 4.0 | цитирование с атрибуцией; производные тексты — под CC BY-SA 4.0 |
| prowler-cloud/prowler | Apache-2.0 | кандидат/референс |
| RhinoSecurityLabs/pacu | BSD-3-Clause | кандидат/референс |
| RhinoSecurityLabs/cloudgoat | BSD-3-Clause | кандидат/референс |
| Hacking-the-Cloud/hackingthe.cloud | в API `NOASSERTION`; CC BY-NC-SA 4.0 | не включать в коммерческие материалы и бенчмарки; только ссылки/чтение |
| cryptohack/cryptohack-docker | GPL-3.0 | только изучение |
| cryptohack/CryptoBook | лицензии нет | только ссылки/чтение |
| HackTricks-wiki/hacktricks | в API лицензии нет; в репозитории LICENSE отсутствует, README отсылает к FAQ | до явного разрешения — только ссылки/чтение, в коммерческие материалы не включать |

### 7.2 Правило

1. **MIT / Apache-2.0 / BSD** — кандидаты на адаптацию после проверки конкретных файлов и их зависимостей (лицензия репозитория не всегда покрывает встроенные данные и ассеты).
2. **AGPL / GPL** — по умолчанию только изучение; перенос кода требует отдельного лицензионного решения.
3. **CC BY-NC / CC BY-NC-SA** — не используются в коммерческих артефактах (включая платные аудиты и коммерческий бенчмарк).
4. **Без лицензии** — только чтение и ссылки; код и данные не копируются.
5. Где лицензия проекта противоречит лицензии отдельных файлов (например, OWASP: API — NOASSERTION, LICENSE.md — CC BY-SA 4.0), действует документ в репозитории; расхождение фиксируется.

### 7.3 Процедура независимой реализации (clean-room) для проприетарного PQReadiness

Применяется, когда поведение проекта с AGPL/GPL или без лицензии нужно воспроизвести в PQReadiness, не перенося код:

1. **Наблюдаемое поведение и техническое требование.** Записать своими словами, что делает механизм: входы, выходы, инварианты, условия отказа, наблюдаемые эффекты. Не копировать текст промптов, комментариев, сообщений об ошибках и имён функций.
2. **Свидетельство источника.** Сохранить ссылку на репозиторий, точный коммит (SHA из приложения B.2 или тег релиза) и конкретные файлы, где поведение наблюдалось.
3. **Независимая спецификация.** Написать требования, границы и тесты PQReadiness до реализации, по наблюдаемому поведению, а не по коду.
4. **Реализация по спецификации** без копирования защищённого кода: иные структура, имена, разбиение на модули, тестовые данные.
5. **Реестр происхождения.** Запись на каждую такую реализацию: проект → коммит → файлы → лицензия → что наблюдалось → ссылка на спецификацию → реализация → автор → дата. Предлагаемый артефакт — `docs/ai-audit-2026-12/PROVENANCE_REGISTER.md`; он не создан, потому что реализаций в `ai_audit/` ещё нет.

Идея, поведение и функциональное требование не являются объектом авторского права — охраняется конкретное выражение (код, текст, подборка данных). Поэтому и требования, и спецификации должны формулироваться как инженерные требования к PQReadiness, а не как пересказ исходного кода. Это инженерная процедура, а не юридическое заключение.

## 8. Security advisories

### 8.1 ARTEX: 127 advisories (снимок 2026-12-31)

Источник — `GET https://api.github.com/repos/BaaRai/ARTEX/security-advisories?per_page=100` и курсорная вторая страница (`Link: rel="next"`); полный перечень 127 идентификаторов с severity и датами — приложение A. Все записи — против Go-модуля `github.com/Autumn-27/artex`, уязвимые диапазоны ограничены версиями до 0.7.2 включительно, исправления в 0.7.0–0.7.3.

| Дата публикации | Кол-во |
|---|---:|
| 2026-11-05 | 1 |
| 2026-11-21 | 5 |
| 2026-12-01 | 25 |
| 2026-12-14 | 27 |
| 2026-12-30 | 69 |
| **Итого** | **127** |

Severity по полю GitHub: **7 critical, 44 high, 62 medium, 14 low**. 69 из 127 записей опубликованы 2026-12-30 — в день релиза v0.7.3; это пакет раскрытий по результатам внутреннего аудита, а не постепенное пополнение.

Классы (первичный класс на запись; классификация по ключевым словам заголовка с ручными поправками, полный список — приложение A):

| Класс | Кол-во | Примеры и что ломается |
|---|---:|---|
| Egress / SSRF / network scope | 40 | `GHSA-rh6h-27q3-r5hw` — точное allow-правило домена открывает все поддомены; `GHSA-mvhp-mp8r-5j48` — область задачи принимает `0.0.0.0/0`; `GHSA-6chw-q256-m7pp` — пакеты с поддельным адресом источника обходят allowlist; `GHSA-m67h-wwg5-53w7` — соединения, открытые до отзыва scope, живут после рестарта; `GHSA-655c-86p6-hhx5` — обход egress-гейта общего браузера через `browser_evaluate` и JS-URL |
| Tool gating / action control | 32 | fail-open сопоставление правил: `GHSA-v5v4-vwwx-7gf2` (bash), `GHSA-hpxx-v649-2q4c` (argv), `GHSA-3gwj-65c8-f7f3` (MCP без гейта по умолчанию); `GHSA-6rjm-hxfg-fwxp` — выдержка approval скрывает опасную часть команды; критические `GHSA-cwmr-cqr4-9f2p` (shell в контейнере панели в обход sandbox задачи), `GHSA-fcx3-hv8m-jq46` (shell injection в шаблонах custom-команд), `GHSA-m27c-jrv3-rc79` (обход Guard Layer) |
| Secrets / credentials | 21 | `GHSA-prm8-vw2v-wjwh` (C) — shell агента читает секреты сервера и ключи подписи, обход env-scrub через `/proc`; `GHSA-wmcc-wqq5-h7m8` (H, 2026-11-21); `GHSA-7c4v-2522-f6rj` (H) |
| Filesystem / workspace | 12 | `GHSA-5qcf-j7r4-585x` — подмена родительского каталога симлинком после проверки (TOCTOU); `GHSA-4vf8-p544-cpcj` — удаление в workspace через symlink-swap; `GHSA-pvm4-cqq9-43gf` — аргумент-гард общего браузера не проверяет имя файла: страница пишет байты в панель и исполняет код |
| Supply chain / release | 6 | `GHSA-x4gg-hv37-rv7m` (C) — `docker-compose.ghcr.yml` в v0.7.2 всё ещё указывает образы 0.7.1; `GHSA-prm8-vw2v-wjwh` (C) — см. выше |
| Auth / session / access | 5 | `GHSA-ph8r-37v4-qqmq` (H) — `update_finding_report` перезаписывает отчёты по node ID (IDOR); `GHSA-q4j5-2wwq-gmq5` (H, 2026-11-05) — захват админа на неинициализированном экземпляре, публичная экспозиция, нет rate limit логина |
| Prompt injection / untrusted content | 5 | `GHSA-m3vx-vjvr-fqp2` (C) — кража учётных данных оператора через prompt injection: data envelope не обрамляет переданные оператором creds; `GHSA-9fqx-7xv3-gj58` (C) — RCE через внедрённый промпт на целевой странице; `GHSA-378j-3gmc-33xr` (H) — побег воркера из sandbox через prompt injection; `GHSA-mj5p-5jq2-5wwm` (H) — `agent/data_envelope.go` не включает `gate_constants`, `open_hypotheses`, `closed_hypotheses` в обрамление и санитизацию |
| Availability / resources | 3 | `GHSA-32qv-pp5x-ffmq` — killswitch сопоставляет процесс по UID исполнителя без привязки к задаче: пауза одной задачи останавливает чужие |
| Browser / web UI | 2 | — |
| Other | 1 | `GHSA-gxx4-23m5-fg37` — проверяемый сайт может отключить запись собственного трафика, и его уязвимости остаются неподтверждёнными |

Ограничения интерпретации: severity — поле GitHub, не наша оценка; класс — эвристика по заголовку (одна запись — один класс), а не построчный разбор тел advisory; число advisories может расти.

### 8.2 Остальные репозитории каталога

| Репозиторий | Advisories | Что известно |
|---|---:|---|
| `BaaRai/ARTEX` | 127 | см. §8.1 |
| `microsoft/agent-framework` | 8 | в основном зависимостные (в т.ч. `Microsoft.Agents.AI.Workflows`) |
| `langchain-ai/langgraph` | 14 | в основном зависимостные; `langgraph-cli` печатает registry push token при `--verbose` |
| `prowler-cloud/prowler` | 6 | — |
| `OpenHands/software-agent-sdk` | 2 | — |
| `All-Hands-AI/OpenHands` | 1 | — |
| `BitterSecurity/Decepticon` | 1 | **critical** `GHSA-g5f9-3xfg-p9mf` (2026-06-24): «Role-boundary forgery via ChatML special-token literals in web crawl output composed into LLM context», `decepticon-core <= 1.1.16` |
| `openhackai/OpenHack`, `SnailSploit/Claude-Red`, оба зеркала HexBrain, `bridge-anything`, `Pretexta`, joern, codeql, semgrep, osv-scanner, agentskills, OWASP LLM Top 10, pacu, cloudgoat, hackingthe.cloud, cryptohack-docker, CryptoBook, HackTricks | 0 | на снимке 2026-12-31 advisory-записей нет |

Данные собраны по всем 25 репозиториям каталога, включая ARTEX.

### 8.3 Threat model: откуда какая строка

Разделение важно: шесть строк даёт чужой опыт (advisories ARTEX), две строки — собственные требования архитектуры PQReadiness, и их нельзя приписывать ARTEX.

| Строка threat model | Источник | Чем подтверждается |
|---|---|---|
| Egress / SSRF / network scope | advisories ARTEX | 40 записей класса §8.1 |
| Secrets / credentials | advisories ARTEX | 21 запись |
| Prompt injection / untrusted content | advisories ARTEX + Decepticon | 5 записей ARTEX + `GHSA-g5f9-3xfg-p9mf` |
| Tool gating / action control | advisories ARTEX | 32 записи |
| Filesystem / workspace | advisories ARTEX | 12 записей |
| Supply chain / release | advisories ARTEX | 6 записей |
| **Delegation** | собственная архитектура PQReadiness | как раз то, что в ARTEX разделено по задачам, а не по агентам (его собственные docs: task separation, не per-agent isolation), а в Decepticon — по слотам промпта, которые ломаются спец-токенами |
| **Evidence** | собственная архитектура PQReadiness | в ARTEX evidence store привязывает находки к трафику, но `GHSA-gxx4-23m5-fg37` показывает, что сайт может отключить запись трафика, — привязка evidence должна проверяться независимо |

Для PQReadiness это даёт два вывода: (1) каждая строка таблицы — это требование к контролю, реализованному в коде, а не к инструкции модели (см. AD-03…AD-10 в `AI_AUDIT_ARCHITECTURE_DECISIONS.md`); (2) 127 advisories — готовый набор приёмочных проверок на обход: fail-open матчинг, canonicalization адресов, подмена симлинков, prompt injection через все входы (веб-страница, веб-краулер, вывод инструментов, creds оператора), обрыв записи трафика.

## 9. Сопоставление с фиксированными границами PQReadiness

### 9.1 Что PQReadiness уже имеет

Проверено по рабочему дереву (`HEAD` на 2026-12-31, файлы не изменялись):

| Компонент | Где | Что делает | Чего нет у изученных проектов |
|---|---|---|---|
| Knowledge Base с происхождением | `pqreadiness/data/` (`cve-nvd-full.json.gz`, `cve-ranges.json.gz`, `osv/*.json.gz`, `report_history_registry.json`), `data/crypto-corpus/` (`corpus-v2.jsonl.gz`, `citations-v2.json.gz`, `stats-v2.json`), `pqreadiness/rulepack.py` (`rule_pack` 2026.12.2) | Курируемые данные уязвимостей и крипто-корпус; версия и хеш правила фиксируются в результате | У ARTEX, OpenHack, Decepticon, Claude-Red, HexBrain нет курируемой базы с версией и хешем (HexBrain — данные без лицензии, Decepticon — граф знаний в рамках engagement, Claude-Red — 79 `SKILL.md` как процедурные знания) |
| Криптографическая специализация | детекторы и правила `pqreadiness/`, корпус `data/crypto-corpus/`, `examples/legacy-go`, `examples/legacy-java` | Поиск криптографических дефектов по правилам и корпусу, включая Go-рантайм (`pqreadiness/goruntime.py`) | Ни один агент не ищет крипто-дефекты; CryptoBook и cryptohack-docker — учебные материалы, не инструменты аудита |
| Независимая детерминированная верификация | `pqreadiness/verification/engine.py` («The engine is the only place a hypothesis becomes a finding»), `methods.py`, `evidence.py`, `dossier.py`; `docs/llm-discovery.md:9–12` — модель пишет только `unverified`-гипотезы в `hypotheses.json`, `confirmed` назначает только верификатор | Гипотеза LLM не становится находкой без детерминированной проверки | ARTEX — evidence store (`evidence/store.go`), OpenHack — reviewer-агент после `REVIEW_EVERY` ответов, Decepticon — `finding_verifier`-агент: во всех случаях подтверждает модель или логика внутри того же агента, а не отдельный верификатор |
| LLM-слой с границей данных | `pqreadiness/llm/` (`client.py`: внешний endpoint — только по явному согласию, неклассифицируемый URL трактуется как внешний и требует согласия, строки 82–86; `pipeline.py`; `discovery.py` — `Budget`) | LLM — дополнительный механизм, не исполняет код и не пишет файлы; внешний провайдер — по согласию | У ARTEX egress и data envelope есть, но 127 advisories показывают, что механизм ломался; у Decepticon — своя граница ролей, сломанная ChatML-литералами |
| Каркас агентов | `pqreadiness/agents/` (`base.py`, `contracts.py`, `orchestrator.py`, `stages.py`: Intake, Discovery, Risk, Planner, Critic, Memory, Recall, Explainer, Reporter, Verifier; `Orchestrator` — детерминированная воспроизводимая цепочка с трассой каждого шага) | Детерминированный конвейер с контрактами и трассой | У изученных проектов цепочка свободная (LLM сама решает, что вызвать) или ролевая (Decepticon, ARTEX) без единой воспроизводимой трассы контрактов |
| Режимы и уровни | `pqreadiness/xmodule/modes.py` (`MODES`: `static-only` по умолчанию, `test-assisted`, `generated-tests`, `deep-testing`; режимы открывают исполнение кода), `LEVELS` | Режим определяет, разрешено ли исполнение | — |
| Человеческая проверка исследований | `pqreadiness/research/gate.py` | Гейт ручной проверки перед использованием внешних источников | У Decepticon HITL-approval опционален и по умолчанию выключен |
| Контракт архитектуры | `docs/architecture-contract.md` | Зафиксированные границы системы | — |
| **`ai_audit/`** | **отсутствует** | Каталога нет; новые режимы `deterministic` / `ai-audit` описаны в `AI_AUDIT_ARCHITECTURE_DECISIONS.md` как решения, а не как существующий код | — |

### 9.2 Чего нет у изученных проектов

1. **Knowledge Base.** Ни один из пяти агентов (ARTEX, OpenHack, Decepticon, Claude-Red, HexBrain) не имеет курируемой базы уязвимостей или криптознаний с происхождением и версией. HexBrain ближе всех по форме (база отчётов HackerOne с UI), но без лицензии и без версионирования происхождения. Decepticon держит граф знаний по конкретному engagement, Claude-Red — набор `SKILL.md`. PQReadiness имеет и то и другое: корпус и данные OSV/NVD с версионированием, плюс процедурные знания агентов.
2. **Криптографическая специализация.** Ни один агент не проверяет криптографию как класс (режимы, IV/nonce, геометрия ключей, Go-рантайм); это область, где LLM без специализированных детекторов и верификатора даёт ложные и пропущенные находки. PQReadiness уже делает это детерминированно.
3. **Независимая проверка.** У всех есть либо evidence store (ARTEX), либо проверяющий агент (OpenHack `supervise.py`, Decepticon `finding_verifier`), но подтверждение всегда внутри LLM-контура. Инвариант PQReadiness — LLM никогда не подтверждает находку; это единственное место, где слабые модели (и слабые модели, к которым склонны пентест-агенты для экономии) не могут испортить вердикт.
4. **Impact Analysis.** У ARTEX есть граф активов (asset graph), но он живёт в LLM-цикле; у остальных — только охват или `issues`/`coverage` внутри сессии. PQReadiness фиксирует единый контракт Impact Graph как общий промежуточный формат для ролей; ближайший существующий граф — `pqreadiness/xmodule/graph.py` (зависимости, вызовы, взаимодействие между модулями), но это другой граф и не под этим контрактом.

Вывод: экосистема даёт богатый материал по **механизмам агента** (роли, sandbox, egress, бюджеты, evidence, промпты) и **карту типовых ошибок** (127 advisories), но не даёт того, что уже составляет ядро PQReadiness: база знаний с происхождением, крипто-специализация, независимая верификация, контракт Impact Graph. Поэтому разумная граница — взять механизмы (после проверки лицензий и clean-room) и не заменять ими ядро.

## 10. Ограничения и новые уточнения

### 10.1 Ограничения обзора

- Все количественные факты — снимок 2026-12-31 (API GitHub, репозитории и advisory). Звёзды, форки, advisories и HEAD меняются; снимок сведён в таблицы §3, §6.2, §6.3 и приложения A, B.2, C.
- Ни один изученный проект не устанавливался и не запускался; выводы о механизмах сделаны по коду и документации на снимке. Поведение под атакой (например, действительно ли guard отказывает при обходе) не проверялось.
- Форки уровня 3 не читались — только отобраны (§6.3). Сравнение уровня 2 обрезано на 300 файлах; 37 сравнений вернули 404.
- Классификация advisories ARTEX — по заголовкам с ручными поправками; тела advisory не разбирались построчно.
- Два репозитория с неполным списком форков (`microsoft/agent-framework`, `hackerspider1/hexbrainai.com`); запрос упоминаний nyconx завершился ошибкой.

### 10.2 Новые уточнения (отдельно от исходных требований)

1. `microsoft/agent-framework`: 571 ★ при 2 733 форках (снимок API), список `/forks` отдал 141 из 2 733. Оба факта — снимок; для оценок использованы они, а не прежняя оценка «~6,5 тыс. звёзд».
2. `openhackai/OpenHack`: по README релизы ≤ v2.0.0 — MIT, текущий код — AGPL-3.0; `LICENSE` на теге v2.0.0 не проверялся — это отдельное действие перед любой адаптацией.
3. `semgrep/semgrep` — LGPL-2.1: запуск CLI как отдельного инструмента и включение его вывода в аудит не требует лицензионного решения; линковка или модификация кода — требует.
4. `HackTricks-wiki/hacktricks`, `zWorldDz/hexbrainai`, `hackerspider1/hexbrainai.com`, `cryptohack/CryptoBook` — без лицензии; их контент и данные в коммерческие материалы не включаются до разрешения.
5. Перекрёстное заимствование: форк `MathBorgess/OpenHack` переносит в OpenHack промпты и egress-прокси ARTEX (`assets/artex/...`, `docker/egress_proxy.py`). Обе лицензии AGPL-3.0, но при изучении форков OpenHack нужно учитывать происхождение кода.
6. `Insider77Circle/REVENANT` имеет связь с upstream через issue #486; `pepsi133/ARTEX` и `mkilijanek/ARTEX` — через закрытые PR #2587 и #1023. Это не меняет оценку форков — уровень 3 по ним ещё впереди.

## Приложение A. 127 advisories ARTEX по классам

Формат: `GHSA (severity, дата публикации)`; severity — поле GitHub (`C` critical, `H` high, `M` medium, `L` low). Классы назначены по заголовку с ручными поправками; запись входит ровно в один класс.

| Класс | Кол-во | GHSA (severity, дата) |
|---|---:|---|
| Egress / SSRF / network scope | 40 | GHSA-2356-2275-mcx4 (L, 2026-12-30), GHSA-269j-vw7c-5qj4 (M, 2026-12-30), GHSA-293m-5wm2-p95q (H, 2026-12-14), GHSA-2g2h-8m8f-8r6c (M, 2026-12-14), GHSA-39w9-f8jh-f7q7 (H, 2026-12-01), GHSA-3v2q-884j-hjjj (M, 2026-12-30), GHSA-4m9x-c3fg-cwjr (H, 2026-12-01), GHSA-589f-w48h-4x53 (H, 2026-12-01), GHSA-5m26-hpxm-c3jq (M, 2026-12-14), GHSA-663x-j57m-jq83 (M, 2026-12-01), GHSA-67c6-gwmg-5crq (M, 2026-12-01), GHSA-69mv-fq27-cmv9 (M, 2026-12-30), GHSA-6chw-q256-m7pp (L, 2026-12-30), GHSA-6p7p-3gxm-pc52 (H, 2026-12-30), GHSA-6w8h-v86c-5jrj (H, 2026-12-14), GHSA-73vq-6ppj-rpvv (H, 2026-12-30), GHSA-7w8h-wjpx-rxc7 (H, 2026-11-21), GHSA-885h-fmj2-4vq5 (M, 2026-12-30), GHSA-93vh-258q-9cm7 (H, 2026-12-30), GHSA-9v26-q86m-gcj3 (H, 2026-11-21), GHSA-cfmh-99mp-pc7x (M, 2026-12-30), GHSA-fc36-5837-j6f6 (L, 2026-12-14), GHSA-fjhc-prxm-c237 (M, 2026-11-21), GHSA-g68q-fv54-w5x3 (M, 2026-12-01), GHSA-h9vq-3xrw-4v2h (M, 2026-12-30), GHSA-hqrc-f9r3-vvh9 (M, 2026-12-14), GHSA-jvcj-8cqx-8w5f (M, 2026-12-14), GHSA-m67h-wwg5-53w7 (L, 2026-12-30), GHSA-mrm4-399q-c43x (L, 2026-12-14), GHSA-mvhp-mp8r-5j48 (L, 2026-12-30), GHSA-pgw4-2w77-2gx2 (H, 2026-12-14), GHSA-q9px-hg3x-8mwp (M, 2026-12-30), GHSA-rh6h-27q3-r5hw (M, 2026-12-30), GHSA-vcfv-5j6m-83fp (M, 2026-12-30), GHSA-vfc2-m2rg-f8r3 (H, 2026-12-14), GHSA-vqg7-qmxf-6cwv (H, 2026-12-30), GHSA-x279-r2pj-m992 (H, 2026-12-30), GHSA-x658-jhf8-jxvx (M, 2026-12-30), GHSA-xmh8-7632-58wf (M, 2026-12-30), GHSA-xwfw-pfg9-9rrw (M, 2026-12-14) |
| Tool gating / action control | 32 | GHSA-2crf-g8wh-8794 (M, 2026-12-01), GHSA-3297-5ffv-q559 (M, 2026-12-30), GHSA-3558-cmm4-jc9h (H, 2026-12-01), GHSA-3gwj-65c8-f7f3 (L, 2026-12-01), GHSA-3p4r-g8cg-6r5m (M, 2026-12-30), GHSA-3rm5-h777-mmhw (H, 2026-12-01), GHSA-467f-qpmx-x8v4 (M, 2026-12-30), GHSA-53wc-rf5h-fgpx (L, 2026-12-01), GHSA-55qg-5j55-v78w (M, 2026-12-30), GHSA-592j-hmmj-89jw (M, 2026-12-14), GHSA-6rjm-hxfg-fwxp (M, 2026-12-30), GHSA-722v-v7rm-x93c (H, 2026-12-30), GHSA-7pg5-rprx-c7vc (M, 2026-12-30), GHSA-859w-fc8p-96h2 (H, 2026-12-14), GHSA-86r5-pm62-vfw2 (L, 2026-12-01), GHSA-c4ch-fw9p-fgr2 (M, 2026-12-14), GHSA-c4g9-gpj4-px9c (M, 2026-12-30), GHSA-cpfp-qx3f-97j6 (H, 2026-12-30), GHSA-cv78-933w-hmmg (L, 2026-12-30), GHSA-cwmr-cqr4-9f2p (C, 2026-12-14), GHSA-f7fv-h52r-8xj6 (M, 2026-12-01), GHSA-fcx3-hv8m-jq46 (C, 2026-12-01), GHSA-fgph-gvq2-28gv (H, 2026-12-30), GHSA-hpxx-v649-2q4c (M, 2026-12-14), GHSA-jmcw-xg7w-545v (M, 2026-12-30), GHSA-m27c-jrv3-rc79 (C, 2026-12-01), GHSA-mc8v-wp38-6v5j (M, 2026-12-30), GHSA-mv33-vvx2-wph5 (M, 2026-12-30), GHSA-pjr4-8mj4-3r2m (H, 2026-12-30), GHSA-v5v4-vwwx-7gf2 (M, 2026-12-30), GHSA-vcw6-3v7p-m2p3 (M, 2026-12-30), GHSA-x74w-mcqq-g9jv (M, 2026-12-30) |
| Secrets / credentials | 21 | GHSA-7c4v-2522-f6rj (H, 2026-12-14), GHSA-7m4q-5px5-ch42 (M, 2026-12-30), GHSA-8g8c-cj8r-3x3m (H, 2026-12-01), GHSA-8rf2-rphq-f7j4 (M, 2026-12-30), GHSA-8wjf-3f36-xq25 (H, 2026-12-14), GHSA-92gq-pmwq-3qcw (M, 2026-12-30), GHSA-g4mw-cg56-22h8 (M, 2026-12-30), GHSA-h49m-p2j3-fwpw (H, 2026-12-30), GHSA-hx8x-gv73-7wxh (M, 2026-12-30), GHSA-m4h4-qcv8-x4c8 (H, 2026-11-21), GHSA-mq67-2pqw-xhc6 (H, 2026-12-14), GHSA-mrv3-x6wx-g4w2 (L, 2026-12-14), GHSA-pm4x-324j-fwfj (M, 2026-12-14), GHSA-q37j-63cc-cr7p (M, 2026-12-01), GHSA-rp7j-jcfr-q3qw (H, 2026-12-30), GHSA-vcmh-866g-f4x2 (M, 2026-12-30), GHSA-vh6w-8q8w-qc48 (L, 2026-12-14), GHSA-wfhx-x3f7-g5pw (M, 2026-12-30), GHSA-wmcc-wqq5-h7m8 (H, 2026-11-21), GHSA-wvw6-2jj4-h35g (M, 2026-12-30), GHSA-xwvc-5xf4-7g5g (M, 2026-12-30) |
| Filesystem / workspace | 12 | GHSA-3p3q-p7m9-w8f7 (H, 2026-12-01), GHSA-4vf8-p544-cpcj (H, 2026-12-30), GHSA-5qcf-j7r4-585x (M, 2026-12-30), GHSA-8539-g4w3-pxwv (H, 2026-12-14), GHSA-cqpr-fpqr-3c8m (H, 2026-12-01), GHSA-fqvh-fxhq-4wxf (H, 2026-12-01), GHSA-gm49-hfpg-94jq (H, 2026-12-30), GHSA-hcmg-76vw-8c4v (H, 2026-12-14), GHSA-j734-qc49-62qv (L, 2026-12-30), GHSA-pvm4-cqq9-43gf (H, 2026-12-30), GHSA-r7q2-923j-j8wr (M, 2026-12-01), GHSA-wc3q-x4pj-qp5r (M, 2026-12-30) |
| Supply chain / release | 6 | GHSA-2397-f9c2-692q (H, 2026-12-30), GHSA-79rr-g767-49f9 (M, 2026-12-30), GHSA-h7g8-472j-7hxr (L, 2026-12-30), GHSA-jh25-wxvm-wgwm (H, 2026-12-30), GHSA-prm8-vw2v-wjwh (C, 2026-12-01), GHSA-x4gg-hv37-rv7m (C, 2026-12-30) |
| Auth / session / access | 5 | GHSA-36r2-63p8-v73q (M, 2026-12-30), GHSA-4rw7-fmfh-3qqq (M, 2026-12-30), GHSA-g669-c7wm-fgx7 (M, 2026-12-30), GHSA-ph8r-37v4-qqmq (H, 2026-12-01), GHSA-q4j5-2wwq-gmq5 (H, 2026-11-05) |
| Prompt injection / untrusted content | 5 | GHSA-378j-3gmc-33xr (H, 2026-12-14), GHSA-655c-86p6-hhx5 (H, 2026-12-30), GHSA-9fqx-7xv3-gj58 (C, 2026-12-01), GHSA-m3vx-vjvr-fqp2 (C, 2026-12-30), GHSA-mj5p-5jq2-5wwm (H, 2026-12-30) |
| Availability / resources | 3 | GHSA-32qv-pp5x-ffmq (M, 2026-12-14), GHSA-8f9f-9vxv-3mj5 (M, 2026-12-30), GHSA-v94j-9pg3-pm5p (M, 2026-12-30) |
| Browser / web UI | 2 | GHSA-3vq4-8vww-6v2r (M, 2026-12-01), GHSA-p3h6-j5w2-883w (M, 2026-12-14) |
| Other | 1 | GHSA-gxx4-23m5-fg37 (M, 2026-12-30) |

## Приложение B. Источники и объёмы снимка

### B.1 Запросы и объёмы снимка (2026-12-31)

Отдельные файлы с сырыми ответами не прикладываются: все числа сведены в таблицы и приложения этого документа; исходные ответы API воспроизводятся указанными запросами.

| Данные | Запрос | Объём | Где в документе |
|---|---|---|---|
| Каталог | `GET /repos/{owner}/{repo}`, `GET /releases/latest` (поля лицензии, звёзд, форков, дат) | 25 живых репозиториев + `Autumn-27/ARTEX` (404) | §3 |
| Advisories ARTEX | `GET /repos/BaaRai/ARTEX/security-advisories?per_page=100` + курсорная страница | 127 записей: ghsa_id, cve_id, severity, published_at, summary, vulnerabilities, credits, `_class`; описания просмотрены для проверки упоминаний форков, в документ не включены | §8.1, приложение A |
| Advisories остальных репозиториев | тот же endpoint по каждому репозиторию каталога | 25 репозиториев; ненулевые: ARTEX 127, langgraph 14, agent-framework 8, prowler 6, OpenHands 1, software-agent-sdk 2, Decepticon 1 | §8.2 |
| Форки, уровень 1 | `GET /repos/{owner}/{repo}/forks?sort=newest` постранично | 69 008 записей; `forks_count` в сумме 71 586 | §6.2 |
| Форки, уровень 2 | `GET /repos/{upstream}/compare/{base}...{owner}:{branch}` | 744 сравнения (статус, ahead_by, behind_by, файлы до 300; 37 ответов 404) | §6.2, §6.3 |
| Шорт-лист, уровень 3 | фильтр по путям в списке файлов сравнения | 138 ahead-форков, из них 60 с совпадениями | §6.3, приложение C |
| Упоминания | `GET /search/issues?q=repo:{upstream}+author:{owner}` (9 владельцев); `GET /repos/{slug}/releases?per_page=100` (4 агента); `security-advisories` (127 описаний) | issues/PR: 3 совпадения; релизы: 3 владельца форков в заметках ARTEX; advisories: 0 | §6.1 |
| HEAD веток по умолчанию | `GET /repos/{owner}/{repo}/commits?per_page=1` | 12 репозиториев | §B.2 |

### B.2 Ключевые источники

Репозитории: `https://github.com/BaaRai/ARTEX`, `https://github.com/openhackai/OpenHack`, `https://github.com/BitterSecurity/Decepticon`, `https://github.com/SnailSploit/Claude-Red`, `https://github.com/zWorldDz/hexbrainai`, `https://github.com/hackerspider1/hexbrainai.com`, `https://github.com/duozokker/bridge-anything`, `https://github.com/dalpan/Pretexta`. Advisory: `https://github.com/BaaRai/ARTEX/security/advisories/GHSA-<id>`, `https://github.com/BitterSecurity/Decepticon/security/advisories/GHSA-g5f9-3xfg-p9mf`.

HEAD веток по умолчанию на 2026-12-31 (полные SHA): `BaaRai/ARTEX` — `435500e89969469a6911544cfdf1ad35f1692833`; `openhackai/OpenHack` — `31279bcc6d76ed8a1ef0aa4432a695e4d07ddb9f`; `BitterSecurity/Decepticon` — `ec66df467c98ab94074140438f9bd621d251b3bc`; `SnailSploit/Claude-Red` — `6196ba7464662de34e8744d359f175d1a7bca530`; `zWorldDz/hexbrainai` и `hackerspider1/hexbrainai.com` — `17efc766bbe2ef1138c411acfcfddbc9e66cdf42`; `duozokker/bridge-anything` — `170c2c3903ad5d845d110ad1b58a6582841da130`; `dalpan/Pretexta` — `c1c4834f107ccdd4047be8a1e426251111f1f663`; `langchain-ai/langgraph` — `72319860b86fce92239489bb278d7f775cb6d9af`; `microsoft/agent-framework` — `ad780750a9ef4f39efcf28c93973100c6359ea79`; `All-Hands-AI/OpenHands` — `0451ea0a9d616bdd23297fc439e4b4eed999dc8a`; `OpenHands/software-agent-sdk` — `de083aaac0ffa744f25bca5ff09adcd10b892a57`.

Цитированные в тексте строки кода (ARTEX, OpenHack, Decepticon, PQReadiness) относятся к этим коммитам и к `HEAD` рабочего дерева PQReadiness на 2026-12-31; при изменении проектов номера строк могут сдвинуться.

Документ подготовлен в режиме только чтения: код, тесты, зависимости и Git-история не изменялись; созданы только файлы в `docs/ai-audit-2026-12/`.

## Приложение C. Шорт-лист форков уровня 3 (138 форков с `ahead_by > 0`)

Данные снимка 2026-12-31. Формат записи: `` `fork` (ahead, файлов, ★, push, путей) `` — уникальных коммитов, изменённых файлов (`300+` — список обрезан API), звёзд, дата последнего push (ММ-ДД для 2026 года, иначе ГГГГ-ММ-ДД), число путей, совпавших с ключевыми словами безопасности (§6.1). Записи с «путей 0» имеют уникальные коммиты, но не прошли фильтр по путям; отбор — §6.1, сводка по репозиториям и верхние кандидаты — §6.3.

**`BaaRai/ARTEX`** — ahead 29, с путями 21:
`mkilijanek/ARTEX` (2219, 300+, ★5, 12-31, 18); `wxcvm/ARTEX` (559, 300+, ★1, 12-17, 20); `linminer/ARTEX070` (427, 300+, ★6, 12-28, 10); `ryofukutani/ARTEX` (267, 1, ★0, 12-31, 0); `Architect8989/ARTEX-RHODAWKAI` (88, 300+, ★0, 12-31, 15);
`barrier-networks/BARTEX` (83, 300+, ★0, 12-31, 8); `dqxorg/chloe-sentinel` (53, 300+, ★0, 12-31, 16); `Insider77Circle/REVENANT` (51, 85, ★19, 12-27, 2); `cos7/ARTEX-claude-bughunter` (30, 102, ★37, 12-30, 8); `alex-milla/ARTEX-BT` (28, 300+, ★1, 12-22, 14);
`GiggleHacks/ARTHEHX` (24, 140, ★1, 12-22, 12); `pepsi133/ARTEX` (23, 84, ★1, 12-29, 20); `usemanusai/ARTEX-RAVERSE` (22, 300+, ★1, 12-31, 20); `mbelsis/ARTEX` (21, 31, ★1, 12-17, 10); `clauberson/ARTEX` (15, 6, ★2, 12-31, 0);
`renaesop/ARTEX` (15, 83, ★5, 12-31, 3); `HackingByJT/ARTEX` (14, 63, ★1, 12-16, 8); `ProjectZeroDays/ARTEX` (13, 300+, ★2, 11-24, 13); `rickqi/ARTEX` (12, 300+, ★1, 12-26, 20); `syrex1013/ARTEX` (4, 193, ★2, 12-09, 4);
`Whiteoak789/Cypher-Agent` (3, 21, ★1, 12-05, 2); `e-tchero/ARTEX` (3, 1, ★1, 11-25, 0); `X3r0Day/ARTEX` (2, 2, ★1, 12-08, 0); `daveitdnss/ARTEX` (2, 1, ★0, 12-31, 0); `moehtetthar9900/ARTEX` (2, 2, ★1, 12-18, 0);
`nazirfx1/AXI` (2, 114, ★1, 12-24, 15); `ciaran-finnegan/artex` (1, 3, ★1, 12-20, 0); `ferrychris/ARTEX` (1, 13, ★1, 12-24, 0); `jonafk555/ARTEX` (1, 44, ★1, 12-18, 4).

**`All-Hands-AI/OpenHands`** — ahead 14, с путями 5:
`SmartManoj/Kevin` (2299, 300+, ★32, 06-30, 8); `oraichain/Thesis` (807, 300+, ★4, 2025-11-21, 0); `ParentSquare/OpenHands` (341, 300+, ★2, 12-26, 6); `adityasoni9998/OpenHands` (208, 0, ★2, 2025-11-18, 0); `coki101/AsterForge` (188, 300+, ★0, 12-31, 7);
`SWE-Gym/OpenHands` (45, 23, ★5, 2025-02-20, 0); `lehcode/oppendevin` (39, 122, ★7, 2024-05-15, 12); `bin123apple/OpenDevin` (21, 2, ★2, 2024-08-15, 0); `shaoyifei96/OpenHands` (17, 26, ★3, 2025-04-24, 3); `huybery/OpenDevin` (3, 3, ★5, 2024-03-27, 0);
`oraios/OpenHands` (2, 6, ★5, 2025-04-21, 0); `hassanrajani/OpenDevin` (1, 1, ★4, 2024-04-08, 0); `rebots-online/OpenDevin` (1, 16, ★2, 10-08, 0); `richardokonicha/OpenDevin` (1, 7, ★0, 12-31, 0).

**`agentskills/agentskills`** — ahead 12, с путями 2:
`Jahid11978/agentskills` (5, 2, ★1, 09-25, 0); `amithaskii/agentskills` (3, 2, ★1, 07-31, 0); `h2k7fv7k8j-byte/agentskills` (3, 2, ★1, 11-22, 0); `sachajw/aiops-agent-skills` (3, 1, ★1, 03-30, 0); `fern-docs-yml/agentskills` (2, 1, ★0, 12-17, 0);
`p-v-q/agentskills-cn` (2, 25, ★0, 12-18, 0); `prosperenergy/agentskills` (2, 2, ★1, 11-01, 0); `Gazar0/agentskills` (1, 1, ★1, 08-09, 0); `Rik-li-abawua/agentskills` (1, 182, ★1, 12-22, 2); `getachewnohe31-pixel/agentskills` (1, 1, ★1, 09-22, 0);
`iamcaglardogan/agentskills` (1, 6, ★1, 11-03, 2); `jtab8/CodexAgentSkills` (1, 1, ★1, 09-11, 0).

**`github/codeql`** — ahead 11, с путями 5:
`microsoft/codeql` (1707, 300+, ★28, 12-30, 1); `Vozec/codeql-php` (356, 300+, ★5, 10-18, 2); `atalanrafael-jpg/codeql` (20, 300+, ★1, 12-30, 0); `zongruxie1/codeql` (16, 300+, ★2, 04-14, 2); `KOSASIH/codeql` (4, 2, ★2, 2022-12-08, 1);
`SkyN9ne/CodeQL` (4, 1, ★5, 2024-10-15, 0); `jarlungoodoo73/codeql-jarlungoodoo73` (4, 1, ★2, 2025-12-03, 0); `trailofbits/codeql` (3, 4, ★2, 05-12, 2); `CipherTube/code-l-cypherTube` (2, 1, ★1, 08-09, 0); `mojealterego/codeql` (1, 1, ★1, 11-29, 0);
`parkersolobino0-droid/codeql` (1, 1, ★1, 11-12, 0).

**`langchain-ai/langgraph`** — ahead 10, с путями 1:
`ai-forever/gigagraph` (97, 50, ★17, 2024-10-29, 1); `Sid-V5/langgraph` (7, 2, ★1, 02-17, 0); `NirDiamant/langgraph` (6, 1, ★50, 2025-08-22, 0); `AllenYaWang/langgraph_MyStudy` (5, 1, ★1, 12-27, 0); `Ramakrishna1967/langgraph` (4, 1, ★2, 02-11, 0);
`MukundaKatta/langgraph` (2, 3, ★1, 12-27, 0); `ai-service-incubator/eva-bot` (2, 2, ★3, 2024-04-21, 0); `mojealterego/langgraph` (2, 2, ★1, 11-29, 0); `needle-ai/langgraph-needle` (2, 4, ★3, 2025-01-05, 0); `wachawo/langgraph` (2, 8, ★2, 05-10, 0).

**`openhackai/OpenHack`** — ahead 10, с путями 3:
`MathBorgess/OpenHack` (138, 300+, ★0, 12-31, 20); `ZanderoDev/Oh-My-OpenHack` (13, 49, ★5, 12-26, 1); `24jov/RedHarness` (12, 164, ★0, 12-31, 4); `uchidakoichi/OpenHack` (5, 12, ★0, 12-29, 0); `AnnChariya/OpenHackFork` (2, 1, ★0, 12-29, 0);
`LilianHz/OpenHack` (2, 21, ★0, 12-31, 0); `jameszatokyo17-png/OpenHackFork` (2, 1, ★0, 12-29, 0); `patipat484848-arch/OpenHackFork` (2, 1, ★0, 12-29, 0); `preferjetaime/OpenHackFork` (2, 1, ★0, 12-29, 0); `Eyadkelleh/OpenHack` (1, 21, ★0, 12-29, 0).

**`prowler-cloud/prowler`** — ahead 8, с путями 4:
`ksecai/prowler-fast` (412, 300+, ★1, 2025-01-10, 11); `bridgecrewio/prowler` (133, 48, ★12, 2022-02-10, 0); `KushalVenkatesh/prowler` (25, 73, ★2, 2022-07-25, 3); `trycompai/prowler` (25, 8, ★13, 08-17, 1); `Jeevan-88/prowler` (11, 6, ★1, 04-09, 0);
`Fortreum/prowler` (8, 2, ★1, 2025-03-12, 0); `mberger/aws-cis-security-benchmark` (7, 159, ★4, 2019-10-29, 0); `cr0hn/prowler` (1, 2, ★2, 2024-11-07, 2).

**`SnailSploit/Claude-Red`** — ahead 6, с путями 4:
`ansulev/claude-red` (18, 45, ★0, 12-12, 2); `HCuri1/Claude-Red` (6, 69, ★1, 11-09, 6); `mileadevx/Claude-Red` (5, 4, ★0, 12-30, 0); `AngeliqueDawnbringer/Claude-Red` (2, 4, ★0, 12-29, 1); `alexlemosrj/Claude-Red` (1, 4, ★0, 11-28, 1);
`chizee/Claude-Red` (1, 1, ★0, 12-20, 0).

**`RhinoSecurityLabs/pacu`** — ahead 5, с путями 2:
`austinsonger/pacu` (2, 1, ★1, 02-20, 0); `barrier-networks/pacu` (2, 8, ★0, 11-29, 3); `antonhibl/lupus` (1, 217, ★0, 12-22, 20); `gitAkaal/pacu` (1, 1, ★0, 12-28, 0); `sudo-erasmus/pacu` (1, 2, ★0, 09-03, 0).

**`google/osv-scanner`** — ahead 5, с путями 2:
`DataDog/osv-scanner` (422, 300+, ★4, 2025-06-24, 0); `Wbaker7702/osv-scanner` (25, 31, ★1, 06-26, 1); `jwillker/osv-scanner` (12, 6, ★1, 2023-01-09, 0); `0ai-Cyberviser/osv-scanner` (5, 5, ★3, 04-16, 1); `another-rex/osv-scanner` (2, 2, ★1, 12-29, 0).

**`BitterSecurity/Decepticon`** — ahead 4, с путями 1:
`abdulwahed-sweden/Hirbaa` (40, 300+, ★1, 12-30, 20); `XFNiubility/Decepticon` (10, 1, ★0, 12-31, 0); `raydeyton21-droid/Decepticon` (2, 5, ★1, 12-16, 0); `ther3ptil31987-prog/Decepticon` (2, 1, ★1, 11-18, 0).

**`HackTricks-wiki/hacktricks`** — ahead 4, с путями 0:
`hack-sam/hacktricks` (14, 1, ★0, 12-30, 0); `ddaza/hacktricks` (2, 3, ★0, 12-23, 0); `oilcrest/hacktricks` (2, 1, ★1, 02-15, 0); `steponeerror/hacktricks` (1, 1, ★1, 2025-09-12, 0).

**`OpenHands/software-agent-sdk`** — ahead 4, с путями 3:
`Pyromind-Dynamics/software-agent-sdk` (2644, 300+, ★0, 12-31, 4); `lyuwen/software-agent-sdk` (78, 93, ★1, 12-14, 9); `ZME7777777/software-agent-sdk` (75, 98, ★0, 12-31, 1); `BobbeysQuirion-cyber/software-agent-sdk` (2, 1, ★1, 01-04, 0).

**`joernio/joern`** — ahead 4, с путями 2:
`TheGreatAutomata/joern` (3100, 37, ★2, 2025-03-07, 0); `Privado-Inc/joern` (233, 188, ★1, 12-30, 1); `Merovea/joern` (23, 300+, ★0, 12-28, 20); `tutucoming/joern` (1, 1, ★1, 2022-06-29, 0).

**`OWASP/www-project-top-10-for-large-language-model-applications`** — ahead 3, с путями 2:
`talesh/www-project-top-10-for-large-language-model-applications` (42, 58, ★4, 04-26, 0); `QueBallSharken/www-project-top-10-for-large-language-model-applications` (2, 1, ★0, 09-06, 1); `mayflower/www-project-top-10-for-large-language-model-applications` (2, 12, ★1, 2024-04-27, 4).

**`semgrep/semgrep`** — ahead 3, с путями 2:
`aryx/osemgrep` (247, 300+, ★4, 11-24, 2); `vivekkhimani/semgrep` (45, 6, ★1, 2025-08-05, 1); `ajinabraham/semgrep` (1, 1, ★1, 2021-04-05, 0).

**`RhinoSecurityLabs/cloudgoat`** — ahead 2, с путями 0:
`TeneBrae93/cloudgoat` (19, 13, ★3, 05-25, 0); `gitezri/cloudgoat` (14, 3, ★1, 2024-03-13, 0).

**`microsoft/agent-framework`** — ahead 2, с путями 1:
`deanwenchen/agent-framework` (7, 6, ★1, 12-03, 0); `jpalvarezl/agent-framework` (5, 24, ★0, 12-23, 1).

**`cryptohack/cryptohack-docker`** — ahead 1, с путями 0:
`vishiswoz/cryptohack-docker` (18, 3, ★2, 2024-01-13, 0).

**`hackerspider1/hexbrainai.com`** — ahead 1, с путями 0:
`r0br00ks/hexbrainai.com` (11, 13, ★0, 12-03, 0).
