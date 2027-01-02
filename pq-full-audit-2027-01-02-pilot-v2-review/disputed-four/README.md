# Четыре спорных изменения: base, current, diff, контрактный контекст

Экспорт выполнен 2027-01-02 ~15:13 UTC из `/vercel/sandbox/repo` (ветка
`feat/stage6-dependency-reporting`, HEAD `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`).
Репозиторий при экспорте только читался.

## Что считается base, а что current

| Файл | base | current | Изменения, попавшие в дифф |
|---|---|---|---|
| `tests/test_p1c_process_isolation.py` | `eb87228^` (`de18d5104d03459cb3fb23514890123022c5a9c4`) | рабочее дерево (= HEAD) | коммит `eb872281e4eca7ec68ea628663f68f941aae7d56` (2026-12-28 18:59:57 UTC), +120/−3 |
| `pqreadiness/harness.py` | `eb87228^` (`de18d5104d03459cb3fb23514890123022c5a9c4`) | рабочее дерево (= HEAD) | `eb87228` (+51/−9) и `2e0c22040d8a5072c3df4fcaffdf7e4fc1724adf` (2026-12-30 18:19:14 UTC, +6/−3, docstring `_execute_program` о `MAX_COMMAND_MEMORY_MB`) |
| `tests/test_git.py` | `eb87228^` | рабочее дерево (= HEAD) | `eb87228`, +116/−0 |
| `tests/test_llm.py` | `HEAD` (`ed4aad487fb517c11b514949a7ced900cdfc9312`) | рабочее дерево (незакоммиченные правки) | рабочее дерево, +20/−10 |

Для `tests/test_llm.py` коммит `ed4aad4` («LLM endpoint policy: loopback pinning,
fail-closed consent, redirect refusal», +81/−0) приложен отдельно как фоновый
контекст: он добавил сами тесты, а спорная правка assertions — это незакоммиченный
diff `HEAD -> рабочее дерево`.

## Файлы

- `base/` — версии до спорных правок (пути сохраняют структуру проекта).
- `current/` — версии из рабочего дерева на 2027-01-02 (в `current/tests/test_llm.py`
  входят незакоммиченные правки, они были в дереве до экспорта).
- `diffs/`:
  - `00_base_to_current_all_four.diff` — объединённый дифф base -> current;
  - `01_test_p1c_process_isolation_eb87228.patch` — `git diff eb87228^ eb87228`;
  - `02_harness_eb87228.patch`, `02b_harness_2e0c220.patch`,
    `02c_harness_eb87228_base_to_current.patch`;
  - `03_test_git_eb87228.patch`;
  - `04_test_llm_ed4aad4_background.patch` — коммит, добавивший тесты (фон);
  - `05_test_llm_HEAD_to_worktree.patch` — незакоммиченный diff assertions.
- `contract/`:
  - `docs_architecture-contract_HEAD.md` и `docs_architecture-contract_worktree.md`
    (+ `.diff`) — код `§2.7` про изоляцию P1-C, а также §2.4 про `source_commit()`;
    в рабочем дереве есть незакоммиченная правка §2.7 (вставка про `/proc/<relay>/fd`
    и `pidfd_getfd`, добавлена до этого экспорта);
  - `mlai_CONVENTIONS_HEAD.md` и `mlai_CONVENTIONS_worktree.md` (+ `.diff`) —
    конвенции проекта (в рабочем дереве есть незакоммиченные правки);
  - `README_HEAD.md`, `tests_conftest_HEAD.py` — общий контекст тестов
    (включая фикстуру `require_bwrap` для реальных bwrap-тестов);
  - `contract_excerpts.md` — выдержки с номерами строк: §2.4, §2.7, раздел README
    про LLM и строки про тесты/bwrap.
- `COMMITS.txt` — история коммитов по каждому из четырёх файлов и `--stat` для
  `eb87228`, `2e0c220`, `ed4aad4`.
- `repo-state-at-export.txt` — `HEAD`, `git status`, `git diff --stat` на момент
  экспорта (в рабочем дереве на тот момент: 3 изменённых файла — `.mlai/CONVENTIONS.md`,
  `docs/architecture-contract.md`, `tests/test_llm.py` — и 29 неотслеживаемых записей).

## Как читать

Скачайте каталог целиком и проверьте контрольные суммы из корневого
`SHA256SUMS.txt` (команда `sha256sum -c SHA256SUMS.txt` из корня пакета).
Патчи в `diffs/` применимы к base-версии соответствующего файла:
`git apply --check diffs/01_test_p1c_process_isolation_eb87228.patch` при
соответствующем base в рабочем дереве (либо просто сравните `base/` и `current/`).
