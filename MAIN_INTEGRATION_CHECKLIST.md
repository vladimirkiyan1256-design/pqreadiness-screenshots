# MAIN_INTEGRATION_CHECKLIST

Пошаговый чек-лист безопасной интеграции в `main`. Составлен 2026-12-24 по итогам независимого read-only аудита; на момент составления ничего не закоммичено и не слито (исправления B1/B2 лежат в рабочем дереве `/vercel/sandbox/repo`). Основание: `INTEGRATION_PLAN.md` (рекомендация — сценарий B), `BRANCH_DECISIONS.md`, `BLOCKERS.md`.

Исходная точка: `main` = `49633f8a879384337abcc40682b173998ece16b1`, PR #65 head = `7159caf3be497365efe31ad2d9406fc38ad55dc9`.

## 0. Подготовка (ветка PR #65)

- [ ] `git status --short; git rev-parse HEAD` — HEAD = `7159caf`, ветка `feat/stage6-dependency-reporting`.
- [ ] Закоммитить только относящееся к B1/B2:
  - `tests/test_stage6_reporting.py` (путь `tests/fixtures/benchmark_configs/`);
  - `tests/fixtures/benchmark_configs/{cometbft,cosmos-sdk,hermes,sp1}.yaml` (4 fixtures, tracked);
  - `pqreadiness-out/{cbom,scan,snapshot,vex}.json`, `report.{html,md,pdf}` (7 файлов; `sarif.json` не меняется).
  Посторонние правки (`pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) не включать.
- [ ] `pytest -q -p no:cacheprovider tests/test_stage6_reporting.py` → 11 passed, exit 0.
- [ ] В чистом клоне без `examples/pqreadiness-out/`: `python scripts/check_reports.py` → exit 0, «8 файлов, 41 находок», `scope.files.excluded` = 27.
- [ ] Обычный `git push` в `feat/stage6-dependency-reporting` (без force/rebase/squash).
- [ ] Дождаться CI run на PR #65 (`pull_request`): job `scan` — шаг «Run the test suite» и «Committed reports match the scanner» должны быть success.

## 1. Сценарий B (рекомендуется): 6 последовательных PR в main

Порядок строгий. Перед каждым merge: `git fetch origin && git merge-base --is-ancestor origin/main <head>` → exit 0, PR показывает только свой срез.

- [ ] Шаг 1: `feat/stage1-unified-finding` (`fc2fd2b`) → `main`. 36 коммитов, 52 файла, +10528/−179. CI `scan` уже success (проверено по check-runs коммита). Слить fast-forward/merge. После merge: CI на `main` зелёный, `scripts/check_reports.py` exit 0.
- [ ] Шаг 2: `feat/stage6-research` (`0e339c1`) → `main`. 21 коммит, 40 файлов, +4752/−243. CI `scan` success. Слить; проверить CI на `main`.
- [ ] Шаг 3: `feat/phase4-cross-module` (`379b48c`) → `main`. 49 коммитов, 69 файлов, +5573/−563. CI `scan` success. Слить; проверить CI на `main`.
- [ ] Шаг 4: `feat/phase11-final-integration` (`6b50ed1`) → `main`. 55 коммитов, 55 файлов, +12537/−331. CI `scan` success. Слить; проверить CI на `main`.
- [ ] Шаг 5: `feat/detector-backlog` (`774dd17`) → `main`. 100 коммитов, 89 файлов, +12483/−746. CI `scan` success (PR #64). Для этого закрыть/перенацелить PR #64 на `main` или открыть новый PR из `feat/detector-backlog`. Слить; проверить CI на `main`.
- [ ] Шаг 6: `feat/stage6-dependency-reporting` (`<новый head>` после push исправлений) → `main`. 12 коммитов, 32 файла, +2420/−257. CI `scan` success. Слить PR #65.
- [ ] После каждого шага проверять `git branch -r --contains <head>`: голова шага достижима из `origin/main`.

## 2. Сценарий A (запасной): один merge PR #65

- [ ] Выполнить раздел 0.
- [ ] `git merge-base --is-ancestor origin/main <новый head PR #65>` → exit 0.
- [ ] `git diff --shortstat origin/main..<новый head>` — ожидается ~168 файлов, ~+46,5k/−0,55k.
- [ ] Слить PR #65 merge-коммитом или fast-forward, без squash и rebase.
- [ ] Не вливать отдельно: `integration/proof-merge-v4`, `docs/section1..3`, стек-ветки.

## 3. Постmerge-проверки на main

- [ ] CI run на `main`: все джобы зелёные (tests, `check_reports`, CycloneDX schema).
- [ ] `python scripts/check_reports.py` → exit 0, «8 файлов, 41 находок».
- [ ] В `pqreadiness-out/scan.json`: `scope.files.excluded` = 27 (23 базовых + 4 fixtures), находок 41 ID, score 83.5/B; `report.md` ~977 строк.
- [ ] Полный `python -m pytest -q -p no:cacheprovider` (с toolchains/bwrap) — без падений; в чистом клоне с B1/B2: 1749 passed, 63 skipped, exit 0 (в рабочем дереве 1750 passed из-за постороннего незакоммиченного теста).
- [ ] `report.html` на 390 и 1280 px, страница 1 PDF — визуально без регрессий.

## 4. Гигиена PR и веток

- [ ] Закрыть PR #64 как superseded by #65 (или он уже смержен в шаге 5).
- [ ] Закрыть/архивировать PR #15–#17 (`docs/section1..3`) — без merge.
- [ ] PR #57 (`docs/master-audit-refresh`) — ref удалён, действий не требуется.
- [ ] Опционально удалить refs веток, уже содержащихся в `main` (`git branch -r --contains`), обычным `git push origin --delete <branch>`; force не нужен.
- [ ] Обновить `docs/MASTER_COMPLETION_AUDIT.md` (устаревшие счётчики PR/веток).

## 5. Rollback

- [ ] Сценарий A (merge-коммит): `git revert -m 1 <merge_commit_sha>`, обычный push. Fast-forward: `git revert 49633f8..<head>` (reset — только по отдельному согласованию, переписывает историю).
- [ ] Сценарий B: откат с конца — `git revert -m 1 <merge шага 6>`, затем 5, 4, …; откат среднего шага без последующих ломает линейность.
- [ ] После отката пересобрать `pqreadiness-out/`: `python scripts/check_reports.py --write` и проверить `python scripts/check_reports.py`.

## 6. Критерии приёмки

- [ ] `main` содержит `7159caf` (или все 6 голов сценария B; их сумма = 7159caf).
- [ ] CI на `main` зелёный, `check_reports.py` exit 0.
- [ ] `tests/test_stage6_reporting.py` проходит в чистом клоне; fixtures tracked.
- [ ] PR #64 обработан; `docs/section1..3` архивированы; посторонние ветки не сливались.
- [ ] untracked `examples/pqreadiness-out/report.html` не влияет на CI (желательно добавить в `.gitignore`).

## 7. Допущения

- Assumed: цель интеграции — `main`, а `integration/proof-merge-v4` — вспомогательная QA-ветка.
- Assumed: `7159caf` — голова PR #65; исправления B1/B2 ещё не закоммичены на момент составления чек-листа.
