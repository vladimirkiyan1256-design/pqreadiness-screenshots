# BRANCH_AUDIT

Read-only аудит содержимого веток. Код, ветки, PR и `pqreadiness-out/` в репозитории не изменялись; все проверки выполнялись в копиях `/tmp/pq-audit/*`.

## 1. Методика и окружение

- Зеркало remote: `git clone --mirror https://github.com/vladimirkiyan1256-design/pqreadiness.git /tmp/pq-audit/mirror`.
- `main` = `49633f8a879384337abcc40682b173998ece16b1`; PR #65 head = `7159caf3be497365efe31ad2d9406fc38ad55dc9`; PR #64 head = `774dd1794eae4e1d9776a64684bb58df0b4fa27b`.
- Рабочие копии: `git archive <ref> | tar -x` в `/tmp/pq-audit/wt/<name>` (без `.git`, без editable-install); для `check_reports.py` — отдельный git-клон `/tmp/pq-audit/check-tip` с `origin` = GitHub URL и заблокированным fallback на editable install (`PYTHONPATH=<checkout>:/tmp/audit-cleanpath`).
- Интерпретатор: `/vercel/sandbox/repo/.venv/bin/python` (Python 3.11.2), `PYTHONDONTWRITEBYTECODE=1`, `pytest -q -p no:cacheprovider`.
- GitHub API: 65 PR (`/pulls?state=all`), check-runs и аннотации job'ов для #64/#65.

## 2. Базовый и групповой прогон тестов (чистые checkout'ы, без editable fallback)

| Группа (ветка) | HEAD | Результат |
|---|---|---|
| baseline `main` | `49633f8` | **926 passed** in 81.15s, exit 0 |
| `feat/stage1-unified-finding` | `fc2fd2b` | **1134 passed** in 150.28s, exit 0 |
| `feat/stage6-research` | `0e339c1` | **1193 passed** in 144.74s, exit 0 |
| `feat/phase4-cross-module` | `379b48c` | 1277 passed in 225.07s, exit 0 (повторный одиночный прогон; первый параллельный прогон убит OOM, exit 137) |
| `feat/phase11-final-integration` | `6b50ed1` | **1433 passed, 29 skipped** in 216.74s, exit 0 |
| `feat/detector-backlog` (PR #64) | `774dd17` | **1692 passed, 60 skipped** in 154.15s, exit 0 |
| `integration/proof-merge-v4` | `4a8ff4d` | **1670 passed, 60 skipped** in 152.65s, exit 0 |
| `feat/stage6-dependency-reporting` (PR #65) | `7159caf` | **1 failed, 1748 passed, 63 skipped** in 165.07s, exit 1 |

Единственный локальный провал на PR #65:

```
FAILED tests/test_stage6_reporting.py::test_benchmark_configs_enable_pdf - assert 0 == 4
tests/test_stage6_reporting.py:243: assert len(configs) == 4
```

Он же воспроизводится в CI: run `51574967205` (event `pull_request`, head `7159caf`), job «scan», шаг «Run the test suite» — `FAILED tests/test_stage6_reporting.py::test_benchmark_configs_enable_pdf - assert 0 == 4` (аннотации check-run). Локальные 63 skipped в CI не пропускаются (CI ставит toolchains и bubblewrap); поэтому локальный прогон проверяет не все динамические пути.

PR #64: CI run `51371982035` (`pull_request`, head `774dd17`) — job «scan» `success`.

## 3. Содержательный аудит по группам

### A. Ветки, уже влитые в `main` (7 веток, PR #1–#12)

`fix/final-remediation`, `fix/corpus-nsa-verify`, `fix/fail-on-new-info`, `chore/reports-freshness-check`, `feat/corpus-gost-sm`, `feat/reports-integrity`, `feat/threat-model`. Уникальных изменений сверх `main` нет (0 коммитов ahead). Это база аудита.

### B. Детекторный backlog §2.2–§7.5 и правила §3.2 (ветки до `feat/llm-discovery`, закрытые PR #13–#35)

Цепочка: `feat/cross-module-graph` → `feat/unified-finding-model` (merge-коммит, 0 изменений) → `feat/aead-nonce-reuse` (§3.2-A) → `feat/ecdsa-nonce-security` (§3.2-B) → `feat/sigverify-bypass` (§3.2-C) → `feat/bls-validation` (§3.2-D) → `feat/domain-separation` (§3.2-E) → `feat/fs-statement` (§3.2-F) → `feat/hkdf-info` (§3.2-G) → `feat/jwt-token-rules` (§3.2-H) → `feat/mac-verify-key` (§3.2-I) → `feat/secret-logged` → `feat/secret-exception` (§3.2-J) → `docs/detector-backlog` (§3.3) → `feat/language-tiers` → `feat/ast-analysis` → `feat/call-graph` → `feat/data-flow` → `feat/state-analysis` → `feat/llm-discovery`.

- Изменения: правила детекторов в `pqreadiness/detect/misuse.py` и `pqreadiness/registry.py` (AEAD nonce reuse, ECDSA nonce, обход проверки подписи, BLS, domain separation, Fiat–Shamir, FS-секреты, HKDF info, JWT, MAC/verify-key, секрет в исключении), межмодульный граф/поток данных/последовательности в `pqreadiness/xmodule/*`, AST-фронтенды и language tiers (`pqreadiness/xmodule/languages.py`, `scripts/ast_frontends.py`), LLM-discovery (`pqreadiness/llm/*`), документация (`docs/component-inventory.md`, `docs/architecture-contract.md`, `docs/detector-coverage.md`, `docs/detector-backlog.md`, `docs/language-tiers.md`, `docs/ast-frontends.md`, `docs/llm-discovery.md`).
- Тесты: `tests/test_misuse.py`, `tests/test_xmodule_graph.py`, `tests/test_reach_lite.py`, `tests/test_languages.py`, `tests/test_ast_frontends.py`, `tests/test_llm_*.py` — во всех инкрементах есть добавленные тесты; удалённых `def test_` в этой группе нет.
- Риски: расширение эвристик детектора меняет состав находок (на self-scan: 15 → 41 находка); LLM- и toolchain-зависимые тесты требуют внешних ключей/компиляторов и скипаются локально (в CI включены).
- Все ветки — предки PR #65 head (кроме `docs/section1..3`, см. ниже).

### C. Stage 1–6, plan-v4 gaps, мастер-аудит, smoke (PR #36–#44)

`feat/stage1-unified-finding` (#36, 13 коммитов/+5207/−143), `feat/stage2-semantic-analysis` (#37), `feat/stage3-llm-discovery` (#38), `feat/stage4-verification` (#39), `feat/stage5-xmodule` (#40), `feat/stage6-research` (#41), `feat/plan-v4-gaps` (#42), `docs/master-completion-audit` (#43), `test/integration-smoke` (#44).

- Введена модель `Finding` (`pqreadiness/finding.py`, `verify.py`, `identity.py`, `models.py` — проекция legacy `assets`), канонический `scan.json` (`canonical.py`), отчёты v2 (`reporting.py`, `report.py`, `pdf/document.py`), верификация гипотез, research-intelligence, smoke-тесты.
- Формат `scan.json`: `schema` остаётся `pqreadiness-scan/1`, но добавлены top-level `semantic`, `reporting_schema: pqreadiness-reporting/2`, `vulnerability_cards`, `report_sections`; у finding прежние поля сохранены и добавлен вложенный объект `finding`; в `summary` добавлены `dimensions`. `sarif.json` (SARIF 2.1.0), `vex.json` (v1), `cbom.json` (CycloneDX 1.6), `snapshot.json` (v1) — версии не менялись.
- `report.md`: 94 → 977 строк; `report.html/report.pdf` пересобраны.
- Тесты на `feat/stage1-unified-finding` (1134 passed) и `feat/stage6-research` (1193 passed) — зелёные.

### D. Phase 2–11, remediation, docs/audit-actualization, fix/finding-id-consistency (PR #45–#55, #58)

`feat/phase2-fix-reliability` (#45), `feat/phase3-semantic-analysis` (#46), `feat/phase4-cross-module` (#47), `feat/phase6-llm-discovery` (#48), `feat/phase7-verification` (#49), `feat/phase8-research` (#50), `feat/remediation-phase7-8` (#51), `feat/phase9-correlation-risk` (#52), `feat/phase10-reporting-v2` (#53), `feat/phase11-final-integration` (#54), `docs/audit-actualization` (#55), `fix/finding-id-consistency` (#58, 43 коммита/+6435/−376, 30 не-выходных файлов).

- Ветки Phase 5 в репозитории нет (нумерация прыгает с phase4 на phase6).
- Изменения: reliability/llm/verification/research/correlation/reporting, CI-фиксы (`50e51d4` «repair CI verification failures», `d16d2a2` CI diagnostics, `797363f` CodeQL v4, `d79736f` pytest annotations), trust boundary верификатора (`pqreadiness/verification/engine.py`), атомарность ID находок (`identity.py`), probe propagation.
- Тесты: 1433 passed, 29 skipped на `feat/phase11-final-integration`; в `fix/finding-id-consistency` два старых теста (`test_a_non_python_path_is_unsupported_and_runs_nothing`, `test_python_runner_is_registered_and_other_languages_are_not`) заменены новым набором probe/runner-тестов (`tests/test_phase7_verification.py`, `tests/test_languages.py`) — число тестов выросло, ослабления нет.

### E. Продолжение detector-backlog (PR #56, #59–#64) и `integration/proof-merge-v4`

`feat/detector-backlog` — одна ветка, двигавшаяся после merge в `integration`: PR #56 (`d4d24e3`), #59–#63 (до `2e39ffd`), затем 8 коммитов `76cd44c..774dd17` (PR #64). Инкремент относительно `fix/finding-id-consistency`: 55 коммитов, 76 файлов (68 не-выходных), +6374/−700, 39 тестовых файлов, 7 docs.

- PR #64 (8 коммитов, 31 файл, +1076/−400): AUD-01 — защищённая передача результатов проб и advisory-наблюдений, evidence dossier только для promoted-находок, регрессионные тесты, пересобранные отчёты; `mergeable: clean`; CI success.
- Удалены 3 старых теста (`test_fuzz_executes_in_harness_and_weak_key_is_reproduced`, `test_not_reproduced_probe_rejects_without_promotion`, `test_reproduced_probe_confirms_and_promotes_with_dossier`) — заменены новыми provenance/trust-boundary тестами в `tests/test_phase7_verification.py` (общее число тестов 1670 → 1692).
- `integration/proof-merge-v4` (`4a8ff4d`): merge-снимок PR #36–#63; дерево совпадает с `2e39ffd`. Не является предком PR #65 только из-за самого merge-коммита: `stage6..integration` = 1 коммит, `integration..stage6` = 20 коммитов (#64: 8 + #65: 12).

### F. `feat/stage6-dependency-reporting` (PR #65, 12 коммитов сверх #64)

Инкремент: 12 коммитов, 32 файла (24 не-выходных), +2420/−257, 11 тестовых файлов, 1 docs-файл. Суммарно main..`7159caf`: 273 коммита, 168 файлов (122 A / 46 M), +46511/−537; тестовых файлов 61 → 94, python-модулей 66 → 109, md-документов 18 → 28.

- Stage 6 dependency reporting (`18eaaa5`, `a4cadcf`, `7159caf`): `pqreadiness/reporting.py` (отчётные карточки/секции), `canonical.py`, `vex.py`, `scripts/check_reports.py`, `tests/test_check_reports.py`, `tests/test_stage6_reporting.py`.
- Харденинг supervisor/проб (`af4f993`, `196109c`, `6384a54`, `414a976`, `7ee7243`, `8d5dd00`, `16b6966`, `e470f59`): fail-closed `prctl(PR_SET_DUMPABLE)`, seccomp/BPF проверка архитектуры, лимиты пробника, доверенный relay, подавление находок в `detect/backlog.py` и `misuse.py`.
- Требует закрытия blockers B1–B2 (см. BLOCKERS.md).

## 4. Сквозные находки

1. **Идентификаторы находок стабильны.** 15 ID находок `main` — подмножество 41 ID на `7159caf`; множества ID одинаковы у `integration/proof-merge-v4`, `feat/detector-backlog` и `feat/stage6-dependency-reporting` (41 шт.). Self-scan: score 100.0/A (main) → 83.5/B (tip), находки 15 → 41 (37 info/weak_primitive, 4 medium/implementation_bug; 5 подавлено baseline).
2. **Отчёты на PR #65 не воспроизводятся в чистом checkout.** В чистом клоне `7159caf` с `origin`=GitHub URL `python scripts/check_reports.py` возвращает exit 1: 12 расхождений, основное — `scope.files.excluded: в репозитории 24, в свежем прогоне 23` (остальные — производные). Причина: при генерации отчётов в рабочем дереве присутствовал неотслеживаемый `examples/pqreadiness-out/report.html`, матчащийся дефолтным exclude (проверено: разница множеств исключённых файлов — ровно этот файл); в чистом клоне его нет. Дополнительно в закоммиченном `pqreadiness-out/scan.json` `scope.base.path` содержит абсолютный путь окружения разработки (`/vercel/sandbox/repo/pqreadiness/data/cve-nvd-full.json.gz`). PR body #65 утверждает «`check_reports.py`: 8 файлов, 41 находка, соответствуют генератору» — в чистом checkout это неверно.
3. **PR #65 body утверждает `1750 passed, 63 skipped`; фактически в чистом checkout `1 failed, 1748 passed, 63 skipped`** (`test_benchmark_configs_enable_pdf`). Локальный прогон в рабочем дереве с untracked `benchmark/bounty-2026-12/configs/*.yaml` (4 файла) дал бы 1750 passed — тест зависит от untracked-файлов.
4. **Документация устарела:** `docs/MASTER_COMPLETION_AUDIT.md` на `7159caf` пишет «Всего PR 43 … Merged: #1–#12, #14, #36–#43 … Открытых PR нет»; фактически PR 65 (40 merged, 23 closed unmerged, 2 open), merged в `integration` — #36–#56, #58–#63, открыты #64/#65. Файл обновлялся последний раз в `docs/audit-actualization` (2026-12-18), позже не актуализировался.
5. **Публичные интерфейсы:** новых подкоманд/опций `scan` относительно `main` нет; новые ключи `scan.json` (см. §C), новые модули `reporting.py`, `verification/engine.py`, `xmodule/languages.py`, `xmodule/integration.py`, `llm/*`. `pyproject.toml` не менялся — новых Python-зависимостей нет. Workflow `.github/workflows/crypto-readiness.yml` (+101/−3): toolchains/bwrap, `workflow_dispatch` входы LLM, CodeQL v4, аннотации pytest; CI теперь требует `harness.available()` (bubblewrap) и toolchains в job.
6. **Секреты:** в добавленных строках `main..tip` найден один тестовый пример `password = 'Sup3rS3cr3tValue123456'` (в тесте), ключей/токенов нет.
7. **Дубли и пересечения файлов:** `pqreadiness/cli.py` менялся в 19 инкрементах, `tests/test_misuse.py` — в 16, `detect/misuse.py` и `registry.py` — в 15, `README.md` — в 13, `MASTER_COMPLETION_AUDIT.md` — в 11, `harness.py` — в 10. Конфликтов нет, потому что стек линейный (родитель каждого следующего — предыдущий), но ревью чего-либо, кроме PR #65 целиком, требует аккуратной последовательности (см. DEPENDENCY_GRAPH.md).
8. **Документация в ветках `docs/section1..3`** (PR #15–#17, closed unmerged): `docs/component-inventory.md`, `docs/architecture-contract.md`, `docs/detector-coverage.md` впоследствии переписаны/расширены в стеке; refs на remote остались, но уникальной ценности не несут (contents differ from tip: 124→57, 76→171, и т.д.).
9. **PR #57** (`docs/master-audit-refresh`, head `dd79977`) — ветка удалена, коммит не входит в PR #65; его единственный файл `docs/MASTER_COMPLETION_AUDIT.md` позже обновлён в стеке.
10. **Рабочее дерево `/vercel/sandbox/repo`** (не входит в аудит, не трогалось): HEAD `7159caf`, modified `.mlai/CONVENTIONS.md`, `pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`; untracked `SP1_*.md`, `benchmark/`, `docs/AUDIT_BACKLOG.md`, `docs/audit-50e51d4*`, `docs/benchmark/`, `examples/pqreadiness-out/`. Снапшот до/после совпал (`WORKING_TREE_UNCHANGED`).

## 5. Оценка рисков по веткам

| Группа | Риск | Обоснование |
|---|---|---|
| `main`-merged (7) | низкий | уже в `main`, ничего не менять |
| B: детекторные правила §2.2–§7.5 | средний | меняет состав находок и score; много правил в `misuse.py`/`registry.py`; есть тесты на все правила; требует проверки на корпусе/бенчмарке |
| C: Stage 1–6 (Finding model, reporting v2) | средний | меняет `scan.json` (аддитивно), `report.md`/HTML/PDF; 1134–1193 теста зелёные; ID стабильны |
| D: Phase 2–11 + fix/finding-id | средний | крупный объём (43+ коммитов), CI-инфраструктурные изменения, toolchain-зависимые тесты; 1433 passed |
| E: PR #64 (AUD-01, 8 коммитов) | средний | trust boundary/пробники; CI success; 1692 passed |
| F: PR #65 (Stage 6 dependency + hardening) | **блокер** | 1 fail в чистом checkout/CI; отчёты не совпадают с генератором на чистом клоне |
| stale: `docs/section1..3`, PR #57 | низкий | устаревшие docs/ref-only; удалить/закрыть |

## 6. Что проверено и что нет

- Проверено: полный pytest на 8 чистых checkout'ах (таблица §2), `check_reports.py` на чистом клоне `7159caf`, сравнение форматов `pqreadiness-out/*` main↔tip, self-scan main/tip, GitHub API PR/checks, `git merge-base`/`rev-list` топология, поиск секретов/бинарников, `pyproject.toml`.
- Не проверено: динамические пробы с реальными toolchains и bubblewrap (локально 63 skipped); CI-прогоны на всех промежуточных ветках (CI запускался только для #64, #65 и части PR — история check-run не выгружалась для всех); llm-eval с API-ключом; сборка PDF-сравнение визуально.

## 7. Статус на 2026-12-24: PR #65 наравне с остальными ветками

PR #65 (`feat/stage6-dependency-reporting`, head `7159caf`, база `main` `49633f8`, fast-forward, 273 коммита, 168 файлов, +46511/−537) проверялся тем же набором, что и прочие ветки (§2–§4): полный pytest, `check_reports.py`, формат `pqreadiness-out/*`, self-scan, топология, секреты, зависимости, CI-статус. Результаты:

- В чистом checkout `7159caf`: `1 failed, 1748 passed, 63 skipped` — `tests/test_stage6_reporting.py::test_benchmark_configs_enable_pdf` (B1); `check_reports.py` — 12 расхождений (B2).
- После локальных исправлений B1/B2 (в рабочем дереве, не закоммичены): полный pytest — **1750 passed, 63 skipped in 153.52s, exit 0**; `check_reports.py` в чистом клоне `/tmp/regen` (GitHub origin, полная история) — **exit 0, «8 файлов, 41 находок»**; в рабочем дереве — exit 1 (27 vs 28) из-за untracked `examples/pqreadiness-out/report.html` (в чистый клон не попадает).
- Изменение теста (B1): путь к конфигам заменён с untracked `benchmark/bounty-2026-12/configs/` на tracked `tests/fixtures/benchmark_configs/`; 4 fixtures добавлены в репозиторий; контракт теста сохранён (`len(configs) == 4`, `--pdf` в `flags` и `command` каждого); ни одна проверка не удалена и не ослаблена.
- Содержательные находки PR #64/#65 (trust boundary, seccomp/BPF, prlimit, backlog suppression) остаются как в §4; новых не выявлено.
- Решения по всем веткам: `BRANCH_DECISIONS.md`; порядок интеграции: `MAIN_INTEGRATION_CHECKLIST.md`.
- Ссылки на remote повторно сверены: 55 `refs/heads` не изменились с момента §1, поэтому таблица §2 применима к текущим головам.

## 8. Спецпроверка файлов, изменённых после hidden acceptance check

Проверены 4 файла из истории ветки; diff'ы просмотрены по коммитам (`git show`), тесты перепрогнаны 2026-12-24: `pytest tests/test_stage6_reporting.py tests/test_python_supervisor.py tests/test_languages.py tests/test_xmodule_integration.py` — **214 passed, 43 skipped, exit 0**.

1. **`pqreadiness/xmodule/languages.py`** (docstring, `e470f59`). Текст сужен до фактического поведения: Java и Kotlin пишут `unhashable` при пойманном сбое digest-операции, C/C++ — также при сбое хеширования или выделения буфера. Код проб не менялся; утверждение о том, что собственный outcome пробы не доверяется (verdict выводит verification engine), сохранено. Других изменений этого файла после hidden-check нет.
2. **`tests/test_xmodule_integration.py`** (`2c4fb51`). Ассерты `record["outcome"] == "reproduced"/"not-reproduced"` заменены на `"inconclusive"`, но добавлены `observations_verdict` / `observations_trusted is False` / `advisory is True` / `integrity == "untrusted-worker"`; проверки отсутствия утечки секретов и `needs-manual-review` сохранены. Гарантия не ослаблена: доверие к worker-наблюдениям явно запрещено и закреплено, причина восстановлена через `observations_verdict`.
3. **`pqreadiness/harness.py`** (`e470f59`, `8d5dd00`, `7ee7243`, `414a976`). В `e470f59` `_become_non_dumpable()` стал fail-closed: `prctl(PR_SET_DUMPABLE)` с `use_errno=True`, ненулевой результат/исключение → `_error("supervisor: cannot become non-dumpable: ...")` и запуск child не происходит. Комментарии/контракт приведены в соответствие с fail-closed моделью; `main()` стал проверять ошибку hardening. Дополнительно закрыты arch-check BPF-фильтра и проверка `prlimit64` (только `pid==0`, `RLIMIT_CPU` для записи). Гарантии усилены: ошибка hardening блокирует worker; тесты `tests/test_python_supervisor.py` проверяют это (28 тестов проходят в текущем дереве; в целевом прогоне 214 passed включает их).
4. **`tests/test_languages.py`** (`76cd44c`). `_probe_outcome` теперь читает advisory-вердикт из `evidence.assess(...)`, а не `evidence.outcome`; `test_generated_probe_runs_inside_real_sandbox` вместо одного `outcome == "reproduced"` проверяет 5 условий (`outcome=inconclusive`, `observations_trusted=False`, `observations_integrity=untrusted-worker`, `advisory=True`, `protocol=pqreadiness-probe/2`, `verdict=violation`), второй тест — симметрично (`needs-manual-review`, `verdict=holds`). Ни один ассерт не ослаблен, число проверок выросло; `_run_direct` переведён на разбор framed stdout как в проде.

**Вывод:** все четыре изменения соответствуют реальной модели «worker-наблюдения — недоверенные, hardening fail-closed»; существующие гарантии не ослаблены. Отдельный файл `pqreadiness/xmodule/graph.py` и `tests/test_xmodule_graph.py` в рабочем дереве изменены вне этих коммитов (посторонние незакоммиченные правки) — в PR #65 их включать не нужно.

## 9. Свежие проверки 2026-12-24 (этот прогон)

| Проверка | Результат |
|---|---|
| `git ls-remote origin` vs зеркало | 55 heads + pull refs совпадают; `main` `49633f8`, PR #65 `7159caf` |
| Полный pytest в `/vercel/sandbox/repo` (рабочее дерево с незакоммиченными B1/B2 + посторонним тестом) | **1750 passed, 63 skipped in 153.52s, exit 0** |
| `pytest tests/test_stage6_reporting.py` | **11 passed, exit 0** |
| `scripts/check_reports.py` в чистом клоне `/tmp/regen` (B1/B2, полная история, GitHub origin) | **exit 0, «8 файлов, 41 находок», excluded 27** |
| Полный pytest в чистом клоне `/tmp/regen` (7159caf + B1/B2, без посторонних правок) | **1749 passed, 63 skipped in 151.89s, exit 0** |
| `scripts/check_reports.py` в рабочем дереве | exit 1: 27 vs 28 — untracked `examples/pqreadiness-out/report.html` |
| check-runs GitHub: `fc2fd2b`, `0e339c1`, `379b48c`, `6b50ed1`, `774dd17` | `scan` = **success** |
| check-run GitHub: `7159caf` (PR #65) | `scan` = **failure** (до исправлений B1/B2) |
| `git merge-tree --write-tree main <archive-branch>` для 4 архивных | rc 0 (текстовых конфликтов нет; всё равно Archive) |
