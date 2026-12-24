# BRANCH_DECISIONS

Финальные решения по каждой ветке remote `https://github.com/vladimirkiyan1256-design/pqreadiness` (55 `refs/heads`, перепроверены `git ls-remote` 2026-12-24: совпадают с зеркалом `/tmp/pq-audit/mirror`). `main` = `49633f8`. Ничего не сливалось, не переписывалось и не удалялось; это решение и обоснование.

Значения: **Integrate** (слить в main), **Integrate after fixes** (слить после снятия блокеров), **Already included** (уже входит в main или в PR #65 — отдельный merge не нужен), **Partial cherry-pick** (перенести часть), **Reject** (отклонить), **Archive** (закрыть/архивировать ветку без merge).
Столбец «Шаг B» — в какой шаг сценария B (последовательные PR, см. `INTEGRATION_PLAN.md`) ветка входит впервые: 1=`fc2fd2b`, 2=`0e339c1`, 3=`379b48c`, 4=`6b50ed1`, 5=`774dd17`, 6=`7159caf`.

## Сводка

| Решение | Веток |
|---|---:|
| Integrate after fixes | 1 |
| Already included | 49 |
| Archive | 4 |
| **Всего** | **55** (включая main) |

| Шаг B | Веток |
|---|---:|
| в main | 7 |
| B1 | 21 |
| B2 | 5 |
| B3 | 6 |
| B4 | 7 |
| B5 | 3 |
| B6 | 1 |
| — | 4 |

Итог: **Integrate after fixes** — только PR #65; 49 веток **Already included** (7 уже в main, 42 — предки шагов/PR #65); **Reject/Partial cherry-pick** — 0; **Archive** — 4 refs (`docs/section1..3`, `integration/proof-merge-v4`); PR #57 — удалённый ref. Конфликтов нет ни у одной: все 50 интегрируемых голов — fast-forward от `main` или уже в `main`.

## Таблица решений по веткам

| # | Ветка | HEAD | PR | Шаг B | Решение | Обоснование |
|---:|---|---|---|---|---|---|
| 1 | `chore/reports-freshness-check` | `1c4f1f5` | #9 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 2 | `docs/audit-actualization` | `df215bc` | #55 | B5 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B5 (либо PR #65 целиком) |
| 3 | `docs/detector-backlog` | `8bd6415` | #29 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 4 | `docs/master-completion-audit` | `9bea648` | #43 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |
| 5 | `docs/section1-inventory` | `565f54c` | #15 | — | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 6 | `docs/section2-architecture` | `2ad42d1` | #16 | — | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 7 | `docs/section3-detector-coverage` | `e16aae2` | #17 | — | **Archive** | устаревшие docs (PR закрыт без merge); файлы переписаны в стеке; не предок PR #65 |
| 8 | `feat/aead-nonce-reuse` | `365581a` | #18 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 9 | `feat/ast-analysis` | `c86ab99` | #31 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 10 | `feat/bls-validation` | `afa724c` | #21 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 11 | `feat/call-graph` | `077a7e6` | #32 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 12 | `feat/corpus-gost-sm` | `54751ae` | #10 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 13 | `feat/cross-module-graph` | `93e2b71` | #14 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 14 | `feat/data-flow` | `2c06f80` | #33 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 15 | `feat/detector-backlog` | `774dd17` | #64, #63, #62, #61, #60, #59, #56 | B5 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B5 (либо PR #65 целиком) |
| 16 | `feat/domain-separation` | `8cd7d25` | #22 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 17 | `feat/ecdsa-nonce-security` | `402a7b6` | #19 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 18 | `feat/fs-statement` | `c1c87bd` | #23 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 19 | `feat/hkdf-info` | `7523fd9` | #24 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 20 | `feat/jwt-token-rules` | `edf3e44` | #25 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 21 | `feat/language-tiers` | `81db738` | #30 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 22 | `feat/llm-discovery` | `34225a7` | #35 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 23 | `feat/mac-verify-key` | `0c8fc29` | #26 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 24 | `feat/phase10-reporting-v2` | `daefdd6` | #53 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 25 | `feat/phase11-final-integration` | `6b50ed1` | #54 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 26 | `feat/phase2-fix-reliability` | `8fb5328` | #45 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |
| 27 | `feat/phase3-semantic-analysis` | `24144c4` | #46 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |
| 28 | `feat/phase4-cross-module` | `379b48c` | #47 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |
| 29 | `feat/phase6-llm-discovery` | `78bd7c8` | #48 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 30 | `feat/phase7-verification` | `f398e5e` | #49 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 31 | `feat/phase8-research` | `8b49855` | #50 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 32 | `feat/phase9-correlation-risk` | `17b1b11` | #52 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 33 | `feat/plan-v4-gaps` | `0df3d84` | #42 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |
| 34 | `feat/remediation-phase7-8` | `3746a7e` | #51 | B4 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B4 (либо PR #65 целиком) |
| 35 | `feat/reports-integrity` | `3973056` | #11 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 36 | `feat/secret-exception` | `bad064d` | #28 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 37 | `feat/secret-logged` | `69232c7` | #27 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 38 | `feat/sigverify-bypass` | `584c34a` | #20 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 39 | `feat/stage1-unified-finding` | `fc2fd2b` | #36 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 40 | `feat/stage2-semantic-analysis` | `0d973ae` | #37 | B2 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B2 (либо PR #65 целиком) |
| 41 | `feat/stage3-llm-discovery` | `13809ee` | #38 | B2 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B2 (либо PR #65 целиком) |
| 42 | `feat/stage4-verification` | `8c07df6` | #39 | B2 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B2 (либо PR #65 целиком) |
| 43 | `feat/stage5-xmodule` | `6a18197` | #40 | B2 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B2 (либо PR #65 целиком) |
| 44 | `feat/stage6-dependency-reporting` | `7159caf` | #65 | B6 | **Integrate after fixes** | PR #65 → main; 273 коммита, 168 файлов, +46511/−537; fast-forward от main. Блокеры B1/B2 (тест fixtures и отчёты 27) исправлены в рабочем дереве, не закоммичены; после commit+push и зелёного CI — merge |
| 45 | `feat/stage6-research` | `0e339c1` | #41 | B2 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B2 (либо PR #65 целиком) |
| 46 | `feat/state-analysis` | `9f131df` | #34 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 47 | `feat/threat-model` | `1edcf8f` | #12 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 48 | `feat/unified-finding-model` | `70bc39e` | #13 | B1 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B1 (либо PR #65 целиком) |
| 49 | `fix/corpus-nsa-verify` | `28334c8` | #6 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 50 | `fix/fail-on-new-info` | `030677f` | #8 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 51 | `fix/final-remediation` | `42af9f3` | #7, #5, #4, #3, #2, #1 | в main | **Already included** | уже в main (merged PR); 0 уникальных коммитов сверх main |
| 52 | `fix/finding-id-consistency` | `cae1b65` | #58 | B5 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B5 (либо PR #65 целиком) |
| 53 | `integration/proof-merge-v4` | `4a8ff4d` | — | — | **Archive** | QA-снимок; дерево == 2e39ffd (коммит в истории PR #65); merge создаст дубликат, в main не вливать |
| 54 | `main` | `49633f8` | — | base | **База** | default branch, целевая ветка интеграции |
| 55 | `test/integration-smoke` | `00ca7c8` | #44 | B3 | **Already included** | предок PR #65; входит в main автоматически при слиянии шага B3 (либо PR #65 целиком) |

## Ветки вне refs/heads

| Объект | HEAD | Решение | Обоснование |
|---|---|---|---|
| PR #57 `docs/master-audit-refresh` (ref удалён) | `dd79977` | **Archive** | закрыт без merge; файл `docs/MASTER_COMPLETION_AUDIT.md` позже обновлён в стеке; коммит не входит в PR #65 |
| PR #64 `feat/detector-backlog → integration/proof-merge-v4` | `774dd17` | **Archive (close)** | ветка `feat/detector-backlog` — шаг B5 (предок PR #65); base `integration` в main не ведёт; закрыть как superseded by #65 (или перенацелить на main в сценарии B) |

## PR #65 наравне с остальными ветками

- Голова `7159caf`, база `main` (`49633f8` — строгий предок, fast-forward, конфликтов нет). 273 коммита, 168 файлов, +46511/−537.
- В чистом checkout `7159caf`: `1 failed, 1748 passed, 63 skipped` (`test_benchmark_configs_enable_pdf`, блокер B1); `scripts/check_reports.py` — 12 расхождений 24 vs 23 (B2); CI run `51574967205` — `scan` failure.
- После локальных исправлений B1/B2 (рабочее дерево, не закоммичены): `tests/test_stage6_reporting.py` — 11 passed, exit 0; `check_reports.py` в чистом клоне `/tmp/regen` — exit 0, «8 файлов, 41 находок», excluded 27; полный pytest в чистом клоне `/tmp/regen` (7159caf + B1/B2, без посторонних правок) — 1749 passed, 63 skipped, exit 0; в `/vercel/sandbox/repo` — 1750 passed, 63 skipped, exit 0 (на один тест больше из-за незакоммиченной правки `tests/test_xmodule_graph.py`).
- Изменение теста (B1): путь к конфигам заменён с untracked `benchmark/bounty-2026-12/configs/` на tracked `tests/fixtures/benchmark_configs/`; 4 fixtures добавлены; контракт сохранён (`len(configs) == 4`, `--pdf` в `flags` и `command` каждого), проверки не удалены и не ослаблены.
- Посторонние незакоммиченные правки в рабочем дереве (`pqreadiness/xmodule/graph.py`, `tests/test_xmodule_graph.py`, `.mlai/CONVENTIONS.md`) в PR #65 не включать.
