# MAIN_INTEGRATION_CHECKLIST

Пошаговый чек-лист интеграции в `main`. Составлен по итогам read-only аудита 2026-12-24; на момент составления ничего не выполнялось (кроме исправлений B1/B2 в рабочем дереве, они не закоммичены). Основание: `BRANCH_DECISIONS.md`, `BLOCKERS.md`, `INTEGRATION_PLAN.md`.

Исходная точка: `main` = `49633f8a879384337abcc40682b173998ece16b1`, PR #65 head = `7159caf3be497365efe31ad2d9406fc38ad55dc9`.

## 0. Подготовка (ветка PR #65)

- [ ] Убедиться, что рабочее дерево на `feat/stage6-dependency-reporting` и HEAD = `7159caf`:
  `git status --short; git rev-parse HEAD`
- [ ] Закоммитить только относящееся к B1/B2:
  - `tests/test_stage6_reporting.py` (путь `tests/fixtures/benchmark_configs/`);
  - `tests/fixtures/benchmark_configs/{cometbft,cosmos-sdk,hermes,sp1}.yaml` (4 fixtures, tracked);
  - `pqreadiness-out/{cbom,scan,snapshot,vex}.json`, `report.{html,md,pdf}` (7 файлов; `sarif.json` не меняется).
  Посторонние правки (`pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) не включать.
- [ ] Проверить отчёты в чистом клоне без `examples/pqreadiness-out/`:
  `python scripts/check_reports.py` → exit 0, «8 файлов, 41 находок».
- [ ] Проверить тест benchmark-конфигов: `pytest -q -p no:cacheprovider tests/test_stage6_reporting.py` → 11 passed.
- [ ] Обычный `git push` в `feat/stage6-dependency-reporting` (без force/rebase/push --force).
- [ ] Дождаться CI run на PR #65 (`pull_request`): job «scan» должен пройти шаг 7 «Run the test suite» и шаг 10 «Committed reports match the scanner»; ожидаемо 1749 passed, 63 skipped локально (без bwrap/toolchains).
- [ ] Обновить PR body #65: убрать «1750 passed» и «check_reports соответствует» до перепроверки; указать фактические числа.

## 1. Предmerge-проверка топологии

- [ ] `git fetch origin main feat/stage6-dependency-reporting`
- [ ] `git merge-base --is-ancestor main <новый head PR #65>` → exit 0 (fast-forward, конфликтов нет).
- [ ] `git diff --shortstat main..<новый head>` — ожидается ~168 файлов, +46 5xx/−5xx (ранее: 168, +46511/−537 до фикса).
- [ ] Проверить `mergeable: clean` в PR #65.

## 2. Merge в main (один PR)

- [ ] Слить PR #65 merge-коммитом или fast-forward, без squash и rebase (сохранить 273 коммита и SHA).
- [ ] Не вливать отдельно: `integration/proof-merge-v4` (дерево = `2e39ffd`, есть в #65), `feat/unified-finding-model` (merge-only, 0 изменений), `docs/section1..3`, стек-ветки (они уже предки #65).
- [ ] После merge `main` должен содержать `7159caf` (или merge-коммит с ним в родителях):
  `git branch -r --contains <новый head>`.

## 3. Постmerge-проверки на main

- [ ] CI run на `main` зелёный, включая шаги 7 (tests), 10 (`check_reports`), 17 (CycloneDX schema).
- [ ] `python -m pytest -q -p no:cacheprovider` с toolchains/bwrap: ожидается 1749 passed, 63 skipped локально / все динамические ветки в CI.
- [ ] `python scripts/check_reports.py` → exit 0, «8 файлов, 41 находок».
- [ ] Зафиксировать в `pqreadiness-out/scan.json`: `scope.files.excluded` = 27 (23 базовых + 4 fixtures), находок 41 ID, score 83.5/B; `report.md` ~977 строк.
- [ ] Проверить `report.html` на 390 и 1280 px, страницу 1 PDF (визуально, без регрессий).

## 4. Гигиена PR и веток (после зелёного main)

- [ ] Закрыть PR #64 как superseded by #65 (его 8 коммитов — предки #65).
- [ ] Закрыть/архивировать PR #15–#17 (`docs/section1..3`) — без merge.
- [ ] PR #57 (`docs/master-audit-refresh`) — ref уже удалён, действий не требуется.
- [ ] Опционально: удалить refs веток, уже содержащихся в `main` (`git branch -r --contains`), обычным `git push origin --delete <branch>`; force-push не нужен.
- [ ] Обновить `docs/MASTER_COMPLETION_AUDIT.md` (сейчас «43 PR, открытых нет»; фактически 65 PR: 40 merged, 23 closed unmerged, 2 open).

## 5. Rollback

- [ ] Merge-коммит: `git revert -m 1 <merge_commit_sha>` (один обратный коммит, обычный push).
- [ ] Fast-forward: `git revert 49633f8..<head>` (либо reset только по отдельному согласованию, так как это переписывает историю).
- [ ] После отката пересобрать `pqreadiness-out/` на целевой `main`: `python scripts/check_reports.py --write` и проверить `python scripts/check_reports.py`.

## 6. Критерии приёмки

- [ ] PR #65 слит в `main`; `main` содержит `7159caf` (или merge-коммит).
- [ ] CI на `main` зелёный по всем трём шагам; `check_reports.py` exit 0.
- [ ] `tests/test_stage6_reporting.py` проходит в чистом клоне.
- [ ] PR #64 закрыт; `docs/section1..3` архивированы; посторонние ветки не сливались.
- [ ] В `pqreadiness-out/` нет зависимости от untracked `examples/pqreadiness-out/` (желательно добавить в `.gitignore`).

## 7. Допущения

- Assumed: цель интеграции — `main`, а `integration/proof-merge-v4` — вспомогательная QA-ветка.
- Assumed: `7159caf` — голова PR #65; исправления B1/B2 ещё не закоммичены на момент составления чек-листа.
