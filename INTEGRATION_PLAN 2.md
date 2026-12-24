# INTEGRATION_PLAN

План интеграции веток в `main` по итогам аудита. Ничего не выполнялось: это только план. Все SHA/имена — из `/tmp/pq-audit/mirror` и GitHub API на 2026-12-24.

## 1. Исходная точка

- `main` = `49633f8` (strict ancestor всего стека; `7159caf..main` = 0 коммитов, `main..7159caf` = 273).
- Открыты 2 PR: #64 (`feat/detector-backlog → integration/proof-merge-v4`, head `774dd17`, CI success) и #65 (`feat/stage6-dependency-reporting → main`, head `7159caf`, CI failure).
- Блокеры до слияния — B1 и B2 в BLOCKERS.md; после их исправления PR #65 можно сливать без конфликтов.

## 2. Рекомендация по количеству PR и истории

**Оптимальный вариант — один PR #65** (`main ← feat/stage6-dependency-reporting`, `7159caf`), после исправления B1/B2. Причины:
- это fast-forward: `main` — предок `7159caf`, merge-конфликтов и ручных разрешений нет;
- все 43 ветки стека и все 40 merged-PR уже входят в его историю; отдельные PR для них не нужны;
- один набор артефактов `pqreadiness-out/` вместо 8–20 промежуточных пересборок.

**Если ревью одного PR слишком объёмное (168 файлов, +46 511/−537)** — допустима серия из 4 PR, от меньшего к большему; все точки — существующие протестированные ветки-предки `7159caf`:

| Этап | PR | Ветка → base | Коммитов/изменений | Локальный тест |
|---:|---|---|---|---|
| 1 | new / retarget | `main ← feat/stage6-research` (`0e339c1`) | весь backlog A + Stage 1–6 | 1193 passed |
| 2 | new / retarget | `main ← feat/phase11-final-integration` (`6b50ed1`) | + plan-v4/docs/smoke + Phase 2–11 | 1433 passed, 29 skipped |
| 3 | retarget #64 (или new) | `main ← feat/detector-backlog` (`774dd17`) | + fix/finding-id + backlog-продолжение | 1692 passed, 60 skipped |
| 4 | #65 | `main ← feat/stage6-dependency-reporting` (`7159caf`) | + dependency reporting + hardening (12 коммитов) | после B1/B2: ожидается 1749 passed, 63 skipped локально |

Правила для любого варианта:
- **Историю не переписывать:** слияние — merge commit (или fast-forward), без squash, rebase и force-push. Это сохраняет 273 коммита, SHA и связи с PR; откат — одним `git revert -m 1 <merge>` (или revert fast-forward'а набора коммитов).
- **Не делать merge `main` в ветки стека** без нужды: база `main` уже содержится в ветках, новые конфликты не появятся.
- **Промежуточные ветки-дубли не вливать:** `feat/unified-finding-model` (merge-only, 0 изменений), `integration/proof-merge-v4` (снимок, дерево = `2e39ffd`), `docs/section1..3` и PR #57 (см. §4).
- Если выбран вариант с серией: после слияния этапа N GitHub PR для этапа N+1 всё ещё чистый (его ветка — потомок новой `main`), пересобирать ветки не требуется.

## 3. Что исправить до merge (обязательно)

1. **B1 — тест benchmark-конфигов.** `tests/test_stage6_reporting.py:241-247` читает `benchmark/bounty-2026-12/configs/*.yaml` и требует 4 файла. В git этих файлов нет (`git ls-tree … | grep benchmark/` = 0). В рабочем дереве они есть (untracked): `cometbft.yaml`, `cosmos-sdk.yaml`, `hermes.yaml`, `sp1.yaml`.
   - Минимальный фикс: `git add benchmark/bounty-2026-12/configs/*.yaml` и закоммитить в ветку PR #65 (4 файла); либо перенести их в `tests/fixtures/benchmark_configs/` и поменять путь в тесте. Первый вариант не трогает тест и соответствует его текущему пути.
   - Проверка в чистом клоне: `pytest -q -p no:cacheprovider tests/test_stage6_reporting.py` (без untracked-файлов) — должен быть зелёный; затем полный прогон.
2. **B2 — пересобрать отчёты в чистом клоне.** `scripts/check_reports.py` на клоне `7159caf` (GitHub origin) даёт exit 1: 12 расхождений, все из-за `scope.files.excluded` 24 vs 23. Причина — при генерации в рабочем дереве присутствовал untracked `examples/pqreadiness-out/report.html` (матчится дефолтным exclude). После B1 CI дойдёт до шага 10 «Committed reports match the scanner» и упадёт на этом.
   - Сделать: в чистом клоне ветки без `examples/pqreadiness-out/` выполнить `python scripts/check_reports.py --write`, закоммитить 8 артефактов `pqreadiness-out/`, затем `python scripts/check_reports.py` → exit 0.
   - Желательно добавить `examples/pqreadiness-out/` в `.gitignore` (или удалить локальный каталог), чтобы генерация отчётов не зависела от локального мусора.
   - Заодно убрать/минимизировать абсолютный путь в `scan.json` → `scope.base.path` (`/vercel/sandbox/repo/...`): он не влияет на `check_reports.py`, но делает отчёт машинно-зависимым.
3. **B4 — актуальность документации.** `docs/MASTER_COMPLETION_AUDIT.md` утверждает «43 PR, открытых нет»; на момент аудита 65 PR (40 merged, 23 closed unmerged, 2 open). Обновить раздел «Инвентаризация PR» (или явно пометить файл как снимок на 2026-12-18). Также обновить PR body #65 после перепроверки (сейчас там `1750 passed, 63 skipped` и «check_reports соответствует» — оба неверны в чистом checkout).

## 4. Дубли, устаревшие ветки, что не включать

| Объект | Решение | Обоснование |
|---|---|---|
| PR #64 (`feat/detector-backlog → integration/proof-merge-v4`) | закрыть как superseded by #65 (или retarget на `main`, если выбран вариант с серией, этап 3) | его 8 коммитов `76cd44c..774dd17` — предки `7159caf`; base `integration` не ведёт в `main`; отдельного вклада в `main` нет |
| `integration/proof-merge-v4` | не сливать в `main` как отдельный PR | дерево = `2e39ffd`; содержимое уже в #65; отдельный merge создаст дубликат истории |
| `feat/unified-finding-model` (`#13`, closed) | не включать как отдельную ветку | merge-коммит `70bc39e` уже в истории #65 (через цепь), 0 собственных строк |
| `docs/section1..3` (#15–#17, closed) | удалить refs после подтверждения (не через force-push); в PR не включать | файлы переписаны в docs стека (124→57, 76→171 и т.д.), уникальных изменений нет |
| `docs/master-audit-refresh` (#57, closed, ref удалён) | ничего не делать | ветки нет; файл обновлён позже в стеке |
| ветки, уже влитые в `main` (7 шт.) и merged-ветки стека | можно удалить refs после merge PR #65 (гигиена), не обязательно | их коммиты достижимы из `main`/`7159caf` |

Удаление refs — необязательный шаг и не блокер; перед удалением убедиться, что `git branch -r --contains <sha>` показывает `origin/main` (после merge) — сейчас для веток стека это ещё не так.

## 5. Проверки после каждого этапа

Выполнять в чистом клоне (без editable-install, например `PYTHONPATH=<clone>:/tmp/audit-cleanpath`):

```bash
# 1. Полный набор тестов (локально; в CI — с toolchains и bwrap)
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD:/tmp/audit-cleanpath" \
  /vercel/sandbox/repo/.venv/bin/python -m pytest -q -p no:cacheprovider

# 2. Отчёты соответствуют генератору в чистом checkout
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD:/tmp/audit-cleanpath" \
  /vercel/sandbox/repo/.venv/bin/python scripts/check_reports.py

# 3. Топология/отсутствие конфликтов перед merge
git merge-base --is-ancestor main <branch>        # ожидается exit 0 (fast-forwardable)
git diff --shortstat main..<branch>
```

Ожидаемые результаты по этапам — см. таблицу §2. После merge PR #65: CI run на `main` должен пройти шаги 7 (tests), 10 (`check_reports`), 17 (CycloneDX schema). Дополнительно проверять: `scan.json` находки 41 ID (15 базовых сохранены), score 83.5/B, `report.md` ~977 строк, `vex.json`/`sarif.json`/`cbom.json` версии не изменились.

## 6. Rollback

- Изменений БД/миграций/новых Python-зависимостей нет (`pyproject.toml` не менялся) — откат только по git.
- Один PR #65: `git revert -m 1 <merge_commit_sha>` в `main`; либо, если ветка влита fast-forward, `git revert 49633f8..7159caf` (или reset ветки `main` на `49633f8` с force-push — только по согласованию, так как переписывает историю).
- Серия PR: откатывать с последнего этапа назад; каждый этап обратим независимо.
- Артефакты `pqreadiness-out/*` регенерируемы `python scripts/check_reports.py --write`; после отката кода отчёты нужно пересобрать на целевой `main`.

## 7. Допущения

- Assumed: цель интеграции — попадание изменений в `main`; `integration/proof-merge-v4` — вспомогательная QA-ветка, а не целевая (так как default branch = `main`, а PR #65 открыт в `main`).
- Assumed: автор ветки может пушить обычным `git push` в `feat/...` (не force) для фиксов B1/B2; force-push и rebase не требуются.
- Assumed: `benchmark/bounty-2026-12/configs/*.yaml` (4 файла, сейчас untracked в рабочем дереве) — именно те фикстуры, которые ожидает тест (совпадают по пути и числу).

## 8. Дополнение от 2026-12-24 (после аудита всех веток)

- Поимённые решения по всем 55 веткам: `BRANCH_DECISIONS.md` (1 × Integrate after fixes — PR #65; 49 × Already included; 4 × Archive; 1 — main-база).
- Пошаговый порядок интеграции и проверок: `MAIN_INTEGRATION_CHECKLIST.md`.
- Статус блокеров B1/B2: исправлены в рабочем дереве `/vercel/sandbox/repo`, но не закоммичены и не запушены (подробности в `BLOCKERS.md` и `BRANCH_AUDIT.md` §7). До commit+push план остаётся в силе без изменений.
