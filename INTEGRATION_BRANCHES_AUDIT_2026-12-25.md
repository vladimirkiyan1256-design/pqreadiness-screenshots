# Аудит оставшихся интеграционных веток и готовности к слиянию в `main`

Дата: 2026-12-25 (UTC). Read-only аудит remote-веток; исходники, ветки, PR и отчёты в репозитории не изменялись. Все проверки выполнены в отдельных чистых `git worktree` под `<tmp>/audit-integration-2026-12-25/`.

## 0. База и охват

- `origin/main` = `49633f8a879384337abcc40682b173998ece16b1`
- Принятый head цепочки: `origin/feat/stage6-dependency-reporting` = `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492` (PR #65)
- Рабочее дерево репозитория содержит незакоммиченные изменения (`evidence.py`, `xmodule/languages.py`, `tests/test_languages.py`, `xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) и не совпадает с remote-головами; они в этот аудит remote-веток не входили.
- Ветки по шагам цепочки (все 55 remote heads):
  - `main` и уже влитые: 8 (включая `main`)
  - B1 `feat/stage1-unified-finding`: 21 ветка
  - B2 `feat/stage6-research`: 5 веток
  - B3 `feat/phase4-cross-module`: 6 веток
  - B4 `feat/phase11-final-integration`: 7 веток
  - B5 `feat/detector-backlog`: 3 ветки
  - B6 `feat/stage6-dependency-reporting`: 1 ветка
  - вне цепочки: 4 (`docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage`, `integration/proof-merge-v4`)
- Все 42 ветки групп B1–B5 являются предками соответствующей головы шага, поэтому аудит и слияние голов покрывает их целиком.

## 1. Итоговая таблица

| Шаг | Remote-голова | PR | Коммиты/файлы среза | CI на голове | `check_reports.py` | `pytest` (чистый checkout) | Технический статус для `main` |
|---|---|---|---|---:|---:|---|---|
| B1 | `feat/stage1-unified-finding` `fc2fd2b61aa6` | #36 closed, merged → `integration/proof-merge-v4` (не `main`) | 36 / 52 (+10528/-179) | `pqreadiness` success, `scan` success | exit 0, 8 файлов, 20 находок | 1134 passed, 0 skipped (127.23s) | FF возможен; есть открытые security-замечания |
| B2 | `feat/stage6-research` `0e339c1bccf5` | #41 closed, merged → integration | 21 / 40 (+4752/-243) | success, success | exit 0, 8 файлов, 24 находки | 1193 passed, 0 skipped (138.09s) | FF после B1; есть открытые security-замечания |
| B3 | `feat/phase4-cross-module` `379b48ccb298` | #47 closed, merged → integration | 49 / 69 (+5573/-563) | success, success | exit 0, 8 файлов, 26 находок | 1277 passed, 0 skipped (208.41s) | FF после B2; технических блокеров нет |
| B4 | `feat/phase11-final-integration` `6b50ed159f0d` | #54 closed, merged → integration | 55 / 55 (+12537/-331) | success, success | exit 0, 8 файлов, 34 находки | 1433 passed, 29 skipped (197.83s) | FF после B3; технических блокеров нет |
| B5 | `feat/detector-backlog` `774dd1794eae` | #64 open → `integration/proof-merge-v4` | 100 / 89 (+12483/-746) | `scan` success (run 51371982035) | exit 0, 8 файлов, 41 находка | 1692 passed, 60 skipped (130.38s) | FF после B4; технических блокеров нет |
| B6 | `feat/stage6-dependency-reporting` `4e6d37fa22eb` | #65 open → `main` | 15 / 36 (+2676/-269) | `pqreadiness` success, `scan` success | exit 0, 8 файлов, 41 находка | CI зелёный; принятый локальный delta не закоммичен | Принят; локальные правки вне remote |

Дополнительно:

| Ветка | HEAD | CI | `check_reports.py` | Статус |
|---|---|---|---|---|
| `integration/proof-merge-v4` | `4a8ff4decdad` | `scan` success (workflow_dispatch) | exit 0, 8 файлов, 41 находка | Не кандидат: дерево равно `2e39ffd` (старый PR #63), отстаёт от B5 на 8 коммитов (merge-base `2e39ffd`), не входит в цепочку B5→B6. Архив. |
| `test/integration-smoke` | `00ca7c8e050c` | success, success | exit 0, 8 файлов, 24 находки | Предок B3 (`B2..SMOKE` = 18 коммитов, далее SMOKE→B3); отдельного слияния не требует. |

## 2. Топология, совместимость и артефакты

- Все B1–B5 — строгие fast-forward потомки `origin/main`; `git merge-tree --write-tree origin/main <head>` без конфликтов для каждой головы.
- Цепочка линейна по предкам: `main -> B1 -> B2 -> B3 -> B4 -> B5 -> B6`; каждый следующий шаг содержит предыдущий без переписывания.
- В срезах нет удалённых файлов (0), `pyproject.toml`/`requirements.txt` не менялись.
- Удалённых файлов тестов нет. В B5 5 старых `def test_*` заменены (AUD-01: reproduced probe остаётся advisory, не promotes) при 163 добавленных тестах; это намеренное изменение поведения и покрытия.
- Внутри срезов есть merge-коммиты от feature-веток (B1: 3, B2: 5, B3: 7, B4: 7, B5: 11), но fast-forward от `main` сохраняется.
- CI-workflow: B2 добавляет LLM-входы/шаг; B3 — SARIF upload; B4 требует рабочий bwrap в CI; B5 расширяет preflight на все toolchains и включает `PQR_REQUIRE_TOOLCHAINS=1`; B6 workflow не меняет.
- `scripts/check_reports.py` в каждом чистом worktree: exit 0 (B1 20, B2 24, B3 26, B4 34, B5 41, B6 41, INT 41, SMOKE 24 находок). Закоммиченные `pqreadiness-out/` соответствуют генератору везде.
- Локальные тесты: окружение без bwrap и Kotlin, поэтому B4/B5 имеют пропуски (29/60) для платформозависимых тестов; CI на головах ставит toolchains и проверяет их обязательность (`assert harness.available()`, `toolchain_available`), его `scan` успешен.

## 3. Замечания к готовности в `main` (по шагам)

### B1 — `feat/stage1-unified-finding` (`fc2fd2b61aa6`)

- Технически готов к FF-слиянию первым шагом.
- В его дереве появляются `pqreadiness/harness.py`, `pqreadiness/llm/discovery.py`, `pqreadiness/llm/context.py` — на них распространяются открытые находки `SECURITY_AUDIT.md`: P1 #1 (LLM consent bypass через userinfo URL) для `llm/discovery.py`, P1 #3 (граница доверия supervisor/launch) для `harness.py`, P2 #4 для `llm/context.py`.
- Планы исправлений `patch-plans/PATCH_PLAN_P1A_LLM_URL.md` и `PATCH_PLAN_P1C_SUPERVISOR.md` в голове ветки не реализованы. Если это merge-gate, B1 требует их применения; если замечания вынесены в отдельный follow-up — это осознанный риск владельца.

### B2 — `feat/stage6-research` (`0e339c1bccf5`)

- Технически готов после B1.
- Добавляет `pqreadiness/research/gate.py`, на который приходятся P1 #2 и P2 #5/#6 из `SECURITY_AUDIT.md`; `PATCH_PLAN_P1B_RESEARCH_GATE.md` не реализован.

### B3 — `feat/phase4-cross-module` (`379b48ccb298`)

- Технически готов после B2; новых файлов из списка security-замечаний нет (наследует B1/B2). Включает `test/integration-smoke` (#44).

### B4 — `feat/phase11-final-integration` (`6b50ed159f0d`)

- Технически готов после B3; CI-workflow начинает требовать рабочий bwrap. Наследует security-замечания B1/B2.

### B5 — `feat/detector-backlog` (`774dd1794eae`)

- Технически готов после B4; CI-workflow ужесточён (все toolchains обязательны, pytest с `PQR_REQUIRE_TOOLCHAINS=1`).
- Добавляет `pqreadiness/xmodule/languages.py` и `pqreadiness/verification/evidence.py` в их remote-состоянии. Принятые позднее локальные правки (duplicate-ordering / typed observation errors) находятся в незакоммиченном рабочем дереве репозитория и в remote B5/B6 отсутствуют; при слиянии remote-голов их не будет.
- PR #64 открыт в `integration/proof-merge-v4`, а не в `main`; для отдельного слияния в `main` нужен PR с базой `main` или fast-forward от мейнтейнера.

### B6 — `feat/stage6-dependency-reporting` (`4e6d37fa22eb`)

- Remote-голова имеет зелёный CI и согласованные отчёты (41 находка); PR #65 открыт в `main` и содержит все 276 коммитов цепочки B1–B6.
- Принятый delta (публикованный в `pqreadiness-screenshots` commit `5cfa5c1`) в remote B6 не закоммичен; это отдельное решение перед слиянием.

## 4. Вывод

- По топологии, конфликтам, CI-проверкам, `check_reports.py` и чистым тестам B1–B5 образуют готовую к последовательному fast-forward слиянию цепочку `B1 -> B2 -> B3 -> B4 -> B5 -> B6`. Отдельный PR #65 в `main` покрывает их все.
- `integration/proof-merge-v4`, #64 (база — integration) и три `docs/section*` ветки в `main` сливать не нужно: integration устарела (дерево равно `2e39ffd`), docs — архив, #64 включается в стек через B5.
- Единственные открытые вопросы — не технические дефекты веток: (1) открытые P1 security-находки в B1/B2 и нереализованные планы P1A/P1B/P1C (решить до merge или как отдельный этап), (2) незакоммиченный принятый локальный delta для B5/B6, (3) база PR #64 (#64 → integration вместо `main`).
