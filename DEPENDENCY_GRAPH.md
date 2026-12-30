# DEPENDENCY_GRAPH

Граф зависимостей веток, порядок Stage/Phase и пересечения изменений. Все факты получены из зеркала `<tmp>/pq-audit/mirror` (`git rev-list`, `git merge-base`, `git diff --numstat`).

## 1. Структура в одном взгляде

- `main` = `49633f8` — строгий предок `feat/stage6-dependency-reporting` (`7159caf`).
- Все 43 ветки стека (кроме `integration/proof-merge-v4`) — **одна линейная цепь**, каждый следующий HEAD — потомок предыдущего. Поэтому конфликтов слияния между ними нет: любой префикс стека вливается в `main` fast-forward'ом.
- `feat/stage6-dependency-reporting` = `feat/detector-backlog@774dd17` + 12 коммитов (`18eaaa5..7159caf`).
- `integration/proof-merge-v4@4a8ff4d` = merge-коммит PR #63 (`feat/detector-backlog@2e39ffd` → предыдущий `integration@b857e46`). Дерево `4a8ff4d` **побайтно равно** дереву `2e39ffd` (`git diff --stat 2e39ffd integration/proof-merge-v4` пуст).
- `integration/proof-merge-v4` не является предком `7159caf` только потому, что сам merge-коммит `4a8ff4d` в цепь не входит: `stage6..integration` = 1 коммит (`4a8ff4d`), `integration..stage6` = 20 коммитов (PR #64: 8 + PR #65: 12). Все остальные коммиты `integration` входят в `7159caf`.
- `docs/section1-inventory`, `docs/section2-architecture`, `docs/section3-detector-coverage` — отдельные ветки от `main` (по 1 коммиту, merge-base = `49633f8`), в стек и PR #65 не входят.

```mermaid
flowchart TD
  main["main 49633f8"] --> A["A. Detector backlog §2.2–§7.5<br/>feat/cross-module-graph … feat/llm-discovery<br/>PR #13–#35 (closed), 20 refs"]
  A --> B["B. Stages 1–6 + plan-v4<br/>feat/stage1-unified-finding … feat/stage6-research<br/>PR #36–#42"]
  B --> C["C. Phase 2–11 + fix/finding-id-consistency<br/>feat/phase2-fix-reliability … fix/finding-id-consistency<br/>PR #45–#55, #58"]
  C --> I["integration/proof-merge-v4 4a8ff4d<br/>merge-snapshot PR #36–#63<br/>(tree == 2e39ffd)"]
  C --> D["feat/detector-backlog 774dd17<br/>PR #56, #59–#63 merged to integration;<br/>8 commits = PR #64 (open)"]
  D --> E["feat/stage6-dependency-reporting 7159caf<br/>PR #65 (open, base main)<br/>+12 commits"]
  E -. "fast-forward, 0 conflicts" .-> main
  I -. "mergeable clean (PR #64)" .-> D
  main -. "independent, stale" .-> S["docs/section1..3 (#15–#17 closed)"]
```

## 2. Последовательность стека (main → PR #65)

Порядок — топологический (`git rev-list --reverse --topo-order main..7159caf`), формат: ветка — PR — суть.

| # | Ветка | PR | Суть |
|---:|---|---|---|
| 1 | `feat/cross-module-graph` | #14 | §7.2–7.4: граф, межмодульный поток данных, анализ последовательностей; +8 коммитов, 29 файлов |
| 2 | `feat/unified-finding-model` | #13 (closed), #14 (merged) | §2.2: merge-коммит `70bc39e` (родители `b32f40c`, `93e2b71`); PR #14 влил `feat/cross-module-graph` в эту ветку, собственных изменений 0 |
| 3 | `feat/aead-nonce-reuse` | #18 | §3.2-A: `aead-nonce-reuse` (P0) |
| 4 | `feat/ecdsa-nonce-security` | #19 | §3.2-B: `ecdsa-nonce-reuse`, `ecdsa-nonce-weak` (P0) |
| 5 | `feat/sigverify-bypass` | #20 | §3.2-C: `sigverify-result-ignored`, `sigverify-fail-open` (P0) |
| 6 | `feat/bls-validation` | #21 | §3.2-D: `bls-infinity-point`, `bls-empty-aggregate` (P0) |
| 7 | `feat/domain-separation` | #22 | §3.2-E: `hash-domain-separation`, `fiat-shamir-transcript-tag` (P1) |
| 8 | `feat/fs-statement` | #23 | §3.2-F: Fiat–Shamir без полного транскрипта |
| 9 | `feat/hkdf-info` | #24 | §3.2-G: HKDF без info/context |
| 10 | `feat/jwt-token-rules` | #25 | §3.2-H: JWT и путаница токенов (P1) |
| 11 | `feat/mac-verify-key` | #26 | §3.2-I: MAC/аутентификация чужим ключом (P1) |
| 12 | `feat/secret-logged` | #27 | §3.2-J: секреты в логах (P2) |
| 13 | `feat/secret-exception` | #28 | §3.2-J: секрет в тексте исключения (P2) |
| 14 | `docs/detector-backlog` | #29 | §3.3: backlog детекторов (`docs/detector-backlog.md`) |
| 15 | `feat/language-tiers` | #30 | §4.6: языковые уровни поддержки |
| 16 | `feat/ast-analysis` | #31 | §4.2: AST-фронтенды, алиасы Python |
| 17 | `feat/call-graph` | #32 | §4.3: граф вызовов Python |
| 18 | `feat/data-flow` | #33 | §4.4: taint-анализ Python |
| 19 | `feat/state-analysis` | #34 | §4.5: анализ состояний Python |
| 20 | `feat/llm-discovery` | #35 | §5: LLM Discovery Engine |
| 21 | `feat/stage1-unified-finding` | #36 | Этап 1: контракт Finding (§2.2), 13 коммитов, +5207/−143 |
| 22 | `feat/stage2-semantic-analysis` | #37 | Stage 2: Semantic Analysis в pipeline |
| 23 | `feat/stage3-llm-discovery` | #38 | Stage 3: LLM discovery за `--llm` |
| 24 | `feat/stage4-verification` | #39 | Stage 4: Verification Engine (§6) |
| 25 | `feat/stage5-xmodule` | #40 | Stage 5: cross-module fuzzing, property tests, attack paths (§7.6–7.10) |
| 26 | `feat/stage6-research` | #41 | Stage 6: Crypto Research Intelligence (§8), 4 коммита |
| 27 | `feat/plan-v4-gaps` | #42 | Integration Plan v4: закрытие пробелов (return-value, path-sensitive, runners, n_tokens, unsuppressed) |
| 28 | `docs/master-completion-audit` | #43 | Phase 0: мастер-аудит готовности (`docs/MASTER_COMPLETION_AUDIT.md`) |
| 29 | `test/integration-smoke` | #44 | end-to-end integration smoke test |
| 30 | `feat/phase2-fix-reliability` | #45 | Phase 2: deterministic outputs, VEX waiver semantics, BLS/BN254 tests |
| 31 | `feat/phase3-semantic-analysis` | #46 | Phase 3: Semantic Analysis gaps |
| 32 | `feat/phase4-cross-module` | #47 | Phase 4: cross-module discovery §8 |
| 33 | `feat/phase6-llm-discovery` | #48 | Phase 6: LLM Discovery (prompt versions, budgets, eval, review) |
| 34 | `feat/phase7-verification` | #49 | Phase 7: Verification Engine hardening (provenance, refusal without isolation) |
| 35 | `feat/phase8-research` | #50 | Phase 8: Research Intelligence (connectors, dedup, conflicts) |
| 36 | `feat/remediation-phase7-8` | #51 | Remediation Phase 7–8: trust integrity, research validation |
| 37 | `feat/phase9-correlation-risk` | #52 | Phase 9: correlation engine, risk model (§9–10) |
| 38 | `feat/phase10-reporting-v2` | #53 | Phase 10: Reporting V2, deep/verify/research CLI, config, benchmark |
| 39 | `feat/phase11-final-integration` | #54 | Phase 11: Final Integration Test |
| 40 | `docs/audit-actualization` | #55 | актуализация MASTER_COMPLETION_AUDIT после Phase 11 |
| 41 | `fix/finding-id-consistency` | #58 | Finding IDs: единая нумерация повторов в scan.json, вложенной записи и SARIF; +43 коммита/+6435/−376 |
| — | `integration/proof-merge-v4` | — | merge-снимок PR #36–#63; ветка-ответвление (см. §1) |
| 42 | `feat/detector-backlog` | #56, #59–#64 | 15 правил, §8.8 mapping, review fixes; +55 коммитов/+6374/−700 к `fix/finding-id-consistency` |
| 43 | `feat/stage6-dependency-reporting` | #65 | Stage 6 dependency reporting + supervisor trust-boundary hardening; +12 коммитов/+2420/−257 к `774dd17` |

**Пропуск в нумерации:** ветки/PR «Phase 5» в репозитории и PR-списке нет (после `feat/phase4-cross-module` сразу `feat/phase6-llm-discovery`).

## 3. Зависимости по PR (базы и merge-коммиты)

| PR | Ветка | Base | Статус | Merge / head |
|---:|---|---|---|---|
| #1–#5, #7 | `fix/final-remediation` | `main` | merged | `2d26abd, 7d5d29d, c5232fb, a0dd8c0, 4d7c9b5, 42af9f3` |
| #6 | `fix/corpus-nsa-verify` | `main` | merged | `c7e617d` |
| #8 | `fix/fail-on-new-info` | `main` | merged | `5bddb72` |
| #9 | `chore/reports-freshness-check` | `main` | merged | `166513f` |
| #10 | `feat/corpus-gost-sm` | `main` | merged | `046b5c0` |
| #11 | `feat/reports-integrity` | `main` | merged | `6091a48` |
| #12 | `feat/threat-model` | `main` | merged | `49633f8` (= `main`) |
| #13 | `feat/unified-finding-model` | `main` | closed unmerged | head `70bc39e` — предок PR #65 |
| #14 | `feat/cross-module-graph` | `feat/unified-finding-model` | merged | merge-коммит `70bc39e` (= tip `feat/unified-finding-model`) |
| #15–#17 | `docs/section1..3` | `main` | closed unmerged | не входят в стек; контент переписан в docs стека |
| #18–#35 | цепочка правил/анализа | предыдущая ветка цепочки | closed unmerged | head'ы — предки PR #65 |
| #36–#56, #58–#63 | стек Stage/Phase/backlog | `integration/proof-merge-v4` | merged | merge-коммиты в `integration`, head'ы — предки PR #65 |
| #57 | `docs/master-audit-refresh` (ref удалён) | `integration/proof-merge-v4` | closed unmerged | `dd79977` — не входит в PR #65 |
| #64 | `feat/detector-backlog` | `integration/proof-merge-v4` (`4a8ff4d`) | **open** | head `774dd17`, `mergeable: clean`, CI success |
| #65 | `feat/stage6-dependency-reporting` | `main` (`49633f8`) | **open** | head `7159caf`, `mergeable_state: unstable` (CI red) |

## 4. Конфликты и пересечения

- **Текстовых конфликтов нет:** merge-base `main` и `7159caf` = `49633f8` = `main`; `main..7159caf` = 273 коммита, `7159caf..main` = 0.
- **PR #64:** `git merge-base --is-ancestor integration/proof-merge-v4 feat/detector-backlog` = false (нет только merge-коммита), но 3-way merge чистый (`mergeable: clean`); результат merge #64 в `integration` по дереву совпадёт с `774dd17`.
- **PR #65 включает PR #64:** `774dd17` — предок `7159caf`; отдельное слияние #64 в `integration` не является обязательным для попадания его 8 коммитов в `main`, если сливается #65.
- **Файлы, менявшиеся чаще всего по инкрементам:** `pqreadiness/cli.py` (19 инкрементов), `tests/test_misuse.py` (16), `pqreadiness/detect/misuse.py` (15), `pqreadiness/registry.py` (15), `README.md` (13), `docs/MASTER_COMPLETION_AUDIT.md` (11), `pqreadiness/harness.py` (10), `pqreadiness/report.py` (9), `pqreadiness/xmodule/integration.py` (9), `pqreadiness/verification/engine.py` (8). Это зона повышенного внимания при ревью, но не конфликт: изменения последовательные, а не параллельные.
- **Общие 8 артефактов `pqreadiness-out/*`** пересобираются в большинстве инкрементов — при поэтапном слиянии каждый промежуточный PR будет менять отчёты; при одном PR #65 это один дифф.
- **Независимые ветки:** `docs/section1..3` — от `main` по 1 коммиту, с PR #65 не пересекаются; их файлы (`docs/component-inventory.md`, `docs/architecture-contract.md`, `docs/detector-coverage.md`) существуют и в `7159caf` в переработанном виде, но версии не совпадают (`git diff --quiet` → DIFF).

## 5. Порядок интеграции (зависимости)

Обязательный порядок, если интегрировать по частям: `main` → B (Stage 1–6) → C (Phase 2–11 + fix/finding-id) → D (`feat/detector-backlog`) → E (`feat/stage6-dependency-reporting`, PR #65). Ветка A уже целиком внутри B (PR #36 — первый потомок `feat/llm-discovery`), поэтому отдельный PR для A не обязателен; при желании A можно влить как `main ← feat/llm-discovery` (23 коммита, предок всего стека). `integration/proof-merge-v4` — вспомогательный снимок для QA; если он нужен как гейт, после PR #64 его дерево = `774dd17`, и он отстаёт от `7159caf` ровно на 12 коммитов PR #65.

## 6. Повторная проверка 2026-12-24

Топология перепроверена по зеркалу: все 55 refs/heads на remote совпадают с `<tmp>/pq-audit/mirror`; подтверждено `4a8ff4d^{tree}` == `2e39ffd^{tree}` (дерево `integration/proof-merge-v4` совпадает с коммитом `2e39ffd`, который входит в PR #65), `docs/section1..3` не являются предками `7159caf`, `dd79977` (PR #57) не входит в историю PR #65. Граф выше не изменился.

## 7. Граф шагов сценария B (2026-12-24)

Все 6 голов — строгие потомки `main` (`49633f8`) и предки друг друга (fast-forward цепочка):

```mermaid
graph LR
  M[main 49633f8] --> B1[B1 feat/stage1-unified-finding fc2fd2b<br/>36 коммитов, 52 файла]
  B1 --> B2[B2 feat/stage6-research 0e339c1<br/>21 коммит, 40 файлов]
  B2 --> B3[B3 feat/phase4-cross-module 379b48c<br/>49 коммитов, 69 файлов]
  B3 --> B4[B4 feat/phase11-final-integration 6b50ed1<br/>55 коммитов, 55 файлов]
  B4 --> B5[B5 feat/detector-backlog 774dd17<br/>100 коммитов, 89 файлов]
  B5 --> B6[B6 feat/stage6-dependency-reporting 7159caf<br/>12 коммитов, 32 файла]
  M -. archive .-> D[docs/section1..3]
  M -. archive .-> I[integration/proof-merge-v4 4a8ff4d<br/>tree = 2e39ffd in B6]
```

- 21 ветка впервые входит в B1, 5 — в B2, 6 — в B3, 7 — в B4, 3 — в B5, 1 (PR #65) — в B6; 7 уже в main; 4 — вне стека (Archive).
- Сумма срезов B1–B6: 36+21+49+55+100+12 = 273 коммита = ровно `main..7159caf`; объединение путей срезов = 168 файлов (совпадает с полным diff PR #65). Линейная сумма строк по срезам (48293/2319) больше итоговой (+46511/−537), потому что часть файлов правится в нескольких шагах.
- CI check-runs на GitHub: B1–B5 `scan` success; B6 (`7159caf`) — failure до исправлений B1/B2.
- Пересечения изменений между шагами отсутствуют по определению fast-forward: каждый следующий шаг содержит предыдущий. Внутри B1–B5 есть merge-коммиты (`feat/unified-finding-model`, `integration/proof-merge-v4`), но все они — предки своих голов, отдельных merge в main не требуют.
