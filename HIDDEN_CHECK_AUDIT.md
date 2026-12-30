# HIDDEN_CHECK_AUDIT (короткий аудит 4 изменений после hidden acceptance check)

Дата 2026-12-24. Только анализ; код не менялся. Diff'ы получены `git show <commit> -- <file>`, текущее поведение сверено с кодом, тесты перепрогнаны. Коммиты: docstring `pqreadiness/xmodule/languages.py` — `e470f59`; `tests/test_xmodule_integration.py` — `2c4fb51`; `pqreadiness/harness.py` — `e470f59` (код) и `8d5dd00` (контрактные комментарии); `tests/test_languages.py` — `76cd44c`.

## 1. `pqreadiness/xmodule/languages.py` (docstring, `e470f59`)

- **Было:** «Java, Kotlin и C/C++ emit `unhashable` when hashing or allocation fails».
- **Стало:** «Java and Kotlin emit `unhashable` when a catchable digest operation fails; C/C++ also when hashing or buffer allocation fails».
- **Проверка по коду:** Java `_JAVA_PROBE.sha256` (`languages.py:634-644`) и Kotlin `_KT_PROBE.sha256` (`:1031-1045`) ловят `Exception` и возвращают `"unhashable"`; C `__pqr_sha256` (`:1600-1606`) и `__pqr_observe` (`:1621-1623`) возвращают `"unhashable"` при `calloc`/`malloc` == NULL; остальные языки в этом файле его не возвращают.
- **Контракт:** предложение «verification engine evaluates the property and derives `reproduced`/`not-reproduced`; the probe's own outcome text is never trusted» сохранено и соответствует `verification/evidence.py:588-602`.
- **Вывод:** только уточнение текста под фактическое поведение, кода нет. Теста на формулировку нет; поведение покрыто `tests/test_languages.py::test_generated_probe_runs_inside_real_sandbox` (в этом окружении skipped без компиляторов, см. §5).

## 2. `tests/test_xmodule_integration.py` (`2c4fb51`)

- **Было (3 теста):** `outcome == "reproduced"`, `status == "confirmed"`; `outcome == "not-reproduced"`, `status == "rejected"`; в scan-тесте `verification_status == "confirmed"`.
- **Стало:** `outcome == "inconclusive"`, `status == "needs-manual-review"`, `observations_verdict == "reproduced"` / `"not-reproduced"`, `advisory is True`; в scan-тесте `verification_status == "needs-manual-review"`; проверка утечки IV (`"\x00" not in payload and "IV = " not in payload`) сохранена.
- **Контракт:** `verification/engine.py:11-18` требует: worker-наблюдение остаётся `inconclusive → needs-manual-review`, `observations_integrity=untrusted-worker`, `observations_trusted=false`, `advisory=true`; `reproduced`/`not-reproduced` worker никогда не подтверждает и не отвергает находку, а хранится как advisory verdict (`evidence.untrusted_observations`, `evidence.py:588-602`).
- **Вывод:** старые ассерты противоречили контракту; новые проверяют **больше** (4–5 полей вместо 1–2), включая сохранение verdict и отсутствие утечки. Гарантия не ослаблена, а усилена.
- **Регрессия:** `tests/test_xmodule_integration.py::test_probe_observations_are_untrusted_advisory_and_keep_verdict`, `::test_execution_failures_are_not_marked_as_untrusted_observations`, `tests/test_stage4_verification.py:148-174,254-255`, а также изменённые тесты. В этом окружении 3 изменённых теста skipped (нужен bwrap); файлы `test_stage4_verification.py`, `test_python_supervisor.py`, `test_xmodule_integration.py` — **67 passed, 17 skipped, exit 0**.

## 3. `pqreadiness/harness.py` (`8d5dd00` комментарии/контракт, `e470f59` fail-closed)

- **Было:** `_become_non_dumpable()` вызывал `prctl(4,0,0,0,0)` и глотал `AttributeError/OSError` (`pass`); `main()` вызывал его без проверки.
- **Стало:** `ctypes.CDLL(None, use_errno=True)`, `set_errno(0)`, проверка `result != 0` → `raise OSError(...)`; `main()` ловит ошибку и вызывает `_error("supervisor: cannot become non-dumpable: ...")`, возвращает 0, child не запускается.
- **Контрактные комментарии (`8d5dd00`):** «supervisor child filter only allows RLIMIT_CPU; launcher has already applied the other limits before exec»; «seccomp_data: nr at 0, arch at 4, args u64 at 16, 24, 32... pid low at 16, resource low at 24, new_limit low/high at 32/36»; «"supervisor" is reserved: supervisor strips it from every child payload». Сверено с кодом: фильтр читает смещения 4 (arch), 0 (nr), 16 (pid), 24 (resource), 32/36 (new_limit), проверяет native arch и x32-бит, разрешает `prlimit64` только `pid==0` и запись только `RLIMIT_CPU`/чтение; `_supervisor_failure` (`:279-280`) и `test_forged_supervisor_marker_is_stripped_from_child_payload` подтверждают снятие поля.
- **Вывод:** комментарии соответствуют коду; поведение стало fail-closed (раньше ошибка hardening игнорировалась — закрыто в `e470f59`).
- **Регрессия:** `tests/test_python_supervisor.py::test_supervisor_hardening_failure_emits_error_and_never_starts_worker` (2 параметра), `::test_supervisor_hardening_blocks_fd_open_while_dumpable_open_is_allowed`, `::test_child_prlimit_is_limited_to_own_cpu_resource`, `::test_supervisor_filter_validates_arch_and_rejects_x32_numbers`, `::test_probe_relay_refuses_to_start_when_it_cannot_become_non_dumpable`. В этом окружении 5 passed; 28 supervisor-тестов собираются; полный файл проходит.

## 4. `tests/test_languages.py` (`76cd44c`)

- **Было:** `_probe_outcome` возвращал `evidence.outcome(evidence.assess(result))`; тест sandbox-пробы ждал `record["outcome"] == "reproduced"`; второй — `"not-reproduced"` и `status != "confirmed"`.
- **Стало:** `_probe_outcome` читает advisory verdict через `evidence.VERDICT_OUTCOME[assessed["verdict"]]` (потому что для untrusted-worker `evidence.outcome()` всегда `"inconclusive"`); `_run_direct` разбирает framed stdout через `harness._parse_payload` (как прод); тесты проверяют `outcome == "inconclusive"`, `observations_trusted is False`, `observations_integrity == "untrusted-worker"`, `advisory is True`, `protocol == "pqreadiness-probe/2"`, `verdict == "violation"` / `"holds"`, второй — `status == "needs-manual-review"`.
- **Контракт:** то же требование `engine.py:11-18`; старый `outcome == "reproduced"` проверял неверное (worker не доверяется), а не гарантию продукта. Новые проверки закрепляют и недоверие к worker, и корректность самой пробы.
- **Вывод:** не ослабление; число проверок выросло (6 вместо 1 и 4 вместо 2), добавлены негативные признаки доверия.
- **Регрессия:** те же тесты + `test_stage4_verification.py` (проверяет `observations_integrity`/`observations_verdict`). Итог: `test_stage4_verification.py + test_python_supervisor.py + test_xmodule_integration.py` — 67 passed, 17 skipped, exit 0. Целевые `test_languages.py` sandbox-тесты здесь 19 skipped (нет toolchains/bwrap); в целевом CI с `PQR_REQUIRE_TOOLCHAINS=1` они исполняются.

## 5. Дополнительно (вопросы из ревью)

- **`check_reports.py` vs генератор:** `scripts/check_reports.py:754-761` вызывает `python -m pqreadiness scan . --out <tmp> --profile enterprise --json --pdf` — тот же CLI, что и генерация; исключения общие (`pqreadiness/excludes.py`, `DEFAULT_PATTERNS`). В чистом клоне `<tmp>/regen` (B1/B2, полная история): **exit 0, «8 файлов, 41 находок», excluded 27**; в рабочем дереве 27 vs 28 — untracked `examples/pqreadiness-out/report.html` (учитывается как excluded). `git ls-files examples/pqreadiness-out/` = 0, `git check-ignore` для него exit 1 (в `.gitignore` не значится) — при `git add -A` может попасть в коммит; коммитить только явные пути (`git add tests/test_stage6_reporting.py tests/fixtures/benchmark_configs pqreadiness-out/...`).
- **Границы шагов B1–B6:** `git merge-base --is-ancestor` подряд `49633f8→fc2fd2b→0e339c1→379b48c→6b50ed1→774dd17→7159caf` — все 6 проверок OK; дополнительные переносы не нужны. CI check-runs: `fc2fd2b`, `0e339c1`, `379b48c`, `6b50ed1`, `774dd17` — `scan` success; `7159caf` — failure до B1/B2.
