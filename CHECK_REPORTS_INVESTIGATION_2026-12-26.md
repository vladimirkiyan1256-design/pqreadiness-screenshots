# Расследование двух причин check_reports.py: состав scan scope и provenance

Дата: 2026-12-26
Статус: только расследование. Код, тесты, `pqreadiness-out/*` и Git-состояние PQReadiness не изменялись.
HEAD: `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`, ветка `feat/stage6-dependency-reporting`.
Правила ниже предложены к согласованию; пересборка отчётов (`--write`) и коммит не выполнялись.

## 1. Исходное состояние и воспроизведение

`python scripts/check_reports.py` в рабочем дереве: exit 1, 18 расхождений.

- 12 — счётчик `excluded` (в отчётах 84, свежий прогон 92):
  - `scan.json`: `scope.files.excluded` и `summary.excluded`;
  - `report.md` / `report.html`: строки «Исключено по умолчанию: 84 файлов…» и «…исключено 84…»;
  - `report.pdf`: слова `84` против `92`.
- 6 — `project_commit`: `4e6d37fa22eb…` в `scan.json`, `sarif.json`, `cbom.json`, `report.md`, `report.html`, `report.pdf` против ожидаемой исходной ревизии `4c1a9bc50cae…`.

Тесты отчётности: `tests/test_check_reports.py tests/test_report_consistency.py tests/test_report_details.py tests/test_phase10_reporting.py` → `136 passed in 7.00s`, exit 0.

Контрольный эксперимент — чистый клон HEAD (`git clone --no-hardlinks` в `/tmp/check-clean-clone`):

- с URL origin клона `https://github.com/vladimirkiyan1256-design/pqreadiness.git`;
- `python scripts/check_reports.py` → exit 0: `отчёты соответствуют генератору: 8 файлов, 41 находок`.

Тот же клон до замены origin (локальный путь `/vercel/sandbox/repo`) падал только на 6 строках паспорта `Источник:` — расхождений по `excluded` и `project_commit` не было. Значит, закоммиченные отчёты HEAD соответствуют чистому дереву HEAD; все 18 расхождений созданы состоянием рабочего дерева.

## 2. Причина 1 — состав scan scope

### Механизм

1. `pqreadiness/detect/source.py:64-71` — `_iter_files()` обходит каталог через `os.walk` и отбрасывает только имена из `SKIP_DIRS`. Он не читает git-индекс и `.gitignore`: неотслеживаемые файлы в обход попадают.
2. `pqreadiness/detect/source.py:443-449` — для каждого файла:
   - расширение из `SKIP_EXTENSIONS` (`pdf`, изображения, архивы и т. п.) пропускается до учёта;
   - если путь совпал с шаблоном исключения, выполняется `result.excluded += 1`.
3. `pqreadiness/excludes.py:26-39` — `DEFAULT_PATTERNS` содержит сегмент `examples` (а также `benchmarks`, `benches` и т. п.). `pqreadiness/cli.py:49-50` добавляет эти шаблоны к `--exclude`/политике. Поэтому **каждый** не-скип-файл под `examples/`, включая неотслеживаемые документы аудита, увеличивает `excluded`.
4. `scripts/check_reports.py` пересобирает отчёт через `scan .` (`README.md:531`), а `scope.files.excluded`/`summary.excluded` не нормализуются (`README.md:537`) и попадают в `scan.json`, `report.md`, `report.html`, `report.pdf`.

### Арифметика счётчика

Свежий подсчёт по текущему рабочему дереву (та же логика `_iter_files` + `excludes.matches` + `SKIP_EXTENSIONS`):

| Категория | Файлов |
|---|---:|
| Всего посчитано как excluded сейчас | 92 |
| Отслеживаемые git | 27 (`tests` 12, `examples` 12, `benchmarks` 3) |
| Неотслеживаемые git | 65 (`examples/branch-audit-2026-12-24/**` 64 + `examples/pqreadiness-out/report.html` 1) |
| Из них с mtime ≤ 2026-12-26 19:27:45 (момент пересборки отчётов) | 84 = 27 отслеживаемых + 57 неотслеживаемых |
| Созданы после пересборки (19:45–20:04) | 8 |

Закоммиченные отчёты HEAD (`git show HEAD:pqreadiness-out/report.md`): «Исключено по умолчанию: 27 файлов» — ровно число отслеживаемых excluded. В чистом клоне свежий прогон даёт те же 27, поэтому `check_reports.py` там проходит по scope.

В рабочих отчётах, пересобранных 19:27, записано 84. Ваше наблюдение «84 → 90» — промежуточный момент: к 19:45 существовало 6 из 8 новых файлов, к 20:04 — все 8:

- `examples/branch-audit-2026-12-24/followup-2026-12-26/git_state.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/pqreadiness_out_sha256.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/pqreadiness_out_sizes.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/check_reports.stderr.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/check_reports.stdout.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/check_reports.exit_code.txt`
- `examples/branch-audit-2026-12-24/followup-2026-12-26/report_tests.log`
- `examples/branch-audit-2026-12-24/FINAL_VERIFICATION_FOLLOWUP_2026-12-26.md`

Все расширения аудита (`.md`, `.diff`, `.txt`, `.log`, `.json`) не входят в `SKIP_EXTENSIONS`, поэтому считаются. Создание этого файла добавляет ещё один `.md` и поднимает счётчик с 92 до 93 — это само по себе воспроизводит причину.

### Почему не подходит простое исключение в `.pqreadiness.yaml`

Явный `exclude` из политики (`pqreadiness/cli.py:45-50`) сливается с шаблонами и передаётся тем же списком в `scan_path`; `source.py:447-448` увеличит `excluded` при любом совпадении, независимо от источника шаблона. Плюс изменится `config_hash` и потребуется пересборка всех форматов. Это не отделяет аудит от входа.

### Предлагаемое правило 1 — стабильный вход отчёта

**Правило: вход генерации отчёта — только файлы, отслеживаемые Git на сканируемой ревизии; неотслеживаемые файлы рабочего пространства (аудит, временные выгрузки, логи) в scan scope, находки и счётчики не входят.**

Рекомендуемая реализация: `scripts/check_reports.py` (и `--write`) запускает `scan` в чистом временном git-worktree на `HEAD` (detached), а не в рабочем каталоге. Это совпадает с контрактом `README.md:547` («отчёты собираются из git-клона»), сохраняет `origin`/`Источник:` и `source_commit`, не меняет поведение CLI-сканера для пользователей и оставляет счётчики `excluded`/`skipped_tests` детерминированными.

Альтернативы и компромиссы:

- **B.** Флаг сканера «только отслеживаемые» (`git ls-files`) для отчётной сборки: учитывает незакоммиченные правки отслеживаемых файлов локально, но добавляет новый режим в сканер и тесты.
- **C.** Без кода: держать артефакты аудита вне дерева PQReadiness (они уже публикуются в отдельном `pqreadiness-screenshots`), перенеся `examples/branch-audit-2026-12-24/` и `examples/pqreadiness-out/report.html` наружу без удаления. Работает, но не защищает от будущих неотслеживаемых файлов.
- **Отклонено:** нормализовать `excluded`/`skipped_tests` в `check_reports.py` — это скрывает реальный дрейф состава сканирования; удалять/чистить рабочие файлы — запрещено условиями задачи и ломает сохранение артефактов.

## 3. Причина 2 — provenance (`project_commit`)

### Как считается ожидаемая ревизия

- `pqreadiness/git.py:72-90` — `source_commit(repo)` берёт последний коммит, меняющий что-либо, кроме `pqreadiness-out/`, `benchmarks/report.json`, `benchmarks/report.md`.
- `scripts/check_reports.py:668-690` — `expected_source_commit()` берёт последний коммит, трогавший `pqreadiness-out/` (`report_commit`), затем его родителя и возвращает `source_commit(родитель)`. Допущение в docstring (`check_reports.py:671-675`): отчёт собирается до коммита с отчётами, пока HEAD — родитель, то есть коммит с отчётами меняет только отчётные артефакты.
- В структурном сравнении `project_commit` маскируется (`check_reports.py:88-100`), а соответствие исходной ревизии проверяется отдельно.

### Что произошло в истории

- Последний коммит, трогавший `pqreadiness-out/`: `4e6d37fa22eb…` (2026-12-24 16:02 UTC). Его родитель: `4c1a9bc50cae…`.
- `4e6d37f` изменил не только 8 файлов отчётов, но и `scripts/check_reports.py` и `tests/test_check_reports.py`. `4c1a9bc` — тоже (плюс отчёты). `564d41a` также менял тесты и отчёты.
- `source_commit(4c1a9bc)` = `4c1a9bc` (коммит менял `scripts/check_reports.py` и тесты), поэтому `expected_source_commit` = `4c1a9bc50cae`.
- `source_commit(HEAD=4e6d37f)` = `4e6d37f` (коммит менял `scripts/check_reports.py` и тесты). Пересборка отчётов 2026-12-26 19:27 шла при HEAD `4e6d37f`, сканер записал `project_commit = 4e6d37f`.
- Закоммиченные в `4e6d37f` отчёты содержат `4c1a9bc`: они были собраны до коммита, пока HEAD был родителем `4c1a9bc`, и потому проходят проверку (подтверждено чистым клоном). Рабочая пересборка заменила их на `4e6d37f`.

### Проверка правила в одноразовом клоне

В `/tmp/check-clean-clone` поверх `4e6d37f` сделан тестовый коммит только с `pqreadiness-out/report.md` (новый HEAD `4967cf384c6b…`; коммит только в `/tmp`, не в PQReadiness). После него:

```
expected_source_commit = 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
source_commit(HEAD)    = 4e6d37fa22eb81d3c4e89edc7873ff616f3b5492
```

Существующий тест `tests/test_check_reports.py:772-807` фиксирует ту же логику для пары «исходный коммит → коммит только с отчётами».

### Предлагаемое правило 2 — provenance

**Правило: проверка `expected_source_commit` сохраняется; коммит с отчётами обязан быть report-only, а отчёты пересобираются после коммита исходных изменений.**

Порядок:

1. Закоммитить изменения исходников/тестов (без `pqreadiness-out/*`) как коммит `S`.
2. Пересобрать отчёты на `HEAD=S` (по правилу 1 — из чистого дерева `S`).
3. Закоммитить только `pqreadiness-out/*` как коммит `R`.

Тогда `project_commit = S`, а после `R` `expected_source_commit = source_commit(S) = S`; локальная пересборка при `HEAD=R` тоже даёт `source_commit(R)=S`, поэтому расхождение не появляется скачком до следующего коммита. Историю (`564d41a`, `4c1a9bc`, `4e6d37f`) переписывать не требуется и нельзя: их закоммиченные отчёты уже проходят проверку в чистом клоне.

### Следствие для текущего дерева (после согласования правил)

- Текущие рабочие отчёты (`project_commit=4e6d37f`) не коммитить как итоговые: они собраны при HEAD `4e6d37f` и включают незакоммиченные правки отслеживаемых файлов.
- Сначала отдельным согласованным шагом закоммитить исходные/тестовые изменения (в рабочем дереве изменены `pqreadiness/harness.py`, `pqreadiness/xmodule/languages.py`, `pqreadiness/xmodule/graph.py`, `pqreadiness/verification/evidence.py`, тесты и др.; плюс `.github/workflows/crypto-readiness.yml`, `.mlai/CONVENTIONS.md`), затем пересобрать отчёты по правилу 1 и закоммитить только `pqreadiness-out/*`.

## 4. Что не выполнялось

- `scripts/check_reports.py --write` не запускался; `pqreadiness-out/*` не изменялись.
- Коммитов, push, merge, reset/clean/restore в PQReadiness не было.
- Код и тесты не изменялись; `136 passed` относится к неизменённым тестам отчётности.
- Временные клоны проверки находились только в `/tmp` (`/tmp/check-clean-clone`).
