# FORK_RANKING_AND_SELECTION — Stage 1

Дата исследования: **2027-01-01** (локальная дата пользователя).
Исторический snapshot: **2026-12-31**.
Фиксация SHA выбранных форков: **2026-12-31 23:44 UTC** (уже 2027-01-01 в локальном поясе пользователя).
Статус: **Stage 1 завершён; Stage 2 не начат**.

Ревизия 2027-01-01 (изменён только этот документ): уточнено правило 60 → 25 и статусы не включённых кандидатов; уточнена семантика M/V/R (V=2 — только прочитанный код, видимые тесты без чтения дают V=1); баллы кандидатов с видимыми, но не прочитанными тестами пересчитаны (V=2 → V=1, балл −1) без изменения состава Selected/Reserve; закреплённые SHA 15 Selected перепроверены через read-only GitHub API. Вторая ревизия 2027-01-01: обоснован порог ≥6; зафиксировано, что Selected — кандидаты для углублённой проверки на закреплённых SHA; уточнено, на какой ревизии подтверждён V=2; статусы §6.3 отнесены только к видимой части diff. Других файлов ревизии не создавали и не изменяли.

Документ фиксирует только методику рейтинга, рейтинги и выбор первой группы форков. Он не содержит вердиктов Adopt/Adapt/Reject для механизмов, не является планом разработки и не запускает изменения в PQReadiness.

## 1. Границы Stage 1 и согласованные условия

- Работа выполнена строго read-only по отношению к коду, тестам, существующим документам и `docs/ai-audit-2026-12/evidence/`.
- Создан только согласованный каталог `docs/ai-audit-2026-12/fork-research-2027-01/` и этот первый документ.
- Ревизия 2027-01-01 правит только `FORK_RANKING_AND_SELECTION.md`; новых файлов, изменений кода, тестов, `evidence/` и Git-операций нет.
- Сторонний код не запускался, внешние зависимости не устанавливались, Git-операции (commit, push, PR, merge) и публикация не выполнялись.
- Snapshot `docs/ai-audit-2026-12/evidence/` не перезаписывался и не изменялся.
- Для выбранных 15 форков зафиксированы SHA, default branch и лицензия через read-only GitHub REST API; эти метаданные записаны только в данный документ, а не в `evidence/`.
- Итоговая работа по механизмам должна оставаться архитектурно-практической: для каждого перспективного механизма позже должны быть даны улучшение, существующий пробел, место размещения, переиспользуемые компоненты, способ проверки корректности и коммерческая польза. Никакие идеи из этого документа не превращаются в автоматические задачи разработки.

### 1.1. Обязательная волна B не смешивается с рейтингом форков

Согласованная вторая выборка из восьми специализированных проектов является обязательной для технического разбора. Она не участвует в рейтинге форков, не заменяется упоминанием в матрице и не может быть закрыта предварительным обзором.

Зарезервированные идентичности волны B:

1. ShorSight (`BeyondShor`).
2. KalPQC (`Kalmantic`).
3. pqaudit — `techwithshadab/pqaudit`, не `PQCWorld/pqaudit`.
4. pqready — MCP-пакет, не `Hopline-AI/pqready`.
5. Q-Trust — компонент `qtrust-inspector` в составе Q-Trust.
6. QRAMM (`CSNP`).
7. `PQCWorld/pqaudit` — отдельный JS/TS-сканер.
8. `Hopline-AI/pqready` — Go, TLS/SSH/STARTTLS-пробы.

Для каждого из восьми в Part II документа `SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md` должны быть закреплены canonical URL, commit SHA, дата чтения, лицензия, зависимости, точки входа, механизмы, подтверждённые кодом и тестами, и отдельно — утверждения, существующие только в README. QRAMP/CSNP остаётся контекстом и не становится девятым элементом без отдельного согласования.

### 1.2. Согласованный набор итоговых документов

Документов ровно пять; шестой файл не создаётся:

1. `FORK_RANKING_AND_SELECTION.md` — этот документ.
2. `FORK_ARCHITECTURE_REVIEWS.md`.
3. `FORK_FEATURES_AND_COMPONENTS_MATRIX.md`.
4. `PQREADINESS_ARCHITECTURE_ADOPTION_PLAN.md`.
5. `SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md` (волна B размещается в Part II).

## 2. Источники, полнота и ограничения snapshot

### 2.1. Проверенные файлы

Контрольные суммы проверены командой `sha256sum -c SHA256SUMS.txt` в `docs/ai-audit-2026-12/evidence/`: на Stage 1 — все 7 файлов — `OK`; после фиксации 2027-01-01 (добавлены 5 производных JSON) — все 12 файлов — `OK`.

| Файл snapshot | Что содержит | Использование в Stage 1 |
|---|---|---|
| `fork-triage-2026-12-31.json` | Агрегаты по 25 upstream-репозиториям. | Воронка отбора и ограничения полноты. |
| `fork-compare-2026-12-31.json` | 744 сравнения форков с upstream; 707 успешных, 37 ошибок 404. | Рейтинг популярности и характеристики кандидатов. |
| `fork-compare-ahead-2026-12-31.json` | 138 форков с `ahead_by > 0`; у 60 есть `sec_hits`. | Технический шорт-лист. |
| `catalog-2026-12-31.json` | 26 строк каталога, из них 1 ошибка 404 (`Autumn-27/ARTEX`). | Список upstream-проектов. |
| `head-commits-2026-12-31.json` | Закреплённые HEAD для 12 upstream-проектов. | Контекст snapshot; не SHA форков. |
| `advisories-artex-2026-12-31.json`, `advisories-other-repos-2026-12-31.json` | Advisory-данные. | В рейтинге форков не использовались. |

### 2.2. Воронка snapshot

| Этап | Число | Ограничение |
|---|---:|---|
| Получено записей форков по 25 upstream | 69 008 | Сумма `forks_count` по каталогу — 71 586; расхождение уже описано в `evidence/README.md`. |
| `forks_count` по каталогу | 71 586 | Не равно числу фактически полученных записей. |
| Возраст форка более 24 часов | 9 698 | Это `pushed_at - created_at > 24h`, а не «изменён за последние 24 часа». |
| Форки со звёздами > 0 | 2 841 | — |
| Звёзды > 0 и возраст > 24 часов | 741 | — |
| Сравнено с upstream | 744 | 707 успешных сравнений; 37 ошибок 404. |
| Форки впереди upstream (`ahead_by > 0`) | 138 | 12 `ahead` + 126 `diverged`; остальные: 448 `behind`, 121 `identical`. |
| Опережающие со словарным совпадением по security-путям | 60 | `sec_hits` — эвристика по путям, не доказательство качества или уязвимости. |

Правило формирования сравниваемой выборки по журналу snapshot: для 8 core-репозиториев брались все форки со звёздами > 0 и возрастом > 24 часов, а также до 30 самых новых zero-star форков того же возраста; для остальных 17 upstream — до 40 самых звёздных и до 10 самых новых zero-star форков. Итог — 744 сравнения. Это правило важно для воспроизводимости: выборка не является полной переписью 69 008 форков.

### 2.3. Ограничения, которые нельзя обходить интерпретацией

1. **Полный список 69 008 форков не сохранён в `evidence/`.** Поэтому рейтинг по звёздам в этом документе построен только по 707 успешным сравнениям и явно помечен как рейтинг сравнённой выборки, а не всей популяции форков.
2. **37 сравнений вернули 404.** Они не участвуют в рейтингах и не считаются отсутствующими механизмами.
3. **Списки файлов неполные.** В сохранённом `fork-compare` видно не более 60 путей на запись, но флаг `files_truncated: true` стоит только у 25 успешных сравнений; записи с `files_truncated: false` и `file_count > 60` тоже показывают лишь первые 60 путей. Полным видимый список путей считается только при `files_truncated=false` и `file_count <= 60`. `file_count` может быть 300 и более; видимый путь — сигнал для проверки, а не полный diff.
4. **`sec_hits` — только path/token-эвристика.** Она использовалась для формирования технического шорт-листа из 60, но не как оценка безопасности форка.
5. **В snapshot нет SHA форков и лицензий форков.** Для 15 выбранных форков SHA, ветка и лицензия зафиксированы отдельно через `GET /repos/{owner}/{repo}` и `GET /repos/{owner}/{repo}/commits/{branch}` 2026-12-31 23:44 UTC и внесены в раздел 8.
6. **Момент snapshot и момент фиксации SHA различаются.** Характеристики звёзд, `ahead_by`, `behind_by` и видимые пути относятся к snapshot 2026-12-31; закреплённый SHA мог включить коммиты, появившиеся уже после сборки snapshot в тот же день.
7. **Рейтинг не заменяет глубокий разбор.** Ни один форк не получает вердикт Adopt/Adapt по итогам Stage 1.

## 3. Методика

### 3.1. Два независимых рейтинга

Популярность и техническая ценность намеренно не смешиваются в одну формулу:

- **Рейтинг по звёздам** отвечает на вопрос «какие форки заметны сообществу». Он считается внутри upstream-репозитория, чтобы форки разных базовых проектов не сравнивались по несопоставимым звёздам.
- **Технический рейтинг** отвечает на вопрос «какой переиспользуемый механизм или подсистема могут представлять архитектурный интерес для PQReadiness». Звёзды в него не входят; они используются только как tie-breaker и как отдельный контекст.
- **Совмещённый шорт-лист** — объединение популярного и технического шорт-листов. Выбор первой группы делается по техническому основанию; популярность помогает не потерять заметные проекты, но не подменяет доказательства.

### 3.2. Формирование Popularity shortlist

Для каждого upstream-репозитория среди 707 успешных сравнений:

1. оставляются только форки с `ahead_by > 0` (у них есть собственные изменения, а не только отставание);
2. сортировка по звёздам по убыванию, затем по дате push, затем по `ahead_by`;
3. берётся один лучший форк на upstream.

Получилось 20 записей (в 20 upstream есть опережающие форки). Отдельно в разделе 4 приведён глобальный топ-20 по звёздам, включая отстающие и неизменённые форки, чтобы не скрывать популярность, не подкреплённую изменениями.

### 3.3. Формирование Technical shortlist и шкала M/V/R

Из 138 опережающих форков отобраны 60 с непустым `sec_hits` — это технический короткий список, а не 60 доказанных механизмов. Правило отбора 25 финалистов из 60 и таблицы решений — в §6.1–6.3; оценка M/V/R применяется только к 25 финалистам.

- **M (mechanism, 0–4):** 4 — механизм подтверждён прочитанным исходным кодом в `SOURCE_REVIEW_CHANGE_FAMILIES.md` (F1–F4, F6–F10); 3 — новая подсистема видна по путям и тестам, но её реализация не читалась (гипотеза для Stage 2, не подтверждённый механизм); 2 — частичный или смежный механизм виден по путям без достаточного подтверждения; 1 — только документация/план; 0 — нет свидетельств.
- **V (verification evidence, 0–2):** 2 — поведение подтверждено прочитанным исходным кодом на коммите, указанном в `SOURCE_REVIEW_CHANGE_FAMILIES.md` (ревизия прежнего source review; у 7 из 8 форков она отличается от закреплённого SHA из §8, проверка на закреплённом SHA входит в Stage 2); если утверждение опирается на тест, прочитано и содержание теста. V=2 стоит только у восьми форков (девять семейств F1–F4, F6–F10), разобранных в прежнем source review; 1 — предварительный сигнал: тестовые файлы/проверочные скрипты или контракт видны по путям либо коммит отмечен в прежнем review, но их содержание не читалось; 0 — сигнала проверки нет. Наличие тестового пути без чтения теста даёт максимум V=1.
- **R (relevance to PQReadiness, 0–2):** 2 — прямое попадание в направления исследования (policy/scope, sandbox/egress, evidence, verification, detectors, context/delegation, reporting); 1 — смежное направление (LLM-провайдеры, enterprise-интеграции, red-team/anti-deception); 0 — вне темы.

Итог — **0–8**. Оценка нужна только для приоритизации исследования и не означает, что механизм будет принят. Порог первой группы: **балл ≥6**. После применения семантики V выше у 8 Selected балл 8 (M=4, V=2), у 7 новых Selected — 6 (M=3, V=1; у пяти из них в первоначальной версии стояло 7 из-за V=2 за видимые тесты, у двух — уже 6), у всех 10 Reserve — не более 5 (у трёх Reserve балл также снижен на 1 из-за V=2 за видимые тесты). Поэтому Selected = все кандидаты с баллом ≥6, Reserve = все с баллом <6; tie-break для границы групп не требуется. Внутри равного балла порядок задаёт подтверждённость (M=4 раньше M=3), затем покрытие направлений.

Почему порог — ≥6. Максимум шкалы — 8. Новая подсистема с непрочитанным кодом (M=3) не может получить V выше 1, поэтому её максимум — 3 + 1 + 2 = 6, и он достигается только при прямом попадании в направления PQReadiness (R=2). Подтверждённый прочитанным кодом механизм (M=4, V=2) даёт 8 при R=2. Частичный или смежный механизм (M=2) при V≤1 набирает не более 5 даже при R=2. На текущем наборе 25 финалистов балл ≥6 эквивалентен условию «M ≥ 3 и R = 2»: в первую группу попадают кандидаты с подтверждённым механизмом либо с гипотезой о новой подсистеме, прямо относящейся к направлениям исследования; остальные остаются в резерве. Порог задаёт порядок углублённой проверки в Stage 2, а не оценку качества форка и не разрешение на перенос.

Важно не смешивать шкалы: числа `4.80`, `4.35`, `4.15`, `3.95`, `3.65` в таблице §6.2 обозначены как **SR-score** — это score прежнего source review `SOURCE_REVIEW_CHANGE_FAMILIES.md` по формуле `0.35·S + 0.25·B + 0.25·P + 0.15·C`, шкала 1–5, порог 3.50. SR-score и M/V/R — разные шкалы; их нельзя сравнивать или складывать.

### 3.4. Объединённый шорт-лист и отбор

- Popularity shortlist: **20**.
- Technical shortlist: **60**.
- Пересечение: **10**.
- Объединённый шорт-лист: **20 + 60 − 10 = 70**.
- Всего отобрано для первой группы: **15** (верхняя граница согласованного диапазона 10–15).
- Резерв: **10**.
- Не включено в 25 финалистов: **35** из технического шорт-листа (34 — по правилам E1–E4, 1 (`jonafk555/ARTEX`) — отложен по пересечению с F1/F6; §6.1, §6.3).
- Правило первой группы: Selected — все 15 финалистов с баллом M/V/R ≥6; Reserve — все 10 финалистов с баллом ≤5 (§3.3).

Из 15 отобранных только два (`SmartManoj/Kevin`, `lyuwen/software-agent-sdk`) входят в Popularity shortlist; это ожидаемо: популярность не является техническим основанием. Ни один кандидат не выбран только за звёзды.

## 4. Рейтинг по звёздам

Глобальный топ-20 среди 707 успешных сравнений snapshot:

| Звёзды | Форк | Upstream | Статус | Ahead | Behind | Файлов | Push |
|---:|---|---|---|---:|---:|---:|---|
| 50 | `NirDiamant/langgraph` | `langchain-ai/langgraph` | diverged | 6 | 5 805 | 1 | 2025-08-22 |
| 37 | `cos7/ARTEX-claude-bughunter` | `BaaRai/ARTEX` | diverged | 30 | 248 | 102 | 2026-12-30 |
| 32 | `SmartManoj/Kevin` | `All-Hands-AI/OpenHands` | diverged | 2 299 | 4 708 | 300 | 2026-06-30 |
| 28 | `microsoft/codeql` | `github/codeql` | diverged | 1 707 | 2 096 | 300 | 2026-12-30 |
| 20 | `AliZakaee/ARTEX` | `BaaRai/ARTEX` | behind | 0 | 374 | 0 | 2026-12-28 |
| 20 | `geekan/OpenDevin` | `All-Hands-AI/OpenHands` | behind | 0 | 9 628 | 0 | 2024-04-01 |
| 19 | `Insider77Circle/REVENANT` | `BaaRai/ARTEX` | diverged | 51 | 2 605 | 85 | 2026-12-27 |
| 17 | `ai-forever/gigagraph` | `langchain-ai/langgraph` | diverged | 97 | 5 149 | 50 | 2024-10-29 |
| 13 | `trycompai/prowler` | `prowler-cloud/prowler` | diverged | 25 | 2 672 | 8 | 2026-08-17 |
| 13 | `invariantlabs-ai/OpenDevin` | `All-Hands-AI/OpenHands` | behind | 0 | 7 606 | 0 | 2024-09-19 |
| 12 | `bridgecrewio/prowler` | `prowler-cloud/prowler` | diverged | 133 | 8 575 | 48 | 2022-02-10 |
| 10 | `stephentoub/agent-framework` | `microsoft/agent-framework` | behind | 0 | 2 910 | 0 | 2026-02-11 |
| 9 | `deeptesh-rout/codeql` | `github/codeql` | behind | 0 | 24 111 | 0 | 2024-07-31 |
| 8 | `mdancho84/langgraph` | `langchain-ai/langgraph` | behind | 0 | 3 092 | 0 | 2025-03-13 |
| 8 | `daytona/OpenHands` | `All-Hands-AI/OpenHands` | behind | 0 | 6 021 | 0 | 2026-07-24 |
| 7 | `zqxwce/Claude-Red` | `SnailSploit/Claude-Red` | behind | 0 | 33 | 0 | 2026-05-07 |
| 7 | `rstar327/OpenHands` | `All-Hands-AI/OpenHands` | behind | 0 | 3 428 | 0 | 2026-03-11 |
| 7 | `lehcode/oppendevin` | `All-Hands-AI/OpenHands` | diverged | 39 | 9 317 | 122 | 2024-05-15 |
| 6 | `linminer/ARTEX070` | `BaaRai/ARTEX` | diverged | 427 | 1 383 | 300 | 2026-12-28 |
| 6 | `mdancho84/OpenDevin` | `All-Hands-AI/OpenHands` | behind | 0 | 8 964 | 0 | 2024-05-16 |

Наблюдения:

- 10 из 20 записей — `behind` с `ahead_by = 0`, то есть популярный форк может не содержать собственных изменений.
- Верхняя строка (`NirDiamant/langgraph`, 50 звёзд) имеет всего 1 изменённый файл — популярность не равна архитектурной ценности.
- `microsoft/codeql` (28 звёзд) идёт от `github/codeql`, а не от ARTEX/OpenHands; его видимая часть в snapshot — в основном CI-пути, без изолированного переносимого механизма.
- Самый заметный активный форк ARTEX — `cos7/ARTEX-claude-bughunter` (37 звёзд, 30 ahead, 102 файла, тесты bridge), но он смежный по теме (LLM-провайдер, не ядро security-механизмов) и поэтому попал в резерв, а не в первую группу.

## 5. Popularity shortlist

Правило: один самый звёздный опережающий форк на upstream (20 upstream с `ahead_by > 0`).

| Upstream | Выбранный популярный форк | Звёзды | Ahead | Behind | Push |
|---|---|---:|---:|---:|---|
| `All-Hands-AI/OpenHands` | `SmartManoj/Kevin` | 32 | 2 299 | 4 708 | 2026-06-30 |
| `BaaRai/ARTEX` | `cos7/ARTEX-claude-bughunter` | 37 | 30 | 248 | 2026-12-30 |
| `BitterSecurity/Decepticon` | `abdulwahed-sweden/Hirbaa` | 1 | 40 | 268 | 2026-12-30 |
| `HackTricks-wiki/hacktricks` | `oilcrest/hacktricks` | 1 | 2 | 4 588 | 2026-02-15 |
| `OWASP/www-project-top-10-for-large-language-model-applications` | `talesh/www-project-top-10-for-large-language-model-applications` | 4 | 42 | 2 | 2026-04-26 |
| `OpenHands/software-agent-sdk` | `lyuwen/software-agent-sdk` | 1 | 78 | 2 565 | 2026-12-14 |
| `RhinoSecurityLabs/cloudgoat` | `TeneBrae93/cloudgoat` | 3 | 19 | 2 | 2026-05-25 |
| `RhinoSecurityLabs/pacu` | `austinsonger/pacu` | 1 | 2 | 567 | 2026-02-20 |
| `SnailSploit/Claude-Red` | `HCuri1/Claude-Red` | 1 | 6 | 10 | 2026-11-09 |
| `agentskills/agentskills` | `Rik-li-abawua/agentskills` | 1 | 1 | 32 | 2026-12-22 |
| `cryptohack/cryptohack-docker` | `vishiswoz/cryptohack-docker` | 2 | 18 | 3 | 2024-01-13 |
| `github/codeql` | `microsoft/codeql` | 28 | 1 707 | 2 096 | 2026-12-30 |
| `google/osv-scanner` | `DataDog/osv-scanner` | 4 | 422 | 1 771 | 2025-06-24 |
| `hackerspider1/hexbrainai.com` | `r0br00ks/hexbrainai.com` | 0 | 11 | 0 | 2026-12-03 |
| `joernio/joern` | `TheGreatAutomata/joern` | 2 | 3 100 | 1 567 | 2025-03-07 |
| `langchain-ai/langgraph` | `NirDiamant/langgraph` | 50 | 6 | 5 805 | 2025-08-22 |
| `microsoft/agent-framework` | `deanwenchen/agent-framework` | 1 | 7 | 247 | 2026-12-03 |
| `openhackai/OpenHack` | `ZanderoDev/Oh-My-OpenHack` | 5 | 13 | 89 | 2026-12-26 |
| `prowler-cloud/prowler` | `trycompai/prowler` | 13 | 25 | 2 672 | 2026-08-17 |
| `semgrep/semgrep` | `aryx/osemgrep` | 4 | 247 | 2 162 | 2026-11-24 |

### 5.1. Кандидаты, попавшие только в Popularity shortlist

Эти 10 форков не входят в технический шорт-лист из 60 (`sec_hits` отсутствует) и исключены из первой группы:

| Форк | Звёзды / Ahead | Причина исключения |
|---|---:|---|
| `DataDog/osv-scanner` | 4 / 422 | Dependency scanner; push 2025-06-24, более 12 месяцев до snapshot; нет `sec_hits`. |
| `NirDiamant/langgraph` | 50 / 6 | 1 изменённый файл, push 2025-08-22; популярность не подкреплена архитектурным изменением. |
| `TeneBrae93/cloudgoat` | 3 / 19 | Небольшой форк cloudgoat, 13 файлов, нет подтверждённого механизма для PQReadiness. |
| `TheGreatAutomata/joern` | 2 / 3 100 | Push 2025-03-07; форк большой, но устарел и не даёт свежего проверяемого механизма в snapshot. |
| `austinsonger/pacu` | 1 / 2 | 1 изменённый файл; тривиальный форк. |
| `deanwenchen/agent-framework` | 1 / 7 | Малый форк без видимого теста/механизма; тема agent-framework не приоритет Stage 1. |
| `oilcrest/hacktricks` | 1 / 2 | Документационный форк HackTricks, push 2026-02-15. |
| `r0br00ks/hexbrainai.com` | 0 / 11 | Веб-сайт/контент, 13 файлов, нет технического механизма. |
| `talesh/www-project-top-10-for-large-language-model-applications` | 4 / 42 | OWASP-документ, не исполняемая архитектура. |
| `vishiswoz/cryptohack-docker` | 2 / 18 | Push 2024-01-13; устаревшая Docker-обвязка. |

## 6. Technical shortlist и выбор первой группы

Технический шорт-лист — 60 опережающих форков с `sec_hits > 0`. Ниже: правило 60 → 25, таблица всех 25 финалистов с решением Selected/Reserve и таблица 35 кандидатов, не включённых в 25.

### 6.1. Правило перехода 60 → 25

Исходные 60 — все 138 опережающих форков с непустым `sec_hits` (это не выборка по числу совпадений). Переход 60 → 25 — экспертный скрининг по фиксированным правилам; он выполняется до M/V/R, и к не включённым в 25 скоринг не применяется. Каждое решение по всем 60 зафиксировано в §6.2 (25 финалистов) и §6.3 (35 не включённых).

Правила, в порядке применения:

- **E1 — проверенный отрицательный результат (1).** Конкретный механизм уже разобран в прежнем source review и получил SR-score ниже порога 3.50. Это отрицательный результат по разобранному механизму, а не утверждение, что в форке нет других механизмов.
- **E2 — прежний review не дал подтверждённого переносимого механизма (6).** Внутри различаются `Insufficient evidence` (неполный патч, коммит не разобран из-за бюджета) и `Likely low relevance` (прочитанный коммит оказался точечным исправлением или только документацией). Это не отрицательный результат по всему форку.
- **E3 — порог свежести (9).** `pushed_at` раньше 2026-01-01, то есть более 12 месяцев до snapshot. Это ограничение области Stage 1, а не оценка механизма.
- **E4 — нет положительного сигнала в видимой части diff (18).** Сигналом считается видимый путь к исполняемой подсистеме в одном из направлений PQReadiness (policy/scope, sandbox/egress, evidence, verification, detectors, context/delegation, reporting) или к подтверждающему тесту к ней. Не считаются сигналом `SECURITY.md`, документация, skills-инструкции, UI-страницы входа, CI, benchmark-данные, тестовые фикстуры и предметно чужие модули. Содержимое файлов на шаге E4 не читается. Для каждой строки §6.3 указано, полон ли видимый список путей: полный — только при `files_truncated=false` и `file_count <= 60`; при `file_count > 60` список неполон, даже если `files_truncated` не выставлен. Если список неполон, ставится `Insufficient evidence`, а не «механизма нет»; если полон — `No relevant signal found` или `Likely low relevance`.
- **D1 — отложен по пересечению с выбранными направлениями (1).** `jonafk555/ARTEX` имеет полный список из 44 путей и видимые `guard/*`, `landlock/*`, `intercept/*` — сигнал, пересекающийся с F1/F6. Это не «нет сигнала» и не отрицательный результат: форк не включён в 25 из-за пересечения с уже выбранными направлениями и лимита первой группы; при расширении выборки его следует рассмотреть первым.

Итог: **60 − 1 (E1) − 6 (E2) − 9 (E3) − 18 (E4) − 1 (D1) = 25**. Внутри E4: 12 кандидатов с полным видимым списком (10 — `No relevant signal found`, 2 — `Likely low relevance`) и 6 — с неполным (`Insufficient evidence`). Полный список путей всё равно не является чтением содержимого diff. У всех 15 Selected видимый список путей неполон: `file_count` от 63 до 300, у части стоит `files_truncated=true`; поэтому M=3 у новых кандидатов — гипотеза для Stage 2, а не подтверждённая реализация. Все 15 Selected — кандидаты для углублённой проверки на закреплённых SHA (§8) в Stage 2, а не окончательно подтверждённые технические находки: у 8 механизм подтверждён на коммитах прежнего source review (M=4, V=2), у 7 новых — гипотеза по видимым путям и тестам (M=3, V=1).

### 6.2. Все 25 финалистов: решение Selected или Reserve

Порядок — итоговый приоритет Stage 1: сначала 15 Selected (все с баллом ≥6), затем 10 Reserve (все с баллом ≤5). В колонке «Балл» — M+V+R (0–8). `SR-score` в тексте — score прежнего source review (1–5), не M/V/R. Snapshot-поля относятся к 2026-12-31; SHA и лицензия — к закреплённой ревизии из §8.

| # | Форк | M/V/R | Балл | Решение | Snapshot: звёзды / ahead / behind / файлов | Причина решения и что проверять (Stage 2) |
|---:|---|---|---:|---|---|---|
| 1 | `HackingByJT/ARTEX` | 4/2/2 | 8 | Selected | 1 / 14 / 998 / 63 | Подтверждённое семейство F1: договор области, egress allowlist, глобальная остановка (SR-score 4.80). Проверить границы применения и тесты. |
| 2 | `Architect8989/ARTEX-RHODAWKAI` | 4/2/2 | 8 | Selected | 0 / 88 / 288 / 300 (trunc) | Подтверждённое F2: fail-closed содержимое PEP-каталогов, symlink/TOCTOU, диагностика (SR-score 4.80). Проверить переносимость на sandbox PQReadiness. |
| 3 | `24jov/RedHarness` | 4/2/2 | 8 | Selected | 0 / 12 / 70 / 164 | Подтверждённое F7: adversarial disprover для подтверждённых находок (SR-score 4.35). Проверить контракт ложных срабатываний и стоимость прохода. |
| 4 | `barrier-networks/BARTEX` | 4/2/2 | 8 | Selected | 0 / 83 / 2 968 / 300 (trunc) | Подтверждённое F4: привязка retest-вывода к `evidence_version` (SR-score 4.15); в snapshot также крупные коммиты engagement/auth, ещё не разобранные. |
| 5 | `ZME7777777/software-agent-sdk` | 4/2/2 | 8 | Selected | 0 / 75 / 705 / 98 | Подтверждённое F6: таймаут зависшей async-делегации и публикация прогресса (SR-score 4.15). Проверить совместимость с контрактами SDK. |
| 6 | `Vozec/codeql-php` | 4/2/2 | 8 | Selected | 5 / 356 / 4 626 / 300 (trunc) | Подтверждённое F8: TypeFlow, числовая барьерная инференция и sink для variable-variable (SR-score 4.00). Проверить качество детектора и границы PHP. |
| 7 | `lyuwen/software-agent-sdk` | 4/2/2 | 8 | Selected | 1 / 78 / 2 565 / 93 | Подтверждённое F3: инфраструктурные egress-исключения и общий лимит endpoint'ов (SR-score 3.95). Проверить, как исключения не становятся обходом политики. |
| 8 | `MathBorgess/OpenHack` | 4/2/2 | 8 | Selected | 0 / 138 / 90 / 300 (trunc) | F9/F10 (SR-score 3.65): изоляция login-браузера и ужесточение triage-ready отчётов; плюс 9 крупных коммитов по gates/evidence/reporting в прежнем review. Проверить, какие из них действительно новые механизмы. |
| 9 | `Insider77Circle/REVENANT` | 3/1/2 | 6 | Selected | 19 / 51 / 2 605 / 85 | Не входил в прежний 40-коммитный review. Видны Go-подсистемы `loopc` (ingest, extract, governor gate, capsule, bench/falsification) и `redteam` pinpack, тесты `loopc/bench/*_test.go` (V=1: тесты видны по путям, но не читались). Проверить, является ли это воспроизводимым evidence loop, а не только надстройкой над ARTEX. |
| 10 | `alex-milla/ARTEX-BT` | 3/1/2 | 6 | Selected | 1 / 28 / 2 320 / 300 (trunc) | Новые пути `coverage_ledger`, `fact_input`, `finding_fingerprint`, `budget`, `bedrock_gateway` и тесты (V=1: не читались); прямое попадание в Coverage Ledger. **Лицензия GitHub API: `NOASSERTION` при фиксации; см. §8** — сначала проверить LICENSE в закреплённом SHA; до этого никакого копирования кода. |
| 11 | `wxcvm/ARTEX` | 3/1/2 | 6 | Selected | 1 / 559 / 997 / 300 (trunc) | 20 security-path совпадений, тесты terminal/teardown/budget/chain/network (V=1: не читались); в прежнем review отмечены как неразобранные коммиты по teardown и budget epochs. Проверить идемпотентность очистки и бюджета. |
| 12 | `mkilijanek/ARTEX` | 3/1/2 | 6 | Selected | 5 / 2 219 / 3 312 / 300 (trunc) | Большой активный форк: context projection/dedup, cache prefixes, adversarial lab, history scan, тесты (V=1: не читались); архитектурно широкий, но из-за 2 219 ahead и truncation требует ограниченного обзора, а не чтения всего дерева. |
| 13 | `linminer/ARTEX070` | 3/1/2 | 6 | Selected | 6 / 427 / 1 383 / 300 (trunc) | Compaction, corpus advisor, checkpointing и `agent/coverage_ledger.go`, тесты network/DB/agent (V=1: не читались). Проверить, что относится к контексту/памяти, а что дублирует другие форки. |
| 14 | `Pyromind-Dynamics/software-agent-sdk` | 3/1/2 | 6 | Selected | 0 / 2 644 / 1 456 / 300 (trunc) | В прежнем review отмечены bwrap/namespace и subagent-коммиты, но они не разбирались (V=1); в видимой части snapshot преобладают `.agents` skills. Проверить именно sandbox/namespace-код и тесты на закреплённом SHA. |
| 15 | `SmartManoj/Kevin` | 3/1/2 | 6 | Selected | 32 / 2 299 / 4 708 / 300 (trunc) | Самый звёздный активный форк OpenHands; K8s/remote sandbox и изоляция исполнения; тесты видны по путям, но не читались (V=1). Push 2026-06-30 — 6 месяцев до snapshot, в пределах 12-месячного порога свежести; включён за уникальное runtime-направление. |
| 16 | `nazirfx1/AXI` | 2/1/2 | 5 | Reserve | 1 / 2 / 615 / 114 | `guard/target_gate.go`, untrusted prompt, bash preempt, тесты (V=1: не читались); всего 2 коммита ahead при 114 файлах и 615 behind; пересекается с F1/F6 по gate-тематике. Балл 5 ниже порога 6. |
| 17 | `Privado-Inc/joern` | 2/1/2 | 5 | Reserve | 1 / 233 / 1 214 / 188 | Ruby CPG/dataflow/ReachingDef, 233 ahead, 188 файлов; пересекается с detector-направлением F8; V=1 — код не читался. Балл 5 ниже порога 6. |
| 18 | `microsoft/codeql` | 2/1/2 | 5 | Reserve | 28 / 1 707 / 2 096 / 300 (trunc) | 28 звёзд, 1 707 ahead, но видимая часть — в основном CI-пути; изолированный переносимый механизм в видимой выборке не виден; V=1. Балл 5 ниже порога 6. |
| 19 | `cos7/ARTEX-claude-bughunter` | 2/1/1 | 4 | Reserve | 37 / 30 / 248 / 102 | 37 звёзд, 30 ahead, 102 файла, тесты bridge/failover/OAuth/quota (V=1: не читались). Смежный LLM-провайдерский слой; балл 4 ниже порога 6. |
| 20 | `usemanusai/ARTEX-RAVERSE` | 2/1/1 | 4 | Reserve | 1 / 22 / 349 / 300 (trunc) | Redaction/deception/budget-тесты (V=1: не читались); двойственное назначение (offensive deception), требует отдельной оценки допустимости. Балл 4 ниже порога 6. |
| 21 | `ParentSquare/OpenHands` | 2/1/1 | 4 | Reserve | 2 / 341 / 4 121 / 300 (trunc) | Enterprise-интеграции, 341 ahead, 4 121 behind; полезно для enterprise governance, но нет видимого ядра security-механизма и высокая дистанция от upstream; V=1. Балл 4 ниже порога 6. |
| 22 | `trycompai/prowler` | 2/1/1 | 4 | Reserve | 13 / 25 / 2 672 / 8 | Permission/RBAC файл и 13 звёзд, но всего 25 ahead / 8 файлов; push 2026-08-17; V=1. Балл 4 ниже порога 6. |
| 23 | `coki101/AsterForge` | 2/0/1 | 3 | Reserve | 0 / 188 / 62 / 300 (trunc) | Shared conversation/audit log, архитектурные документы и скриншоты; нет видимых тестов, 0 звёзд. Балл 3 ниже порога 6. |
| 24 | `ProjectZeroDays/ARTEX` | 1/0/1 | 2 | Reserve | 2 / 13 / 3 112 / 300 (trunc) | Планы auth/passkey/teams/hive governance; в видимой части — документация, не код. Балл 2 ниже порога 6. |
| 25 | `pepsi133/ARTEX` | 1/0/1 | 2 | Reserve | 1 / 23 / 537 / 84 | Security-audit отчёты/документы, без исполняемого механизма в видимых путях. Балл 2 ниже порога 6. |

### 6.3. Кандидаты, не включённые в 25 финалистов (35)

Reserve (10) не входит в первую группу и не требует чтения на Stage 2 без отдельного решения; он сохраняет кандидатов на случай расширения выборки или замены. Ниже — 35 кандидатов, не включённых в 25 финалистов.

Столбец «Список путей»: `полон` — `files_truncated=false` и `file_count <= 60`; `неполон` — иначе (`>60` или `trunc`). Статус — вывод только по тем данным, которые реально есть: `Отрицательный результат` относится к разобранному механизму; `Insufficient evidence` — данных недостаточно (это не «механизма нет»); `No relevant signal found` — в полном видимом списке путей нет сигнала (содержимое файлов не читалось; это не утверждение об отсутствии уязвимости или механизма в полном репозитории); `Likely low relevance` — по видимой части или разобранному коммиту сигнал маловероятен (о полном diff вывода нет); `Исключено по свежести` — ограничение области, не оценка механизма. Ни один из статусов не является вердиктом Adopt/Adapt/Reject.

| Форк | Правило | Файлов; список путей | Статус вывода | Основание |
|---|---|---|---|---|
| `dqxorg/chloe-sentinel` | E1 | 300; неполон (trunc) | Отрицательный результат (F5) | Прежний review: вход по display name для break-glass, SR-score 2.80 < 3.50; отрицательный вывод только по разобранному механизму. Полный diff не читался. |
| `syrex1013/ARTEX` | E2 | 193; неполон (>60) | Insufficient evidence | Прежний review: 38 из 149 файлов без патча, вывод `inconclusive`; переносимый механизм не подтверждён. |
| `renaesop/ARTEX` | E2 | 83; неполон (>60) | Insufficient evidence | Прежний review: 1 из 28 файлов без патча (включая iOS-клиент); вывод `inconclusive`. |
| `GiggleHacks/ARTHEHX` | E2 | 140; неполон (>60) | Likely low relevance | Прежний review прочитал точечный regex-фикс (37 строк), по значимости ниже порога; это не отрицательный результат по всему форку. |
| `mbelsis/ARTEX` | E2 | 31; полон | Insufficient evidence | Прежний review нашёл пул адресов Docker-сети (855 строк), но не продвинул из-за бюджета; отрицательного вывода нет. |
| `rickqi/ARTEX` | E2 | 300; неполон (trunc) | Likely low relevance (по прочитанному коммиту) | Прежний review прочитал коммит, меняющий только `SKILL.md`; о полном diff вывода нет. |
| `Merovea/joern` | E2 | 300; неполон (trunc) | Likely low relevance | Прежний review прочитал коммит `+2/-1` и документацию; переносимого механизма в нём нет. |
| `KOSASIH/codeql` | E3 | 2; полон | Исключено по свежести | push 2022-12-08, более 12 месяцев до snapshot; оценка механизма не делалась. |
| `KushalVenkatesh/prowler` | E3 | 73; неполон (>60) | Исключено по свежести | push 2022-07-25, более 12 месяцев до snapshot. |
| `cr0hn/prowler` | E3 | 2; полон | Исключено по свежести | push 2024-11-07, более 12 месяцев до snapshot. |
| `lehcode/oppendevin` | E3 | 122; неполон (>60) | Исключено по свежести | push 2024-05-15, более 12 месяцев до snapshot. |
| `mayflower/www-project-top-10-for-large-language-model-applications` | E3 | 12; полон | Исключено по свежести | push 2024-04-27, более 12 месяцев до snapshot. |
| `ai-forever/gigagraph` | E3 | 50; полон | Исключено по свежести | push 2024-10-29, более 12 месяцев до snapshot. |
| `ksecai/prowler-fast` | E3 | 300; неполон (trunc) | Исключено по свежести | push 2025-01-10, более 12 месяцев до snapshot. |
| `shaoyifei96/OpenHands` | E3 | 26; полон | Исключено по свежести | push 2025-04-24; прежний review отметил пересечение с F6 (делегация) — дополнительно пересечение с выбранным направлением. |
| `vivekkhimani/semgrep` | E3 | 6; полон | Исключено по свежести | push 2025-08-05, более 12 месяцев до snapshot. |
| `0ai-Cyberviser/osv-scanner` | E4 | 5; полон | No relevant signal found | Единственное совпадение `sec_hits` — `SECURITY.md`. |
| `Wbaker7702/osv-scanner` | E4 | 31; полон | No relevant signal found | Единственное совпадение `sec_hits` — `SECURITY.md`. |
| `AngeliqueDawnbringer/Claude-Red` | E4 | 4; полон | No relevant signal found | Единственное совпадение — `tests/test_skill_writer_guard.py`, тест skill-writer, не направление PQReadiness. |
| `alexlemosrj/Claude-Red` | E4 | 4; полон | No relevant signal found | Единственное совпадение — `.github/workflows/security.yml` (CI). |
| `ansulev/claude-red` | E4 | 45; полон | No relevant signal found | Видимые совпадения — только Skills-документация. |
| `QueBallSharken/www-project-top-10-for-large-language-model-applications` | E4 | 1; полон | No relevant signal found | Один файл OWASP-документа. |
| `iamcaglardogan/agentskills` | E4 | 6; полон | No relevant signal found | `skills-ref` (parser/validator/prompt) — библиотека подсказок, не security-механизм. |
| `Whiteoak789/Cypher-Agent` | E4 | 21; полон | No relevant signal found | Совпадения — UI-страницы `login`/`setup`; механизма в целевых направлениях нет. |
| `jpalvarezl/agent-framework` | E4 | 24; полон | No relevant signal found | Совпадение — только ADR-документ `0063-python-agent-host-protocol-scope.md`. |
| `trailofbits/codeql` | E4 | 4; полон | No relevant signal found | Совпадения — `package.json` в тестовых фикстурах CWE-915/CWE-918. |
| `barrier-networks/pacu` | E4 | 8; полон | Likely low relevance | AWS IAM/Identity Center enumeration-модули (cloud pentest), не направления архитектуры PQReadiness. |
| `ZanderoDev/Oh-My-OpenHack` | E4 | 49; полон | Likely low relevance | Dashboard/CLI-приложение; виден один `src/server/security.ts`, подсистемы в целевых направлениях по путям не видно. |
| `HCuri1/Claude-Red` | E4 | 69; неполон (>60) | Insufficient evidence | Видимые `sec_hits` — Skills-документация; 9 путей не видны. |
| `Rik-li-abawua/agentskills` | E4 | 182; неполон (>60) | Insufficient evidence | Видимая часть — Android-приложение/пример; остальные пути не видны. |
| `abdulwahed-sweden/Hirbaa` | E4 | 300; неполон (trunc) | Insufficient evidence | Видимые `sec_hits` — `SECURITY.md` и `benchmark/results/.../evidence/*`; остальной diff не виден. |
| `antonhibl/lupus` | E4 | 217; неполон (>60) | Insufficient evidence | Видимая часть — cloud-pentest модули (cfn/cloudtrail/IAM/guardduty); остальной diff не виден. |
| `aryx/osemgrep` | E4 | 300; неполон (trunc) | Insufficient evidence | Видимые `sec_hits` — `SECURITY.md` и `TCB/forbid_network.jsonnet`; остальной diff не виден. |
| `zongruxie1/codeql` | E4 | 300; неполон (trunc) | Insufficient evidence | Видимые `sec_hits` — vendor `SECURITY.md` в Go-тестовых фикстурах; остальной diff не виден. |
| `jonafk555/ARTEX` | D1 | 44; полон | Отложен (пересечение; не отрицательный результат) | Видимые `guard/*`, `landlock/*`, `intercept/*` и тесты; пересекается с F1/F6; не включён в 25 из-за пересечения и лимита первой группы; кандидат первого порядка при расширении. |

## 7. Почему выбрана именно эта первая группа

1. **Сначала закрываются подтверждённые механизмы.** Восемь из 15 форков дают подтверждённые ранее семейства F1, F2, F3, F4, F6, F7, F8, F9/F10. Это снижает риск, что глубокий Stage 2 будет строиться на догадках из имён файлов.
2. **Затем закрываются пробелы, не попавшие в 40-коммитный review.** `Insider77Circle/REVENANT` (evidence loop и governor), `alex-milla/ARTEX-BT` (coverage ledger/fingerprint/budget), `wxcvm/ARTEX` (teardown/budget epochs), `mkilijanek/ARTEX` (context projection/dedup), `linminer/ARTEX070` (compaction/corpus/checkpoint), `Pyromind-Dynamics/software-agent-sdk` (bwrap/namespace/subagent) и `SmartManoj/Kevin` (K8s/remote sandbox).
3. **Покрываются разные направления, а не один ARTEX-поток.** В группе есть ARTEX-форки, OpenHands/software-agent-sdk, OpenHack/RedHarness и codeql-php. Дублирование одной темы ограничено: близкие кандидаты (`cos7`, `nazirfx1`, `Privado-Inc/joern`) вынесены в резерв.
4. **Первая группа — 15, а не 10.** Диапазон 10–15 выбран в пользу 15, потому что каждый из дополнительных кандидатов закрывает отдельный архитектурный пробел; при этом 8 форков (9 семейств F) уже имеют подтверждение, а 7 новых проверяются с явным ограничением Scope. Целевой диапазон 8–10 families не заполнялся искусственно; число форков и число семейств — разные величины.
5. **Не выбранные по популярности форки не потеряны.** `cos7`, `microsoft/codeql`, `ZanderoDev/Oh-My-OpenHack` и другие остаются в резерве или в таблицах с причинами; их популярность не выдаётся за архитектурную ценность.

## 8. Закреплённые ревизии 15 отобранных форков

Фиксация выполнена 2026-12-31 23:44 UTC через read-only GitHub API:

- `GET /repos/{owner}/{repo}` — `default_branch`, `license`, `archived`, `pushed_at`, `stargazers_count`;
- `GET /repos/{owner}/{repo}/commits/{branch}` — SHA HEAD.

| # | Форк | Закреплённый SHA | Ветка | Лицензия (GitHub API) | URL |
|---:|---|---|---|---|---|
| 1 | `HackingByJT/ARTEX` | `3dddf15d32f16498ed982a022084911214ba01ce` | `project` | `AGPL-3.0` | https://github.com/HackingByJT/ARTEX |
| 2 | `Architect8989/ARTEX-RHODAWKAI` | `a647d39a6bb2d70ecd3ff6d698a2010e7dabe7d8` | `main` | `AGPL-3.0` | https://github.com/Architect8989/ARTEX-RHODAWKAI |
| 3 | `24jov/RedHarness` | `1a6dcfc96e88ac8f5f74acd0acacda227575c4fe` | `main` | `AGPL-3.0` | https://github.com/24jov/RedHarness |
| 4 | `barrier-networks/BARTEX` | `553ec84668455bb08b0574c00c7e6b425f9bc479` | `main` | `AGPL-3.0` | https://github.com/barrier-networks/BARTEX |
| 5 | `ZME7777777/software-agent-sdk` | `7cdbd9e80fdcefef4bbe14bd148e6259a70b99a6` | `baseline` | `MIT` | https://github.com/ZME7777777/software-agent-sdk |
| 6 | `Vozec/codeql-php` | `448ec77f9d5286d38c20ecc5fa79bd58a4128432` | `main` | `MIT` | https://github.com/Vozec/codeql-php |
| 7 | `lyuwen/software-agent-sdk` | `123eafa63069003c45f8d40309724c8ccac094c4` | `dev` | `MIT` | https://github.com/lyuwen/software-agent-sdk |
| 8 | `MathBorgess/OpenHack` | `dc42327b3e0585c3a728ed3fa61c73c640407a62` | `main` | `AGPL-3.0` | https://github.com/MathBorgess/OpenHack |
| 9 | `Insider77Circle/REVENANT` | `0891decbb65519d9deee63a55a2c312c8cab5282` | `main` | `AGPL-3.0` | https://github.com/Insider77Circle/REVENANT |
| 10 | `alex-milla/ARTEX-BT` | `4cb5b8127dc53689345d7aebcd5114de0aa9d707` | `main` | `NOASSERTION` | https://github.com/alex-milla/ARTEX-BT |
| 11 | `wxcvm/ARTEX` | `e2f197e852f61c2aaaa70a7f1435770f0d2c9421` | `main` | `AGPL-3.0` | https://github.com/wxcvm/ARTEX |
| 12 | `mkilijanek/ARTEX` | `5f114ad4aa30707ce87c5dbae4000d3716a9c2fd` | `main` | `AGPL-3.0` | https://github.com/mkilijanek/ARTEX |
| 13 | `linminer/ARTEX070` | `644633240d6b17382cb7ed7fbf441cb3e12a1a16` | `main` | `AGPL-3.0` | https://github.com/linminer/ARTEX070 |
| 14 | `Pyromind-Dynamics/software-agent-sdk` | `14627a232e893997d8e6a014c9299de720a6741b` | `main` | `MIT` | https://github.com/Pyromind-Dynamics/software-agent-sdk |
| 15 | `SmartManoj/Kevin` | `8d543adf107ad7a9abf986a21b24c88b81ac3c72` | `kevin` | `MIT` | https://github.com/SmartManoj/Kevin |

Все 15 репозиториев на дату фиксации не archived. Лицензия `NOASSERTION` у `alex-milla/ARTEX-BT` означает, что GitHub не обнаружил лицензию автоматически; до проверки LICENSE в закреплённом SHA этот форк допустим только для чтения и анализа, но не для копирования кода и вердикта Adapt/Adopt. Для остальных лицензия зафиксирована как заявленная в репозитории; в Stage 2 необходимо проверить наличие LICENSE и совместимость с распространением PQReadiness, а не считать метаданные API достаточным доказательством.

Повторная проверка 2027-01-01 (read-only GitHub API): `GET /repos/{owner}/{repo}/commits/{sha}` для всех 15 — HTTP 200, возвращённый `sha` совпадает с закреплённым; все 15 репозиториев не `archived`. У 14 из 15 текущий HEAD ветки совпадает с закреплённым SHA; у `mkilijanek/ARTEX` ветка `main` ушла вперёд (HEAD на 2027-01-01 — `67937d92f5e4c9e11fa488cc4ab4b93434e512e8`, 2027-01-01T00:11:18Z), поэтому закреплённой ревизией остаётся `5f114ad4aa30707ce87c5dbae4000d3716a9c2fd` из таблицы, а не текущий HEAD. Повторная проверка лицензии 2027-01-01: у `alex-milla/ARTEX-BT` поле `license` API вернуло `null`, в дереве закреплённого SHA нет `LICENSE` в корне; ранее зафиксированное `NOASSERTION` и текущее `null` одинаково не дают разрешения на копирование. Stage 2 должен ссылаться только на SHA из этой таблицы, не на имена веток.

## 9. Что должен проверить Stage 2 для каждого выбранного форка

Для каждого из 15 форков на закреплённом SHA:

1. Происхождение: canonical URL, закреплённый SHA из §8 (не HEAD ветки), дата чтения, default branch, лицензия, зависимости, точки входа. Если ветка ушла вперёд, это не меняет закреплённую ревизию.
2. Механизм: какие файлы и строки подтверждают поведение; какие тесты существуют и что реально проверяют.
3. Отличие от upstream и от других выбранных форков: не является ли это копией того же семейства или переименованием.
4. Ограничения и риски: truncation, высокая дистанция behind, отсутствие тестов, неполный патч, зависимость от внешнего сервиса.
5. Статус утверждения: только Verified / Partially verified / Inconclusive / Not verified по фактически прочитанному коду; README-заявления не получают статус Verified.

После Stage 2 и последующих этапов для каждого перспективного механизма должны быть заполнены: улучшение, существующий пробел PQReadiness, точное место размещения, переиспользуемые компоненты, проверка корректности интеграции и коммерческая польза. Stage 1 эти вопросы не решает и не создаёт задачи на разработку.

## 10. Состояние Stage 1

- Stage 1 выполнен: методика, рейтинги, шорт-листы, выбор 15 форков, SHA/лицензии и границы зафиксированы.
- Ревизия 2027-01-01: правило 60 → 25 и статусы не включённых кандидатов зафиксированы в §6.1 и §6.3; семантика M/V/R уточнена в §3.3, баллы кандидатов с видимыми, но не прочитанными тестами пересчитаны (V=2 → V=1, балл −1), состав Selected/Reserve не изменился; 15 SHA перепроверены в §8.
- Вторая ревизия 2027-01-01: обоснован порог ≥6 (§3.3), добавлена оговорка, что Selected — кандидаты для проверки на закреплённых SHA (§6.1), уточнено, что V=2 подтверждён на коммитах прежнего source review, а не на закреплённом SHA (§3.3), и что статусы §6.3 относятся только к видимой части diff (§6.3). Состав Selected/Reserve и баллы не менялись.
- Stage 2 не начат: чтение исходников выбранных форков, форковый анализ механизмов и любые выводы о переносе требуют отдельного подтверждения.
- Волна B остаётся обязательной и зарезервированной для Part II `SPECIALIZED_CRYPTO_AND_AGENT_PROJECT_REVIEWS.md`.
