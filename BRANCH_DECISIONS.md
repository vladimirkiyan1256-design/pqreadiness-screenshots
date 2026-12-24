# BRANCH_DECISIONS

Решения по каждой ветке remote `https://github.com/vladimirkiyan1256-design/pqreadiness` (55 refs/heads, перепроверены `git ls-remote` 2026-12-24: совпадают с зеркалом `/tmp/pq-audit/mirror`). `main` = `49633f8`. Ничего не сливалось, не переписывалось и не удалялось; это только решение и обоснование.

Значения решения: **Integrate** (слить в main), **Integrate after fixes** (слить после снятия блокеров), **Already included** (уже входит в main или в PR #65 — отдельное действие не нужно), **Partial cherry-pick** (перенести часть), **Reject** (отклонить), **Archive** (закрыть/архивировать ветку без merge).

## Сводка

| Решение | Веток |
|---|---:|
| Integrate after fixes | 1 |
| Already included | 49 |
| Archive | 4 |
| **Всего** | **55** (включая main) |

Итог: интегрируется только PR #65 (`feat/stage6-dependency-reporting`) после исправлений B1/B2; остальные 42 ветки стека (плюс голова PR #65) и 7 merged-веток уже входят в его историю/`main`; 4 refs архивировать; PR #64 закрыть как superseded. Вне стека — только `docs/section1..3` и `integration/proof-merge-v4` (плюс удалённый ref PR #57).

## Таблица решений по веткам

| # | Ветка | HEAD | PR | Решение | Обоснование |
|---:|---|---|---|---|---|
| 1 | `chore/reports-freshness-check` | `1c4f1f5` | #9 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 2 | `docs/audit-actualization` | `df215bc` | #55 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 3 | `docs/detector-backlog` | `8bd6415` | #29 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 4 | `docs/master-completion-audit` | `9bea648` | #43 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 5 | `docs/section1-inventory` | `565f54c` | #15 | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 6 | `docs/section2-architecture` | `2ad42d1` | #16 | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 7 | `docs/section3-detector-coverage` | `e16aae2` | #17 | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 8 | `feat/aead-nonce-reuse` | `365581a` | #18 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 9 | `feat/ast-analysis` | `c86ab99` | #31 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 10 | `feat/bls-validation` | `afa724c` | #21 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 11 | `feat/call-graph` | `077a7e6` | #32 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 12 | `feat/corpus-gost-sm` | `54751ae` | #10 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 13 | `feat/cross-module-graph` | `93e2b71` | #14 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 14 | `feat/data-flow` | `2c06f80` | #33 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 15 | `feat/detector-backlog` | `774dd17` | #64, #63, #62, #61, #60, #59, #56 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 16 | `feat/domain-separation` | `8cd7d25` | #22 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 17 | `feat/ecdsa-nonce-security` | `402a7b6` | #19 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 18 | `feat/fs-statement` | `c1c87bd` | #23 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 19 | `feat/hkdf-info` | `7523fd9` | #24 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 20 | `feat/jwt-token-rules` | `edf3e44` | #25 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 21 | `feat/language-tiers` | `81db738` | #30 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 22 | `feat/llm-discovery` | `34225a7` | #35 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 23 | `feat/mac-verify-key` | `0c8fc29` | #26 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 24 | `feat/phase10-reporting-v2` | `daefdd6` | #53 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 25 | `feat/phase11-final-integration` | `6b50ed1` | #54 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 26 | `feat/phase2-fix-reliability` | `8fb5328` | #45 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 27 | `feat/phase3-semantic-analysis` | `24144c4` | #46 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 28 | `feat/phase4-cross-module` | `379b48c` | #47 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 29 | `feat/phase6-llm-discovery` | `78bd7c8` | #48 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 30 | `feat/phase7-verification` | `f398e5e` | #49 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 31 | `feat/phase8-research` | `8b49855` | #50 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 32 | `feat/phase9-correlation-risk` | `17b1b11` | #52 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 33 | `feat/plan-v4-gaps` | `0df3d84` | #42 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 34 | `feat/remediation-phase7-8` | `3746a7e` | #51 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 35 | `feat/reports-integrity` | `3973056` | #11 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 36 | `feat/secret-exception` | `bad064d` | #28 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 37 | `feat/secret-logged` | `69232c7` | #27 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 38 | `feat/sigverify-bypass` | `584c34a` | #20 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 39 | `feat/stage1-unified-finding` | `fc2fd2b` | #36 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 40 | `feat/stage2-semantic-analysis` | `0d973ae` | #37 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 41 | `feat/stage3-llm-discovery` | `13809ee` | #38 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 42 | `feat/stage4-verification` | `8c07df6` | #39 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 43 | `feat/stage5-xmodule` | `6a18197` | #40 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 44 | `feat/stage6-dependency-reporting` | `7159caf` | #65 | **Integrate after fixes** | PR #65 → main; 273 коммита, 168 файлов, +46511/−537; fast-forward от main. Блокеры B1/B2 исправлены в рабочем дереве, не закоммичены; после commit+push и зелёного CI — merge в main |
| 45 | `feat/stage6-research` | `0e339c1` | #41 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 46 | `feat/state-analysis` | `9f131df` | #34 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 47 | `feat/threat-model` | `1edcf8f` | #12 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 48 | `feat/unified-finding-model` | `70bc39e` | #13 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 49 | `fix/corpus-nsa-verify` | `28334c8` | #6 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 50 | `fix/fail-on-new-info` | `030677f` | #8 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 51 | `fix/final-remediation` | `42af9f3` | #7, #5, #4, #3, #2, #1 | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 52 | `fix/finding-id-consistency` | `cae1b65` | #58 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |
| 53 | `integration/proof-merge-v4` | `4a8ff4d` | — | **Archive** | QA-снимок; дерево == 2e39ffd (коммит в истории PR #65); merge создаст дубликат, в main не вливать |
| 54 | `main` | `49633f8` | — | **База** | default branch, целевая ветка интеграции |
| 55 | `test/integration-smoke` | `00ca7c8` | #44 | **Already included** | предок PR #65 (fast-forward стек); отдельный merge не нужен |

## Ветки вне списка refs/heads

| Объект | HEAD | Решение | Обоснование |
|---|---|---|---|
| PR #57 `docs/master-audit-refresh` (ref удалён) | `dd79977` | **Archive** | закрыт без merge; единственный файл `docs/MASTER_COMPLETION_AUDIT.md` позже обновлён в стеке; коммит не входит в PR #65 (137 файлов разницы) |
| PR #64 `feat/detector-backlog → integration/proof-merge-v4` | `774dd17` | **Archive (close)** | ветка `feat/detector-backlog` уже предок PR #65; base `integration` не ведёт в main; закрыть как superseded by #65 |

## PR #65 наравне с остальными ветками

- Голова `7159caf`, база `main` (`49633f8` — строгий предок, fast-forward, конфликтов нет).
- 273 коммита, 168 файлов, +46511/−537.
- Тесты: в чистом checkout до фикса — `1 failed, 1748 passed, 63 skipped` (`test_benchmark_configs_enable_pdf`); после переноса 4 фикстур в `tests/fixtures/benchmark_configs/` — целевой тест зелёный (11 passed).
- Отчёты `pqreadiness-out/`: в чистом checkout базы — 12 расхождений (24 vs 23 excluded); после фикса и пересборки в чистом клоне `scripts/check_reports.py` — exit 0 («8 файлов, 41 находок»), excluded 27.
- Замечание аудита: исправление B1 меняет путь в `tests/test_stage6_reporting.py:242`, но не ослабляет проверку — по-прежнему требуются 4 конфига и флаг `--pdf` в каждом; фикстуры теперь tracked.
- Замечание аудита: рабочее дерево `/vercel/sandbox/repo` содержит незакоммиченные исправления B1/B2 и посторонние правки (`pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) — при коммите брать только относящиеся к PR #65 файлы.

## Существующие блокеры

См. `BLOCKERS.md`: B1/B2 — исправлены локально, ожидают commit+push и CI; B3 (закрыть #64), B4 (устаревший `docs/MASTER_COMPLETION_AUDIT.md`), B5 (устаревшие refs), B6 (63 skipped без bwrap/toolchains), B7 (грязное рабочее дерево).
