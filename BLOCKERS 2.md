# BLOCKERS

Блокеры и ограничения, выявленные read-only аудитом на 2026-12-24. Каждый пункт содержит доказательство из прогона/API и минимальное действие для снятия.

## B1 — [P0, блокер merge PR #65] CI падает на `test_benchmark_configs_enable_pdf`

**Симптом.** PR #65 (`feat/stage6-dependency-reporting`, head `7159caf`) — `mergeable_state: unstable`, check-run `scan` = `failure`, run `51574967205` (job `159402585483`), шаг 7 «Run the test suite»:

```
FAILED tests/test_stage6_reporting.py::test_benchmark_configs_enable_pdf - assert 0 == 4
tests/test_stage6_reporting.py:243: assert len(configs) == 4
```

Локальное воспроизведение в чистом checkout `7159caf` (`git archive`, пустой `PYTHONPATH`-изолят): `1 failed, 1748 passed, 63 skipped`.

**Причина.** Тест (`tests/test_stage6_reporting.py:241-247`) делает
`ROOT / "benchmark" / "bounty-2026-12" / "configs"` и требует 4 `*.yaml`; в git этих файлов нет:
`git ls-tree -r --name-only 7159caf | grep -cE '^benchmark/|bounty-2026'` = 0; `git ls-files benchmark/` = 0.
В рабочем дереве автора они есть как untracked (`benchmark/bounty-2026-12/configs/{cometbft,cosmos-sdk,hermes,sp1}.yaml` — 4 файла). Именно поэтому PR body сообщает «1750 passed, 63 skipped» — локально с untracked-файлами тест проходит, в CI — нет.

**Как снять.**
1. Закоммитить 4 yaml в ветку PR #65: `git add benchmark/bounty-2026-12/configs/*.yaml` (путь уже совпадает с тестом) и запушить обычным push. Альтернатива: перенести в `tests/fixtures/benchmark_configs/` и изменить путь в тесте.
2. Проверить в чистом клоне: `pytest -q -p no:cacheprovider tests/test_stage6_reporting.py` и полный `pytest -q -p no:cacheprovider`.
3. Перезапустить CI; ожидается `1` шаг дальше — см. B2 (после фикса теста CI дойдёт до шага 10 «Committed reports match the scanner»).

## B2 — [P0, блокер шага 10 CI] Закоммиченные отчёты не соответствуют генератору в чистом клоне

**Симптом.** В чистом git-клоне `7159caf` (origin = `https://github.com/vladimirkiyan1256-design/pqreadiness.git`):

```
$ python scripts/check_reports.py
отчёты в pqreadiness-out не соответствуют генератору (12 расхождений):
  - scan.json: scope.files.excluded: в репозитории 24, в свежем прогоне 23
  - scan.json: summary.excluded: в репозитории 24, в свежем прогоне 23
  - report.md: … «Исключено по умолчанию: 24 файлов» / «… 23 файлов»
  - report.md: … «исключено 24» / «исключено 23»
  - report.html: те же строки (24 / 23)
  - report.pdf: лишние/недостающие слова «24» / «23»
EXIT: 1
```

(При клоне с локальным origin добавляются ещё 4 расхождения из-за URL источника; с GitHub origin — ровно 12, все производные от `excluded`.)

**Причина.** При генерации отчётов в рабочем дереве присутствовал untracked `examples/pqreadiness-out/report.html` (создан предыдущими локальными прогонами), который матчится дефолтным exclude; в чистом клоне его нет. Проверено сравнением множеств исключённых файлов: `clone=23, work=24, only work=['examples/pqreadiness-out/report.html']`. В CI run `51574967205` шаг 10 «Committed reports match the scanner» был `skipped`, потому что шаг 7 уже упал; после снятия B1 он выполнится и упадёт на этом.

Дополнительно: в `pqreadiness-out/scan.json` поле `scope.base.path` содержит абсолютный путь `/vercel/sandbox/repo/pqreadiness/data/cve-nvd-full.json.gz` (машинозависимость/утечка локального пути; `check_reports.py` его не сравнивает).

**Как снять.**
1. В чистом клоне ветки PR #65 без `examples/pqreadiness-out/` выполнить `python scripts/check_reports.py --write`, закоммитить 8 файлов `pqreadiness-out/`.
2. Проверить: `python scripts/check_reports.py` → exit 0, «8 файлов, 41 находка».
3. Желательно добавить `examples/pqreadiness-out/` в `.gitignore` (или удалить каталог), чтобы генерация не зависела от локального артефакта; при желании нормализовать `scope.base.path` до относительного пути.

## B3 — [P1, гигиена PR] PR #64 избыточен и не ведёт в `main`

- PR #64: `feat/detector-backlog (774dd17) → integration/proof-merge-v4 (4a8ff4d)`, 8 коммитов, 31 файл, +1076/−400, `mergeable: clean`, CI success (`51371982035`).
- `774dd17` — предок `7159caf` (PR #65 head); слияние #64 лишь продвинет `integration/proof-merge-v4` до дерева `774dd17`, но `integration` не является базой PR #65 и не вливается в `main`.
- `integration/proof-merge-v4` уже не является предком `feat/detector-backlog` (не хватает только merge-коммита `4a8ff4d`), поэтому после слияния #64 «догонять» ветки не нужно.
- **Действие:** закрыть #64 как superseded by #65 (или переоткрыть/retarget на `main`, если выбрана поэтапная интеграция — этап 3 в INTEGRATION_PLAN.md).

## B4 — [P1, документация] `docs/MASTER_COMPLETION_AUDIT.md` устарел

На `7159caf` файл пишет: «Всего PR 43. Merged: #1–#12, #14 (основная ветка `main`), #36–#43 (`integration/proof-merge-v4`)… Открытых PR нет». Фактически на 2026-12-24: 65 PR; merged 40 (#1–#12 в `main`; #14 и #36–#56, #58–#63 в `integration/proof-merge-v4`); closed unmerged 23 (#13, #15–#35, #57); open 2 (#64, #65). Последнее изменение файла — в `docs/audit-actualization` (2026-12-18).

**Действие:** обновить раздел «Инвентаризация PR» перед/после merge или пометить файл как исторический снимок на дату.

## B5 — [P2, устаревшие refs] `docs/section1..3`, PR #57

- `docs/section1-inventory` (`565f54c`), `docs/section2-architecture` (`2ad42d1`), `docs/section3-detector-coverage` (`e16aae2`): по 1 коммиту от `main`, PR #15–#17 закрыты без merge. Файлы `docs/component-inventory.md`, `docs/architecture-contract.md`, `docs/detector-coverage.md` позже переписаны в стеке (версии не совпадают: `git diff --quiet` → DIFF); в PR #65 не входят. Удалить refs после подтверждения.
- PR #57 (`docs/master-audit-refresh`, head `dd79977`): ветка на remote удалена, коммит в PR #65 не входит; его `docs/MASTER_COMPLETION_AUDIT.md` позже обновлён в стеке. Действий не требуется.

## B6 — [P2, ограничение проверки] Локально не проверены 63 теста (bubblewrap/toolchains)

В локальных прогонах `63 skipped` на `7159caf` (60 skipped на PR #64, 29 на phase11): нет bubblewrap и части компиляторов/рантаймов, которые CI ставит в шагах 5–6 (`Install bubblewrap sandbox and language toolchains`, `Require a working bubblewrap sandbox and all toolchains`). Поэтому динамические пробы, harness и language-probe тесты проверены только CI-прогоном (который сейчас красный из-за B1); в CI «1750 passed» может отличаться от локального счёта. Для полного локального подтверждения нужен `sudo bash /vercel/sandbox/.mini/computer_setup.sh` и установка toolchains, либо повтор после фикса B1 в CI.

## B7 — [информационно] Рабочее дерево `/vercel/sandbox/repo` не пустое

На момент аудита HEAD = `7159caf` (`feat/stage6-dependency-reporting`), локальные изменения пользователя/прошлых прогонов: modified `.mlai/CONVENTIONS.md`, `pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`; untracked `SP1_CRYPTO_FINDINGS_VERIFICATION.md`, `SP1_END_TO_END_EXPLOITABILITY_AUDIT.md`, `benchmark/` (4 configs + прочее), `docs/AUDIT_BACKLOG.md`, `docs/audit-50e51d4*`, `docs/benchmark/`, `examples/pqreadiness-out/`. Аудит их не трогал (снапшот before/after совпал). В ветки/PR они не входят; `benchmark/bounty-2026-12/configs/*.yaml` нужны для B1.

## Что осталось за пределами аудита

- Нет доступа к логам job'а целиком (GitHub отдаёт blob-хранилище логов, заблокированное allowlist); вывод по CI основан на check-run аннотациях и статусах шагов API — они однозначно указывают на `test_benchmark_configs_enable_pdf` (assert 0 == 4).
- Визуальная проверка сгенерированных PDF/HTML не выполнялась; сравнение форматов — по JSON-ключам и `check_reports.py`.
- CI-история всех промежуточных PR не выгружалась (только #64, #65 и локальные прогоны 8 групп).

## Статус на 2026-12-24 (после исправлений в рабочем дереве)

- **B1 — исправлено локально (не закоммичено).** `tests/test_stage6_reporting.py:242` читает tracked `tests/fixtures/benchmark_configs/*.yaml` (4 fixtures: cometbft, cosmos-sdk, hermes, sp1). Проверка не ослаблена: по-прежнему `assert len(configs) == 4` и `--pdf` в `flags`/`command` каждого конфига. Прогон: полный pytest в `/vercel/sandbox/repo` — **1750 passed, 63 skipped in 153.52s, exit 0**. Осталось: commit + push в `feat/stage6-dependency-reporting`.
- **B2 — исправлено локально (не закоммичено).** `pqreadiness-out/` пересобран в чистом дереве от `7159caf` + B1: изменены 7 файлов (`cbom.json`, `scan.json`, `snapshot.json`, `vex.json`, `report.{html,md,pdf}`), `sarif.json` не меняется; excluded 24 → 27 (23 базовых + 4 fixtures). Проверка в чистом клоне `/tmp/regen` (GitHub origin, полная история): `scripts/check_reports.py` → **exit 0, «отчёты соответствуют генератору: 8 файлов, 41 находок»**. В рабочем дереве `scripts/check_reports.py` → exit 1 (27 vs 28) из-за untracked `examples/pqreadiness-out/report.html`. Осталось: commit + push.
- **B3–B6 — без изменений** (см. выше). B3: PR #64 закрыть как superseded. B4: `docs/MASTER_COMPLETION_AUDIT.md` устарел. B5: `docs/section1..3` архивировать. B6: 63 skipped без bwrap/toolchains.
- **B7 — обновлено:** в рабочем дереве HEAD `7159caf`; к прежним посторонним правкам (`pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) добавились незакоммиченные исправления B1/B2: `tests/test_stage6_reporting.py`, untracked `tests/fixtures/benchmark_configs/` (4 файла), 7 файлов `pqreadiness-out/`. В коммит PR #65 брать только относящиеся к B1/B2 файлы.
