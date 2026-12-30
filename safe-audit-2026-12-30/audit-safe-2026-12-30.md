# Аудит устаревшей криптографии: Safe (safe-smart-account, safe-wallet-web)

Дата: 2026-12-30. Инструмент: pqreadiness 0.1.0, rule pack 2026.12.2.
Профиль сканирования: `web3`.

## 1. Объекты и методика

| Репозиторий | URL | HEAD | Дата коммита |
|---|---|---|---|
| safe-smart-account | https://github.com/safe-global/safe-smart-account | `beb51a4d01841a86be61f92860ef646907a11045` | 2026-12-23 15:07:46 +0100 |
| safe-wallet-web | https://github.com/safe-global/safe-wallet-web | `a7854ad94e13883282395306a1e7d39df0c66a08` | 2026-12-30 14:28:12 +0100 |

Оба репозитория склонированы (`git clone --depth 1`) в `<tmp>/safe-audit/repos/`.

Команды сканирования:

```sh
.venv/bin/python -m pqreadiness scan <tmp>/safe-audit/repos/safe-smart-account --profile web3 --pdf --json --out <tmp>/safe-audit/out/safe-smart-account
.venv/bin/python -m pqreadiness scan <tmp>/safe-audit/repos/safe-wallet-web --profile web3 --pdf --json --out <tmp>/safe-audit/out/safe-wallet-web
```

Базы: снимок CVE — 478 539 записей; OSV, срез 2026-12-29 — 8 экосистем, 294 464 записи.
`project_commit` в обоих `scan.json` совпадает с HEAD репозиториев.

TLS-проба живых эндпоинтов `safe.global` и `app.safe.global` выполнена с машины Instabox
`<instabox-host>` (OpenSSL 3.5.7 + сырой TLS ClientHello на Python), потому что прямой доступ
к этим хостам из рабочего окружения заблокирован. Проверялись только два хоста.

## 2. Сводка

| Категория | safe-smart-account | safe-wallet-web |
|---|---|---|
| MD5 в коде | 0 | **1 (critical)** — `apps/mobile/src/utils/uuid.ts:14` |
| SHA-1 в коде | 0 | 0 |
| 3DES / DES-CBC | 0 | 0 |
| RC4 | 0 | 0 |
| TLS 1.0 / 1.1 в коде | 0 | 0 |
| Отключена проверка TLS-сертификата | 0 | **1 (high)** — `apps/mobile/scripts/getCertificates.js:20` |
| TLS 1.2 как minVersion | 0 | 1 (low, e2e-мок) — `apps/web/e2e/environment/infra/mocks/http.ts:121` |
| Устаревших находок в коде (`deprecated`) | 0 | 1 |
| Всего находок в коде | 22 (high 6, medium 16) | 29 (critical 1, high 6, medium 14, low 1, info 7) |
| Уязвимые версии зависимостей (строки OSV/NVD) | 60 строк / 18 пакетов, все dev | 7 строк / 5 пакетов + 1 unknown (runtime 3 пакета) |
| Оценка pqreadiness: риск сегодня / PQ-готовность | F 0.0 / D 53.2 | F 4.4 / B 71.1 |

Просканировано файлов: safe-smart-account — 85 (исключено 8, пропущено тестов 91);
safe-wallet-web — 5 609 (пропущено тестов 2 855). Тесты по умолчанию не сканируются.

Живые эндпоинты: **TLS 1.0/1.1 отклоняются, RC4/3DES/CBC-SHA1 не согласуются, сертификаты
подписаны sha256WithRSAEncryption, ключ RSA 2048.**

## 3. safe-smart-account

### 3.1. Устаревшая криптография в коде

`deprecated=0`: MD5, SHA-1, 3DES, RC4, TLS 1.0/1.1 в исходниках не найдены.
22 находки — это не устаревшие алгоритмы, а:

- 4 high `pq_risk/ecdsa` (`contracts/Safe.sol:358,361`, `certora/harnesses/SafeHarness.sol:32,34`);
- 1 medium `sol-ecrecover-malleable` (`contracts/Safe.sol:358`), 1 — в harness;
- 2 high `sol-unchecked-ecrecover` в `certora/harnesses/SafeHarness.sol:32,34`;
- 14 medium `hash-domain-separation` (Safe.sol, CompatibilityFallbackHandler.sol,
  SignatureVerifierMuxer.sol, LeanSphincsSignerFactory.sol, SafeMessageHash.sol,
  SafeProxyFactory.sol, local_verify.ts). Часть этих срабатываний — эвристика по `keccak256`,
  а не подтверждённая ошибка; требует ручного триажа.

В `package-lock.json` транзитивно присутствуют dev-библиотеки `md5.js@1.3.5` и `sha1@1.1.1`
(без совпадений с OSV/NVD), т.е. в сборочном тулчейне Hardhat есть legacy-хеши, но в
собственном коде контрактов они не используются.

Положительно: в репозитории есть постквантовый владелец `LeanSphincsSignerFactory` /
`LeanSphincsSigner` (`contracts/signers/`, описание в `docs/post_quantum.md`); ECDSA-путь
оставлен для совместимости и указан в отчёте как квантово-уязвимый.

### 3.2. Уязвимые зависимости (OSV/NVD)

Все 60 записей имеют `scope=dev` (сборочный/тестовый тулчейн, `package-lock.json`).
Сумма по severity: critical 2, high 22, medium 23, low 13.

| Пакет | Версия | Severity (записей) | Уязвимости (fixed) |
|---|---|---|---|
| @openzeppelin/contracts | 3.4.2 | high 1, medium 2 | CVE-2021-46320 → 4.4.1; CVE-2022-35915 → 4.7.2; CVE-2023-30541 → 4.8.3 |
| axios | 0.21.4 | high 10, medium 13, low 1 | 24 CVE, в т.ч. CVE-2025-27152 → 0.30.0, CVE-2026-44496 → 0.32.0, CVE-2026-67319 → 0.33.0 |
| axios | 1.21.1 | medium 1 | CVE-2026-144616 → 1.22.0 |
| bn.js | 4.11.6 | medium 1 | CVE-2026-2739 → 4.12.3 |
| cookie | 0.4.2 | low 1 | CVE-2024-47764 → 0.7.0 |
| cross-spawn | 7.0.6 | critical 1, high 2 | CVE-2026-137199 → 7.1.0; CVE-2026-137197 → 7.1.1; CVE-2026-137198 → 7.1.0 |
| diff | 7.0.0 | low 1 | CVE-2026-24001 → 8.0.3 |
| elliptic | 6.5.4 | critical 1, low 6 | GHSA-vjh7-7g9h-fjfh → 6.6.1; CVE-2024-42459, CVE-2024-42460, CVE-2024-42461 → 6.5.7; CVE-2024-48948 → 6.6.0; CVE-2024-48949 → 6.5.6; CVE-2025-14505 → нет исправленной версии |
| elliptic | 6.6.1 | low 1 | CVE-2025-14505 → нет исправленной версии |
| glob | 10.5.0 | medium 1 | CVE-2026-118773 → 13.0.7 |
| lodash | 4.17.21 | high 1, medium 1 | CVE-2026-4800 → 4.18.0; CVE-2025-13465 → 4.17.23 |
| minimatch | 9.0.9 | medium 2 | CVE-2026-118764 → 11.0.1; CVE-2026-140006 → 11.0.8 |
| minimatch | 11.0.9 | low 1 | CVE-2026-141514 → 11.0.10 |
| serialize-javascript | 6.0.2 | high 1, medium 1, low 1 | GHSA-5c6j-r48x-rmvq → 7.0.3; CVE-2026-34043 → 7.0.5; CVE-2026-115754 → 7.1.3 |
| tmp | 0.0.33 | high 1, low 1 | CVE-2026-44705 → 0.2.6; CVE-2025-54798 → 0.2.4 |
| ws | 7.4.6 | high 3 | CVE-2024-37890 → 7.5.10; CVE-2026-48779 → 7.5.11; CVE-2026-140009 → 7.5.14 |
| ws | 8.18.0 | high 2, medium 1 | CVE-2026-48779 → 8.21.0; CVE-2026-45736 → 8.20.1; CVE-2026-140009 → 8.23.0 |
| ws | 8.21.0 | high 1 | CVE-2026-140009 → 8.23.0 |

Приоритет для dev-тулчейна: `elliptic` (критическая GHSA-vjh7-7g9h-fjfh в крипто-библиотеке),
`cross-spawn` (critical), `axios 0.21.4`, `@openzeppelin/contracts 3.4.2`, `serialize-javascript`,
`ws`. Важно: это не runtime-зависимости развёрнутых контрактов, а цепочка сборки/тестов.

## 4. safe-wallet-web

### 4.1. Устаревшая криптография и TLS в коде

| Severity | Правило / алгоритм | Файл:строка | Контекст |
|---|---|---|---|
| critical | MD5 (`md5`) | `apps/mobile/src/utils/uuid.ts:14` | `crypto.createHash('md5').update(deviceId).digest('hex')`; детерминированное преобразование `deviceId` в UUID-подобную строку (биты версии 4/варианта выставляются вручную). Замена: SHA-256/SHA-3 с усечением либо нормальная генерация UUID. |
| high | TLS certificate verification disabled | `apps/mobile/scripts/getCertificates.js:20` | `rejectUnauthorized: false` в скрипте извлечения хешей сертификатов для SSL pinning; скрипт сетевой, MITM при его запуске может подменить извлекаемую цепочку. Заменить на проверку по системным/закреплённым корням. |
| low | TLS 1.2 (`tlsv1.2`) | `apps/web/e2e/environment/infra/mocks/http.ts:121` | `minVersion: 'TLSv1.2' as const` в e2e-моке, не production-код; рекомендация — TLS 1.3. |

Остальные 7 info-находок — SHA-256 (6) и SHA-512 (1): это не устаревшие алгоритмы.
SHA-1, 3DES, RC4, TLS 1.0/1.1 в исходниках и lockfile-зависимостях не найдены.
4 high-находки `pq_risk/ecdsa` относятся к `packages/utils/src/features/safenet-checks/utils/frost.ts`
(secp256k1), отдельно отмечен `secret-logged` в `apps/drain-safe/src/hooks/useTransferCost.ts:25`.

### 4.2. Уязвимые зависимости (OSV/NVD)

| Пакет | Версия | Scope | Severity | CVE (fixed) |
|---|---|---|---|---|
| axios | 1.20.0 | runtime | high 1, medium 1 | CVE-2026-139876 → 1.21.0; CVE-2026-144616 → 1.22.0 |
| papaparse | 5.3.2 | runtime | high 1 | CVE-2026-127056 → 5.7.1 |
| postcss | 8.5.18 | runtime | medium 1 | CVE-2026-69153 → 8.5.23 |
| @types/semver | 7.3.10 | dev | medium 1 | CVE-2022-25883 → нет fixed (только декларации типов) |
| webpack | 5.97.1 | dev | low 2 | CVE-2025-68157 → 5.104.0; CVE-2025-68458 → 5.104.1 |

`dependency_unknowns`: 1 запись — `@tanstack/history@1.162.5` (yarn.lock), `MAL-2026-3463`,
severity medium, reason: `introduced follows an unclosed introduced event`; не подтверждено
сканером, требует ручной проверки.

## 5. TLS-проба живых эндпоинтов (через Instabox <instabox-host>)

| Проверка | safe.global | app.safe.global |
|---|---|---|
| DNS / HTTP | 3.163.24.x, HTTP/2 200, `server: AmazonS3` | 3.163.24.x, HTTP/2 200, `server: AmazonS3` |
| `alt-svc` | `h3=":443"; ma=86400` | `h3=":443"; ma=86400` |
| HSTS | `max-age=63072000; includeSubDomains; preload` | то же |
| TLS 1.0 (ClientHello) | отклонён: fatal alert 70 `protocol_version` | отклонён: fatal alert 70 `protocol_version` |
| TLS 1.1 (ClientHello) | отклонён: fatal alert 70 `protocol_version` | отклонён: fatal alert 70 `protocol_version` |
| TLS 1.2 | принят: `ECDHE-RSA-AES128-GCM-SHA256` | принят: `ECDHE-RSA-AES128-GCM-SHA256` |
| TLS 1.3 / handshake по умолчанию | принят, TLSv1.3 | принят, TLSv1.3 |
| RC4-MD5 / RC4-SHA (только RC4) | ServerHello не получен, соединение закрыто | ServerHello не получен |
| DES-CBC3-SHA / ECDHE-RSA-DES-CBC3-SHA / DES-CBC-SHA (только 3DES/DES) | ServerHello не получен, соединение закрыто | ServerHello не получен |
| CBC-SHA1 (AES128-SHA, AES256-SHA, ECDHE-RSA-AES*-SHA) | ServerHello не получен, соединение закрыто | ServerHello не получен |
| TLS 1.2 modern GCM (ECDHE-RSA-AES128/256-GCM-SHA256/384) | принят, `c02f` | принят, `c02f` |
| Сертификат | leaf `CN=safe.global`, SAN: `safe.global`, `*.safe.global`, `gnosis-safe.com`, `*.gnosis-safe.com`, `gnosis-safe.io`, `*.gnosis-safe.io`; 2026-11-10 → 2027-05-27; issuer `Amazon RSA 2048 S23`; цепочка до `Starfield Services Root CA G2`; все подписи `sha256WithRSAEncryption`, ключи RSA 2048 | тот же leaf и цепочка |

Ограничение метода: OpenSSL 3.5.7 на Instabox без legacy provider не умеет предлагать
RC4/3DES, поэтому эти наборы проверялись сырым TLS 1.2 ClientHello; отказ означает отсутствие
ServerHello и закрытие соединения, а не выбор слабого шифра. Проверены только два хоста.

## 6. Ограничения

- Статический анализ без проверки достижимости и эксплуатируемости; оценки pqreadiness —
  эвристики, каждую находку с `hash-domain-separation` и `secret-dependent-branch` нужно
  триажить вручную.
- Тесты исключены по умолчанию (91 файл в safe-smart-account, 2 855 в safe-wallet-web);
  e2e-моки в safe-wallet-web при этом попали в скан.
- Уязвимости зависимостей — совпадение версий в lock/manifest с OSV/NVD; scope `dev`
  определён по lockfile; для safe-wallet-web одна запись `osv-unknown` не подтверждена.
- Живая TLS-проверка покрывает только `safe.global` и `app.safe.global`, не покрывает
  поддомены API и прочие сервисы Safe.

## 7. Рекомендации

1. safe-wallet-web: заменить MD5 в `apps/mobile/src/utils/uuid.ts` на SHA-256/SHA-3
   (или генерировать UUID без хеширования) — это единственная подтверждённая находка
   устаревшего алгоритма в собственном коде обоих репозиториев.
2. safe-wallet-web: убрать `rejectUnauthorized: false` из `apps/mobile/scripts/getCertificates.js`
   и проверять цепочку по явно закреплённым корням.
3. Обновить runtime-зависимости safe-wallet-web: `axios >= 1.22.0`, `papaparse >= 5.7.1`,
   `postcss >= 8.5.23`; dev: `webpack >= 5.104.1`.
4. safe-smart-account: обновить dev-тулчейн (`elliptic >= 6.6.1` с оговоркой про
   CVE-2025-14505 без фикса, `cross-spawn >= 7.1.1`, `serialize-javascript >= 7.1.3`,
   `ws 7.x >= 7.5.14` / `ws 8.x >= 8.23.0`, `axios 0.21.4` → актуальная ветка,
   `@openzeppelin/contracts >= 4.8.3`); перегенерировать `package-lock.json`.
5. TLS: оставить минимум TLS 1.2 (лучше TLS 1.3-only) и только AEAD-наборы; текущая
   конфигурация уже отклоняет TLS 1.0/1.1, RC4, 3DES и CBC-SHA1. HSTS preload включён.
6. Проверить вручную `@tanstack/history@1.162.5` (`MAL-2026-3463`) в yarn.lock.

## 8. Сырые артефакты

- `<tmp>/safe-audit/out/safe-smart-account/` и `<tmp>/safe-audit/out/safe-wallet-web/`:
  `scan.json`, `report.md`, `report.html`, `report.pdf`, `sarif.json`, `cbom.json`,
  `vex.json`, `snapshot.json` (в `target`/отчётах есть абсолютные пути `<tmp>/safe-audit/repos/...`).
- `<tmp>/safe-audit/tls-probe.txt`, `tls-probe2.txt`, `tls-probe4.txt` — выводы TLS-проб.
- `<tmp>/safe-audit/repos/` — клоны репозиториев.
