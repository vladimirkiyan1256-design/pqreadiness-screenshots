# Evidence: AI-audit 2026-12 (снимок 2026-12-31)

Сырые данные, на которых основаны `../AI_AUDIT_ECOSYSTEM_REVIEW.md` и `../AI_AUDIT_ARCHITECTURE_DECISIONS.md`.
Источник — GitHub REST API, снимок от 2026-12-31.

## Восстановление

Файлы этого каталога не были закоммичены до удаления: исходные копии лежали в рабочем дереве основного репозитория и были удалены 2026-12-31 в 19:29:54 UTC вместе со ссылками на них в документах. SHA-256 исходных файлов до удаления не сохранялись, поэтому побайтовое совпадение с удалёнными оригиналами не доказано. Файлы восстановлены 2026-12-31 из черновых источников в `/tmp/ai-audit` теми же детерминированными процедурами; размеры совпадают с листингом перед удалением (80 930 / 82 614 / 17 740 / 360 968 / 46 584 / 8 822 / 2 369 байт). Хеши восстановленных файлов — в `SHA256SUMS.txt`.

Повторная сборка из тех же источников даёт те же байты (проверено: хеши совпали с контрольной копией).

## Файлы

| Файл | Размер, байт | Содержимое | Как получено |
|---|---:|---|---|
| `catalog-2026-12-31.json` | 17 740 | 26 строк каталога: slug, описание, группа, лицензия (SPDX или `NOASSERTION`), звёзды, форки, даты создания/push, последний релиз; `Autumn-27/ARTEX` — запись с ошибкой 404 | `GET /repos/{owner}/{repo}`, `GET /releases/latest`; поля лицензии из ответа репозитория |
| `advisories-artex-2026-12-31.json` | 80 930 | 127 advisory ARTEX: ghsa_id, cve_id, severity, published_at, state, cvss, html_url, summary, vulnerabilities, credits (логины), число символов описания (`description_chars`) и `_class`; тела описаний не сохранялись | `GET /repos/BaaRai/ARTEX/security-advisories?per_page=100` + курсорная страница; классификация скриптом с ручными поправками; файл переписан (обогащён) в 19:24 UTC того же дня из полного экспорта `advisories-artex-full.json` с картой `_class` из `advisories-artex-classified.json`, credits сведены к логинам |
| `advisories-other-repos-2026-12-31.json` | 82 614 | 25 ключей (репозитории каталога): массивы advisory; ARTEX 127, langgraph 14, agent-framework 8, prowler 6, OpenHands 1, software-agent-sdk 2, Decepticon 1, остальные 0 | тот же endpoint по каждому репозиторию; из `advisories.json` оставлены ghsa_id, cve_id, severity, published_at, summary, html_url, vulnerabilities |
| `fork-triage-2026-12-31.json` | 8 822 | `total` (полные итоги уровня 1 и 2) и `per_repo` (25 репозиториев: fetched, forks_count, modified_gt_1h/24h, stars_gt0, stars_gt0_mod, pushed_30d_mod, archived, compared, ahead, behind, identical, diverged, err404) | `GET /repos/{owner}/{repo}/forks` постранично |
| `fork-compare-2026-12-31.json` | 360 968 | Результаты сравнения 744 форков: статус, ahead_by, behind_by, файлы (до 60), звёзды, даты; ошибки — `error` | `GET /repos/{upstream}/compare/{base}...{owner}:{branch}`; из `compare/*.json` оставлены перечисленные поля, `files[:60]` |
| `fork-compare-ahead-2026-12-31.json` | 46 584 | 138 форков с `ahead_by > 0`: repo, fork, stars, ahead, files, trunc, pushed, sec_hits (пути, совпавшие с ключевыми словами безопасности) | производная от `fork-compare-2026-12-31.json` (черновая копия `tier3_shortlist.json`) |
| `head-commits-2026-12-31.json` | 2 369 | 12 репозиториев: SHA, дата и сообщение последнего коммита ветки по умолчанию на 2026-12-31 | `GET /repos/{owner}/{repo}/commits?per_page=1` |
| `level3-compare-2026-12-31.json` | 1 541 518 | 60 форков (tier3 с непустым `sec_hits`): `status`, `ahead_by`, `behind_by`, `total_commits`, `commits` (до 250), `files` (до 300), `files_truncated`; 4 127 сохранённых строк коммитов, сумма `ahead_by` 12 841 | `GET /repos/{upstream}/compare/{base}...{owner}:{branch}`; производный файл, генератор не сохранён (см. `METHODS_NOTE.md`) |
| `level3-summary-2026-12-31.json` | 1 171 | Сводка по 60 форкам: `commit_rows` 4 127, `merges` 783, `nonmerge` 3 344, `dep_bumps` 284, `classified` 3 060 (семантика — ниже), 8 групп (1 306 коммитов), `unclassified` 1 754, `capped_250` (9 форков), `files_truncated` 22 | производная от `level3-compare-2026-12-31.json`; генератор не сохранён |
| `source-review-screening.json` | 49 490 | Массив из 40 записей `[категория, repo, sha10, метаданные]` (40 уникальных SHA, 18 форков): `sha`, `date`, `aname`, `msg`, `nfiles`, `adds`, `dels`, `missing_patch`, `n_missing`, `sig`, `files`, `sig_parts` | отбор кандидатов для source review отдельной командой 2026-12-31; правила отбора и пороги не сохранены |
| `source-review-diffs.json` | 455 671 | 14 записей с полным commit-объектом GitHub (`sha`, `node_id`, `commit`, `url`, `author`, `committer`, `parents`, `stats`, `files` с патчами) | GitHub REST API, отдельная команда 2026-12-31 20:50 UTC |
| `source-review-dedupe.json` | 143 | Итог дедупликации 40 кандидатов: `exact` 0, `near` пусто, одна пара `fileover` (`Architect8989/ARTEX-RHODAWKAI` `ac6032133e` / `f749f3a615`, 6 / 7 / 6) | производная от `source-review-screening.json`; пороги не сохранены |

## Производные evidence-файлы (уровень 3 и source review)

Пять файлов — `level3-compare-2026-12-31.json`, `level3-summary-2026-12-31.json`,
`source-review-screening.json`, `source-review-diffs.json`, `source-review-dedupe.json` —
скопированы без изменения байт из `/tmp/ai-audit` (файлы созданы 2026-12-31 19:59–20:51 UTC)
при документальной фиксации 2027-01-01. Это не реконструкция: SHA-256 скопированных файлов
совпадают с исходными файлами в `/tmp/ai-audit`, перечислены в `SHA256SUMS.txt`.
Исходные JSON не редактировались, в том числе поле `classified` в `level3-summary`;
происхождение правил, семантика полей и ограничения выборки описаны в `METHODS_NOTE.md`.

### Семантика поля `classified`

В `level3-summary-2026-12-31.json` значение `"classified": 3060` равно
`nonmerge - dep_bumps = 3344 - 284 = 3060`, то есть числу допустимых строк
(non-merge, не dependency bump), переданных в классификацию, а не числу строк
с присвоенной категорией. Сумма по восьми группам — 1 306 коммитов, `unclassified` — 1 754
(`3060 - 1306`). Поле сохранено как есть; при чтении 3 060 следует называть
«eligible non-merge/non-deps». Арифметика воспроизводится из самого файла.

### Ограничения выборки и снимки 8 714 / 8 806 unseen commits

- **8 714** — по сохранённому снимку 2026-12-31 (`level3-compare-2026-12-31.json`):
  у 60 форков сумма `ahead_by` = 12 841, сохранено 4 127 строк коммитов,
  unseen = 12 841 − 4 127 = 8 714. Все unseen приходятся на 9 форков с лимитом 250 строк:
  сумма их `ahead_by` 10 964, сохранено 2 250 строк, unseen = 10 964 − 2 250 = 8 714.
- **8 806** — по live-перепроверке 2027-01-01 02:37 UTC тех же 9 форков
  (`/tmp/stage6/capped_live.json`, в evidence не копировался): `ahead_now` суммарно 11 056,
  сохранено по-прежнему 2 250 строк, live unseen = 11 056 − 2 250 = 8 806.
- Разница 11 056 − 10 964 = 92 — прирост `mkilijanek/ARTEX` (`ahead` 2 219 по снимку →
  2 311 live); остальные 8 форков не изменились. Это два разных снимка: для отчёта
  корректно 8 714 на 2026-12-31 (нижняя граница из-за лимита 250 строк), а 8 806 —
  отдельная live-перепроверка 2027-01-01.

### PQC-выборка (исправленное описание)

Исправленное описание выборки PQC-проектов и критерий «новый» — в `METHODS_NOTE.md`, §7.
Ошибочная формулировка с `joemiller/pqaudit` существовала только в тексте отчёта Stage 6
(в переписке), в файлах репозитория её нет; в этом каталоге она заменена корректным описанием.
