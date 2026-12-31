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
