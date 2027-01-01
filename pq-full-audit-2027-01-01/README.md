# PQ Full Audit — handover 2027-01-01

Подготовительные материалы кампании полного аудита всех форков (P0/P0.5: фиксация состояния, единый план, seed-реестр, preflight). Репозиторий pqreadiness при подготовке не менялся: `HEAD` источника — `d84d3dc5353162577ff93ffd6c8a4e0a5c6140b9`, ветка `feat/stage6-dependency-reporting`. Кампания P1–P9 не запускалась — запуск требует отдельного разрешения оператора (PLAN.md §7).

## Содержимое

| Файл | Что это |
|---|---|
| `PLAN.md` | Единый план кампании (границы, критерии 100% покрытия, порядок запуска P1–P9) |
| `SCHEMA.sql` | Схема реестра: 35 таблиц + views (`v_availability`, `v_commit_coverage`, `v_patch_coverage`, …) |
| `PREFLIGHT_REPORT.md` / `.json` | Preflight: PASS, 103 проверки, 0 провалено (offline, synthetic fixture) |
| `preflight/` | БД preflight, логи worker-прогонов (run1/run2 crash exit 137 → run3 resume exit 0) |
| `SEED_REGISTRY_SUMMARY.md`, `seed_registry_summary.json` | Сводка seed-реестра |
| `seed_registry.sqlite3` | Реестр: 69 662 репозитория, 71 257 occurrences, 57 механизмов |
| `seed_registry.jsonl` | Те же данные в JSONL |
| `CONTRACT_RISKS.md`, `REMAINING_LIMITATIONS.md` | Контракт/риски и оставшиеся ограничения |
| `build_seed_registry.py`, `load_seed_registry.py`, `build_inputs_manifest.py`, `preflight.py` | Скрипты подготовки (воспроизводимость) |
| `inputs/` | Замороженные входы: контрактные diff'ы W-1–W-4, снимки docs, план v1, ревью |
| `SHA256_INPUTS_2027-01-01.txt`, `SHA256_WORKTREE_2027-01-01.txt`, `STATE_2027-01-01.txt` | Манифесты SHA-256 и снимок состояния |
| `HANDOVER_2027-01-01.tar.gz` | Самодостаточный архив всего handover |

## Контрольные SHA-256

```
529785d855bcc6ba004e966b46e4b3f3f9351056bc51399e818ed1799010fe5d  HANDOVER_2027-01-01.tar.gz
4b55c492151fbfb6cd6240a6f54d031686c6fc9020ce5b64018fa083a34e42b7  seed_registry.sqlite3
f0558fb8b9b35fff955629a474132855d514214cd9929bdc59a217a3cc6a0c04  seed_registry.jsonl
566bc3474a950b1af11c28373f1662d039f7344b2b372f33e383b5b9914ba71d  PLAN.md
e0aeaadfa0968195647c31b7275ebc8f2568da768ca3a1a0ac1257eebee0c4f8  SCHEMA.sql
8cad8db269c69052005257eb0f1a61cecf3216be1edd76e72999e37256fb2e32  PREFLIGHT_REPORT.md
30fdcf38949f59811c58592c4c0e0d9950509c80ea1cfa3be9f9f16978e67949  PREFLIGHT_REPORT.json
f8b0621f2b63427c095e6de722673fe67b403ea6b1fa532c23dcee713b934981  CONTRACT_RISKS.md
5f1220f8cfe4e21096211e51ebf4c69ea6fe6e58d32f88f5c7d14c7b5e03c7c1  REMAINING_LIMITATIONS.md
5f968d75f7724cdcf0bcaedc16a4d544937692980dac5bb45cb16f08c741754c  SEED_REGISTRY_SUMMARY.md
```

## Статус

- W-1–W-4 (контрактные правки) проверены по diff'ам и текущему коду — закрыты.
- Реестр: 69 662 repos, дедупликация без дублей (`DISTINCT canonical_full_name` = 69 662), роли совпадают со сводкой.
- Preflight — механика schema/checkpoint/resume/дедупликации на синтетическом fixture; живой GitHub API и масштаб 69k не проверялись.
- N-3 — «Открыто (частично)», ведётся отдельно.
