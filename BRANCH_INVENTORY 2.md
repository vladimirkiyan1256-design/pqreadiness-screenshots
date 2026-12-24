# BRANCH_INVENTORY

- Дата аудита: 2026-12-24 (UTC), read-only, по remote `https://github.com/vladimirkiyan1256-design/pqreadiness`.
- `main` (default branch): `49633f8a879384337abcc40682b173998ece16b1`.
- `feat/stage6-dependency-reporting` (PR #65 head): `7159caf3be497365efe31ad2d9406fc38ad55dc9`.
- `integration/proof-merge-v4` (PR #64 base): `4a8ff4decdadb669e38b9c13dbd82fab88e4d25c`.
- Источник данных: зеркальный клон `git clone --mirror` в `/tmp/pq-audit/mirror`, GitHub REST API (`/pulls?state=all`), локальные прогоны в `/tmp/pq-audit/wt/*`. Рабочее дерево `/vercel/sandbox/repo` не изменялось.

## Сводка

| Класс | Веток | Что это |
|---|---:|---|
| `main` | 1 | базовая ветка |
| `merged-to-main` | 7 | PR #1–#12 уже в `main` (refs остались) |
| `stack-increments` | 42 | линейный стек после `main`; 273 коммита до PR #65, отдельные инкременты |
| `stack-merge-only` | 1 | `feat/unified-finding-model` — merge-коммит без собственных изменений |
| `integration-snapshot` | 1 | `integration/proof-merge-v4` — merge-снимок PR #36–#63, дерево совпадает с `2e39ffd` |
| `stale-doc-branch` | 3 | `docs/section1..3` — закрытые PR #15–#17, файлы позже переписаны в стеке |
| **Итого** | **55** | |

Всего PR по API: **65** — merged 40 (12 в `main` + 28 в `integration/proof-merge-v4`), closed unmerged 23 (#13, #15–#35, #57), open 2 (#64, #65).

## 1. Ветки, уже влитые в `main`

| Ветка | HEAD | Дата | Behind main | PR |
|---|---|---|---:|---|
| `chore/reports-freshness-check` | `1c4f1f5` | 2026-12-14 | 16 | #9 (merged 2026-12-14) |
| `feat/corpus-gost-sm` | `54751ae` | 2026-12-14 | 14 | #10 (merged 2026-12-14) |
| `feat/reports-integrity` | `3973056` | 2026-12-15 | 5 | #11 (merged 2026-12-15) |
| `feat/threat-model` | `1edcf8f` | 2026-12-15 | 1 | #12 (merged 2026-12-15) |
| `fix/corpus-nsa-verify` | `28334c8` | 2026-12-14 | 33 | #6 (merged 2026-12-14) |
| `fix/fail-on-new-info` | `030677f` | 2026-12-14 | 18 | #8 (merged 2026-12-14) |
| `fix/final-remediation` | `42af9f3` | 2026-12-14 | 19 | #1 (merged 2026-12-14), #2 (merged 2026-12-14), #3 (merged 2026-12-14), #4 (merged 2026-12-14), #5 (merged 2026-12-14), #7 (merged 2026-12-14) |

PR #2–#5, #7 шли из того же ref `fix/final-remediation` (force-push между PR); в `main` он сейчас указывает на `42af9f3` (PR #7). PR #12 (`feat/threat-model`) — merge-коммит `49633f8` = текущий `main`.

## 2. Линейный стек (main → PR #65)

Порядок — по позиции в `git rev-list --reverse --topo-order main..feat/stage6-dependency-reporting`. `Ahead main` — коммитов в ветке сверх `main`; `Инкремент` — коммиты/файлы (без `pqreadiness-out/`)/строки сверх ближайшей родительской ветки стека.

| # | Ветка | HEAD | Дата | Ahead main | Родитель | Инкремент (коммиты / файлы / + / −) | PR |
|---:|---|---|---|---:|---|---:|---|
| 1 | `feat/aead-nonce-reuse` | `365581a` | 2026-12-15 | 1 | `main` | 1 / 3 / +158 / −17 | #18 closed |
| 2 | `feat/ecdsa-nonce-security` | `402a7b6` | 2026-12-15 | 2 | `feat/aead-nonce-reuse` | 1 / 3 / +227 / −15 | #19 closed |
| 3 | `feat/sigverify-bypass` | `584c34a` | 2026-12-15 | 3 | `feat/ecdsa-nonce-security` | 1 / 3 / +232 / −15 | #20 closed |
| 4 | `feat/bls-validation` | `afa724c` | 2026-12-15 | 4 | `feat/sigverify-bypass` | 1 / 3 / +174 / −24 | #21 closed |
| 5 | `feat/domain-separation` | `8cd7d25` | 2026-12-15 | 5 | `feat/bls-validation` | 1 / 4 / +247 / −38 | #22 closed |
| 6 | `feat/fs-statement` | `c1c87bd` | 2026-12-15 | 6 | `feat/domain-separation` | 1 / 3 / +130 / −15 | #23 closed |
| 7 | `feat/hkdf-info` | `7523fd9` | 2026-12-15 | 7 | `feat/fs-statement` | 1 / 3 / +131 / −15 | #24 closed |
| 8 | `feat/jwt-token-rules` | `edf3e44` | 2026-12-15 | 8 | `feat/hkdf-info` | 1 / 3 / +146 / −15 | #25 closed |
| 9 | `feat/mac-verify-key` | `0c8fc29` | 2026-12-15 | 9 | `feat/jwt-token-rules` | 1 / 3 / +103 / −15 | #26 closed |
| 10 | `feat/secret-logged` | `69232c7` | 2026-12-15 | 10 | `feat/mac-verify-key` | 1 / 3 / +88 / −15 | #27 closed |
| 11 | `feat/secret-exception` | `bad064d` | 2026-12-15 | 11 | `feat/secret-logged` | 1 / 3 / +68 / −15 | #28 closed |
| 12 | `docs/detector-backlog` | `8bd6415` | 2026-12-15 | 12 | `feat/secret-exception` | 1 / 2 / +147 / −1 | #29 closed |
| 13 | `feat/language-tiers` | `81db738` | 2026-12-15 | 14 | `docs/detector-backlog` | 2 / 5 / +325 / −21 | #30 closed |
| 14 | `feat/ast-analysis` | `c86ab99` | 2026-12-15 | 16 | `feat/language-tiers` | 2 / 6 / +467 / −25 | #31 closed |
| 15 | `feat/call-graph` | `077a7e6` | 2026-12-15 | 18 | `feat/ast-analysis` | 2 / 5 / +562 / −24 | #32 closed |
| 16 | `feat/data-flow` | `2c06f80` | 2026-12-15 | 20 | `feat/call-graph` | 2 / 3 / +378 / −20 | #33 closed |
| 17 | `feat/state-analysis` | `9f131df` | 2026-12-15 | 22 | `feat/data-flow` | 2 / 3 / +361 / −20 | #34 closed |
| 18 | `feat/llm-discovery` | `34225a7` | 2026-12-15 | 23 | `feat/state-analysis` | 1 / 6 / +1696 / −45 | #35 closed |
| 19 | `feat/cross-module-graph` | `93e2b71` | 2026-12-15 | 8 | `main` | 8 / 21 / +3958 / −58 | #14 closed(merged) |
| 20 | `feat/unified-finding-model` | `70bc39e` | 2026-12-15 | 9 | `feat/cross-module-graph` | 0 / 0 / +0 / −0 (merge-коммит) | #13 closed |
| 21 | `feat/stage1-unified-finding` | `fc2fd2b` | 2026-12-16 | 36 | `feat/llm-discovery` | 13 / 22 / +5207 / −143 | #36 closed(merged) |
| 22 | `feat/stage2-semantic-analysis` | `0d973ae` | 2026-12-16 | 41 | `feat/stage1-unified-finding` | 5 / 9 / +1189 / −98 | #37 closed(merged) |
| 23 | `feat/stage3-llm-discovery` | `13809ee` | 2026-12-16 | 46 | `feat/stage2-semantic-analysis` | 5 / 8 / +660 / −251 | #38 closed(merged) |
| 24 | `feat/stage4-verification` | `8c07df6` | 2026-12-16 | 49 | `feat/stage3-llm-discovery` | 3 / 6 / +618 / −23 | #39 closed(merged) |
| 25 | `feat/stage5-xmodule` | `6a18197` | 2026-12-16 | 53 | `feat/stage4-verification` | 4 / 7 / +1676 / −42 | #40 closed(merged) |
| 26 | `feat/stage6-research` | `0e339c1` | 2026-12-16 | 57 | `feat/stage5-xmodule` | 4 / 7 / +826 / −46 | #41 closed(merged) |
| 27 | `feat/plan-v4-gaps` | `0df3d84` | 2026-12-16 | 64 | `feat/stage6-research` | 7 / 9 / +406 / −72 | #42 closed(merged) |
| 28 | `docs/master-completion-audit` | `9bea648` | 2026-12-16 | 69 | `feat/plan-v4-gaps` | 5 / 5 / +487 / −0 | #43 closed(merged) |
| 29 | `test/integration-smoke` | `00ca7c8` | 2026-12-16 | 75 | `docs/master-completion-audit` | 6 / 6 / +458 / −19 | #44 closed(merged) |
| 30 | `feat/phase2-fix-reliability` | `8fb5328` | 2026-12-17 | 84 | `test/integration-smoke` | 9 / 16 / +972 / −169 | #45 closed(merged) |
| 31 | `feat/phase3-semantic-analysis` | `24144c4` | 2026-12-17 | 94 | `feat/phase2-fix-reliability` | 10 / 18 / +1210 / −159 | #46 closed(merged) |
| 32 | `feat/phase4-cross-module` | `379b48c` | 2026-12-17 | 106 | `feat/phase3-semantic-analysis` | 12 / 15 / +2180 / −284 | #47 closed(merged) |
| 33 | `feat/phase6-llm-discovery` | `78bd7c8` | 2026-12-17 | 110 | `feat/phase4-cross-module` | 4 / 13 / +2005 / −81 | #48 closed(merged) |
| 34 | `feat/phase7-verification` | `f398e5e` | 2026-12-17 | 114 | `feat/phase6-llm-discovery` | 4 / 8 / +530 / −68 | #49 closed(merged) |
| 35 | `feat/phase8-research` | `8b49855` | 2026-12-18 | 129 | `feat/phase7-verification` | 15 / 24 / +1836 / −230 | #50 closed(merged) |
| 36 | `feat/remediation-phase7-8` | `3746a7e` | 2026-12-18 | 141 | `feat/phase8-research` | 12 / 13 / +3289 / −244 | #51 closed(merged) |
| 37 | `feat/phase9-correlation-risk` | `17b1b11` | 2026-12-18 | 151 | `feat/remediation-phase7-8` | 10 / 5 / +1198 / −61 | #52 closed(merged) |
| 38 | `feat/phase10-reporting-v2` | `daefdd6` | 2026-12-18 | 156 | `feat/phase9-correlation-risk` | 5 / 9 / +3437 / −66 | #53 closed(merged) |
| 39 | `feat/phase11-final-integration` | `6b50ed1` | 2026-12-18 | 161 | `feat/phase10-reporting-v2` | 5 / 7 / +706 / −45 | #54 closed(merged) |
| 40 | `docs/audit-actualization` | `df215bc` | 2026-12-18 | 163 | `feat/phase11-final-integration` | 2 / 2 / +19 / −15 | #55 closed(merged) |
| 41 | `fix/finding-id-consistency` | `cae1b65` | 2026-12-20 | 206 | `docs/audit-actualization` | 43 / 30 / +6435 / −376 | #58 closed(merged) |
| 42 | `feat/detector-backlog` | `774dd17` | 2026-12-23 | 261 | `fix/finding-id-consistency` | 55 / 68 / +6374 / −700 | #56 closed(merged), #59 closed(merged), #60 closed(merged), #61 closed(merged), #62 closed(merged), #63 closed(merged), #64 open |
| 43 | `feat/stage6-dependency-reporting` | `7159caf` | 2026-12-24 | 273 | `feat/detector-backlog` | 12 / 24 / +2420 / −257 | #65 open |

Примечания к стеку:
- `feat/detector-backlog` (`774dd17`, PR #64) — текущий tip ветки; PR #63 был смержен в `integration/proof-merge-v4` при предыдущем tip `2e39ffd`, после чего ветка получила ещё 8 коммитов (`76cd44c..774dd17`).
- `integration/proof-merge-v4` (`4a8ff4d`) — merge-коммит PR #63 (`2e39ffd` → `b857e46`); его дерево побайтно совпадает с `2e39ffd` (`git diff --stat 2e39ffd integration/proof-merge-v4` пуст). В `git merge-base --is-ancestor integration/proof-merge-v4 feat/stage6-dependency-reporting` — false: не хватает только самого merge-коммита; все остальные коммиты `integration` входят в PR #65.
- `feat/stage6-dependency-reporting` = `774dd17` + 12 коммитов (`18eaaa5..7159caf`).

## 3. Ветки вне main и вне PR #65

| Ветка / ref | HEAD | Дата | PR | Статус | Комментарий |
|---|---|---|---|---|---|
| `docs/section1-inventory` | `565f54c` | 2026-12-15 | #15 (closed unmerged) | stale | 1 коммит от `main`; файл позже переработан в стеке, в PR #65 не входит |
| `docs/section2-architecture` | `2ad42d1` | 2026-12-15 | #16 (closed unmerged) | stale | 1 коммит от `main`; файл позже переработан в стеке, в PR #65 не входит |
| `docs/section3-detector-coverage` | `e16aae2` | 2026-12-15 | #17 (closed unmerged) | stale | 1 коммит от `main`; файл позже переработан в стеке, в PR #65 не входит |
| `docs/master-audit-refresh` (ref удалён) | `dd79977` | 2026-12-21 | #57 (closed unmerged) | deleted | PR закрыт, ref на remote отсутствует; `docs/MASTER_COMPLETION_AUDIT.md` позже обновлён в #55/#54 и др. |

## 4. Карта PR

- **main (merged, 12):** #1–#12. Ветки-источники: `fix/final-remediation` (#1–#5, #7), `fix/corpus-nsa-verify` (#6), `fix/fail-on-new-info` (#8), `chore/reports-freshness-check` (#9), `feat/corpus-gost-sm` (#10), `feat/reports-integrity` (#11), `feat/threat-model` (#12).
- **integration/proof-merge-v4 (merged, 28):** #14, #36–#56, #58–#63.
- **closed unmerged (23):** #13 (`feat/unified-finding-model`), #15–#17 (`docs/section1..3`), #18–#35 (правила §3.2, §4.2–4.6, §5, §7.2–7.5), #57 (`docs/master-audit-refresh`). Все, кроме #15–#17 и #57, являются коммитами-предками PR #65.
- **open (2):** #64 → `integration/proof-merge-v4`, #65 → `main`.

## 5. Повторная проверка 2026-12-24

`git ls-remote origin` (55 `refs/heads` + `refs/pull`) сверен с зеркалом `/tmp/pq-audit/mirror`: расхождений нет, `main` = `49633f8`, голова PR #65 = `7159caf`. Все SHA, даты и счётчики выше актуальны. Решения по веткам — в `BRANCH_DECISIONS.md`, порядок интеграции — в `MAIN_INTEGRATION_CHECKLIST.md`.
