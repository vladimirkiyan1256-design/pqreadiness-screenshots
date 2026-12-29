# Устранение пробелов аудита устаревшей криптографии (2026-12-29)

Цель: закрыть пробелы, найденные при диагностике аудита TLS 1.0/1.1, MD5, SHA-1,
3DES, RC4 и уязвимых версий библиотек (OSV/NVD), обновить данные и зафиксировать
изменения для будущего коммита, пуша и merge.

## План работ

1. Детекторы (статические):
   - C/OpenSSL EVP: `EVP_des_ede3_cbc`, `EVP_des_cbc`, `EVP_rc4` → 3DES/DES/RC4;
     `DES_ede3_cbc_encrypt` → 3DES, а не DES.
   - Go `des.NewTripleDESCipher` и JS `des-ede3-cbc` → 3DES, а не DES.
   - Node `minVersion`/`secureProtocol` (`TLSv1`, `TLSv1_1_method`) → TLS 1.0/1.1.
   - Конфиги: `openssl.cnf` (`MinProtocol`, `CipherString`, `CipherString = DEFAULT:RC4:3DES`),
     sshd `MACs` (все токены в строке, включая `hmac-sha1`), nginx `ssl_ciphers`
     (3DES + RC4 без ложного DES).
   - Проверить Python `cryptography.hazmat` `hashes.MD5/SHA1` и отразить поддержку
     в `benchmarks/dataset.json`.
2. Манифесты зависимостей:
   - POM: имя `groupId:artifactId`, чтобы совпадало с OSV Maven.
   - Новые lock-файлы: `package-lock.json`, `yarn.lock`, `poetry.lock`,
     `Pipfile.lock`, `go.sum`, `Gemfile.lock`, `composer.lock`, `packages.lock.json`.
   - `go.mod`: однострочный `require module vX.Y.Z`.
3. Live TLS-проба:
   - Перебор версий TLS 1.0/1.1/1.2/1.3 отдельными контекстами (без ложного
     «нет находок» из-за SECLEVEL/дефолтного минимума).
   - Опция отключения проверки сертификата для внутренних/self-signed сервисов.
4. Данные:
   - Обновить OSV-срез и NVD-снимок (`scripts/fetch_osv.py`, `scripts/fetch_nvd.py`).
   - Добавить в корпус недостающие NIST-документы, включая `nist-sp-800-131a-r2`
     (и актуальную ревизию), пересобрать `citations-v2.json.gz` и `stats-v2.json`.
5. Тесты и бенчмарк-корпус:
   - Расширить `tests/corpus` legacy-кейсами (3DES, RC4, TLS 1.0/1.1, конфиги,
     манифесты, безопасные контрпримеры), обновить ожидания и `benchmarks/`.
6. Проверки и фиксация:
   - Целевые и полный `pytest`, `compileall`, `git diff --check`.
   - Записать итог, список файлов и команды для коммита/пуша в этот файл.

## Область правок

- `pqreadiness/detect/patterns.py`, `config.py`, `tls.py`
- `pqreadiness/corpus.py` (алиас `tdea` для 3DES, канонические документы 3DES,
  приоритет цитаты с точным именем алгоритма)
- `pqreadiness/manifests.py`
- `pqreadiness/cli.py` (флаг TLS-пробы, аккуратно поверх незакоммиченных AUD-02/04)
- `tests/test_patterns_config.py`, `test_manifests.py`, `test_tls.py`, новые legacy-тесты
- `tests/corpus/**`, `benchmarks/dataset.json`, `benchmarks/report.*`
- `scripts/collect_crypto_corpus.py`, `data/crypto-corpus/*`
- `pqreadiness/data/osv/*`, `pqreadiness/data/cve-*.json.gz`
- `docs/legacy-audit-remediation-2026-12-29.md` (этот файл)

## Статус (выполнено 2026-12-29, рабочее дерево, без commit/push)

- [x] Детекторы: `patterns.py` (C EVP 3DES/DES/RC4, Go `NewTripleDESCipher`,
  JS/TS `minVersion`/`secureProtocol`), `config.py` (openssl.cnf/sshd/nginx,
  все токены строки, 3DES раньше DES), `python_ast.py` (`cryptography...hashes.MD5/SHA1`).
- [x] Манифесты: POM `groupId:artifactId`, 8 новых lock-парсеров, `go.mod`
  однострочный `require`, `go.sum` игнорируется при наличии `go.mod`.
- [x] TLS-проба: `probe_versions()` (TLS 1.0/1.1/1.2/1.3/SSLv3 отдельными
  контекстами, `SECLEVEL=0`, проверка сертификата по умолчанию),
  `probe_endpoints(..., verify=True)`, `cli.py --tls-no-verify` для `scan` и
  `baseline`; сертификат анализа одним наблюдением.
- [x] Данные:
  - OSV пересобран (`scripts/fetch_osv.py`, кэш `/tmp/osv-cache-2026-12-29`):
    8 экосистем, дата 2026-12-29 (npm 234921, PyPI 20781, Maven 8926, NuGet 6543,
    Packagist 7428, Go 7758, crates.io 2502, RubyGems 5605).
  - NVD: `cve-nvd-full.json.gz` собран `scripts/fetch_nvd.py --refresh`,
    generated 2026-12-29, count 478539, cves 454724, with_bounds 191622,
    with_text 55933, kev 1815, epss 420485.
  - Корпус: 1275 документов (было 1272), добавлены `nist-fips-140-2`,
    `nist-sp-800-131a-r3` (Initial Public Draft, 95914 симв.),
    `nist-sp-800-57-pt1-r6` (Initial Public Draft, 505305 симв.);
    `nist-sp-800-131a-r2` в корпусе был и остаётся (63480 симв.) — при
    диагностике искали id без `-r2`. Записи добавлены в
    `scripts/collect_crypto_corpus.py` (`NIST_FIXED`) и `index.csv`.
    PDF скачаны через instabox.sh (доступ к nvlpubs.nist.gov из воркспейса
    заблокирован), Docling-сборка и `--merge` выполнены локально из кэша.
    Пересобраны `citations-v2.json.gz` (12122 раздела, 1275 документов),
    `stats-v2.json`, `index.csv` (`retag_corpus.py`).
  - `nist-sp-800-67-r2` пересобран из оригинального PDF (PyMuPDF, 50010 симв.,
    27 разделов): Docling-разбор оставлял 2342 симв. без уведомления об отзыве
    01.01.2024; теперь текст содержит «NIST SP 800-67r2 is withdrawn in its
    entirety … TDEA is no longer an approved block cipher». В
    `pqreadiness/corpus.py` добавлен алиас `3des → tdea` и канонические
    документы 3DES (`nist-sp-800-67-r2`, `nist-sp-800-131a-r2`,
    `nist-ir-8547`); первая цитата 3DES — RFC 4772 (точное имя «3DES»), затем
    SP 800-131A r2 (TDEA), SP 800-57 pt3, SP 800-67 r2 (отзыв).
  - Все 24 doc id из `pqreadiness/corpus.py::RULES` присутствуют в корпусе.
  - Не существует (проверено HTTP на instabox, 404/отсутствуют):
    SP 800-52 Rev.3, SP 800-67 Rev.3; актуальные финальные: SP 800-52r2,
    SP 800-67r2, SP 800-131Ar2, SP 800-57pt1r5.
- [x] Тесты и бенчмарк:
  - `benchmarks/dataset.json`: `python/cryptography_weak.py` больше не
    `supported:false`, `dataset_version` = `pqreadiness-4`,
    `RULE_PACK_VERSION` = `2026.12.2`, `docs/architecture-contract.md` обновлён.
  - `benchmarks/report.{json,md}` пересобраны (`scripts/run_benchmark.py --write`);
    `pqreadiness/benchmark.py` всегда печатает раздел «Detector coverage gaps»
    (теперь `None`).
  - `tests/corpus/benchmark-expected.json`: добавлена находка
    `PQ-e4b576dad9e9e3f7` (MD5, cryptography_weak.py).
  - Новые фикстуры `tests/corpus/legacy-audit/` (nginx/openssl/Node/C/POM/
    package-lock) и `tests/corpus/legacy-audit-safe/`; тесты
    `tests/test_legacy_corpus.py`, `tests/test_legacy_detectors.py`.
  - `tests/test_tls.py`: +5 тестов (self-signed verify/no-verify, дедуп
    сертификата, недоступный endpoint, живой TLS 1.0 `openssl s_server`).
  - `tests/test_manifests.py`: +12 тестов (POM groupId, lock-файлы, go.sum).
  - `tests/test_ecosystems.py`: `ic-cdk`/`CVE-2024-7884` проверяет все
    затронутые версии (0.8.1, 0.10.0, 0.15.0) и точный объединённый диапазон
    (один общий диапазон после `ecosystems.prune_ranges`, а не `>= 2`), плюс
    синтетический тест слияния дублирующихся записей (диапазоны/алиасы/версии),
    `prune_ranges` и `normalize_ecosystem`.
- [x] Проверки:
  - `pytest tests/test_tls.py tests/test_agents.py` — 21 passed.
  - `pytest tests/test_deps.py tests/test_git_deps.py tests/test_snapshot.py
    tests/test_ecosystems.py tests/test_manifests.py` — 111 passed (до
    обновления test_ecosystems; после — `test_ecosystems.py` 41 passed).
  - `pytest tests/test_legacy_corpus.py` — 4 passed.
  - `pytest tests/test_corpus_citations.py tests/test_crypto_corpus.py
    tests/test_corpus.py tests/test_corpus_formulas.py
    tests/test_audit_corpus_text.py tests/test_corpus_incremental.py
    tests/test_retag_corpus.py` — 107 passed.
  - `pytest tests/test_ast_frontends.py tests/test_python_detection.py
    tests/test_detect.py tests/test_misuse.py tests/test_patterns_config.py
    tests/test_legacy_detectors.py tests/test_legacy_corpus.py
    tests/test_tls.py tests/test_manifests.py tests/test_cli_and_source.py
    tests/test_phase10_reporting.py tests/test_aud02_endpoint_policy.py
    tests/test_benchmark_dataset.py tests/test_golden_corpus.py
    tests/test_rulepack.py tests/test_binary.py tests/test_detector_backlog.py
    tests/test_deps.py tests/test_snapshot.py tests/test_agents.py` — 543 passed.
  - `python -m compileall -q pqreadiness tests scripts` — OK.
  - `python scripts/check_reports.py` — «отчёты соответствуют генератору:
    8 файлов, 41 находок» (проверяет только чистый detached worktree
    закоммиченного HEAD `d4899d3aadb9`; живое рабочее дерево не проверяется).
  - `git diff --check`: только CRLF-предупреждения на новых строках
    `data/crypto-corpus/index.csv` (файл целиком CRLF, пишется
    `retag_corpus.py`).
  - Полный `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q
    -p no:cacheprovider tests` — `2047 passed, 110 skipped in 255.70s`,
    exit 0 (на финальном дереве после пересборки `nist-sp-800-67-r2`,
    переиндексации цитат и правки приоритета цитат в `pqreadiness/corpus.py`).
  - Тот же прогон 18 ключевых файлов (корпус, зависимости, манифесты, TLS,
    legacy-детекторы, бенчмарк) — `334 passed in 41.91s`, exit 0.
  - Повтор на финальном коде после снятия skip в `tests/test_tls.py`:
    `tests/test_deps.py tests/test_ecosystems.py tests/test_snapshot.py
    tests/test_manifests.py tests/test_git_deps.py tests/test_patterns_config.py
    tests/test_legacy_detectors.py tests/test_legacy_corpus.py tests/test_tls.py
    tests/test_ast_frontends.py tests/test_corpus_citations.py
    tests/test_crypto_corpus.py tests/test_corpus.py tests/test_benchmark_dataset.py
    tests/test_golden_corpus.py tests/test_cli_and_source.py` — `310 passed
    in 40.67s`, exit 0.
  - E2E-скан фикстуры: `python -m pqreadiness.cli scan tests/corpus/legacy-audit
    --out /tmp/pqr-e2e --fail-on F` — exit 0, 12 активов (4 критично, 8 высоких),
    24 уязвимых версии зависимостей; первая цитата 3DES — RFC 4772, в топ-5
    цитат 3DES — SP 800-131A r2 и SP 800-67 r2 (отзыв).
  - Не проверено: запуск `pqreadiness scan` на внешних реальных репозиториях
    компаний; проверены только фикстуры и live TLS на localhost.

## Дополнительный проход (углублённая диагностика, 2026-12-29)

- [x] Зависимости:
  - `pqreadiness/ecosystems.py`: `ECOSYSTEM_ALIASES` + `normalize_ecosystem()`
    (pypi/crates.io/go/rubygems/packagist → pip/cargo/golang/gem/composer).
  - `pqreadiness/bankdata.py`: `match_versions` нормализует экосистему ссылки
    NVD и зависимости, иначе NVD-совпадения теряли pypi/rust/go/rubygems/php.
  - `pqreadiness/manifests.py`: `composer.json` парсится с `ecosystem="composer"`
    (раньше был npm → 0 advisories для `guzzlehttp/guzzle 6.5.0`, теперь 14).
  - `scripts/fetch_osv.py`: `merge_aliases` объединяет `ranges`/`versions`
    всех записей кластера, а дедупликация по id больше не выбрасывает
    последующие записи. Причина: после нормализации имён пакетов `ic-cdk`
    осталась только запись CVE с одним диапазоном, потерялись окна
    `0.9.x–0.15.x` у CVE-2024-7884. Срезы OSV пересобраны
    (`--cache /tmp/osv-cache-2026-12-29`); `ecosystems.prune_ranges`
    (вызывается и в `merge_aliases`, и при чтении) убирает дубли и диапазоны,
    покрытые более широким: у `ic-cdk` из 9 диапазонов остаётся 1 общий
    (8 окон + 0.16.0), `tests/test_ecosystems.py` проверяет все версии и
    его точный состав.
- [x] Конфиги (`pqreadiness/detect/config.py`):
  - отрицаемые токены (`!RC4`, `-TLSv1`) маскируются через `_enabled_text`
    перед протокольными/шифровыми/ssh-проверками — `ssl_ciphers 'HIGH:!RC4:!3DES'`
    больше не даёт находок, положительный токен в той же строке находится;
  - haproxy `ssl-min-ver`/`ssl-max-ver` и OpenSSL `MinProtocol`/`MaxProtocol`
    (`_PROTOCOL_KEYWORDS`);
  - sshd: `diffie-hellman-group-exchange-sha1` → DH, `ssh-rsa` → SHA-1,
    `ssh-dss` → DSA.
- [x] Детекторы:
  - `patterns.py`: C `SSLv3/TLSv1/TLSv1_1_*_method` и `*_VERSION`-константы;
    Rust `md5::*`/`sha1::*`, `des`/`Tdes*`, `rc4`; C# `MD5/SHA1/HMACSHA1`,
    `TripleDES`, `DES`, `RC2`, `SecurityProtocolType/SslProtocols`; PHP
    `hash('md5'|'sha1')`, `openssl_digest`, `openssl_encrypt`; Ruby
    `Digest::MD5/SHA1`, `OpenSSL::Cipher`; Swift `Insecure.MD5/SHA1`,
    `kCCAlgorithm3DES/DES/RC4`, `tls_protocol_version_TLSv10/TLSv11`, SSLv3.
  - `python_ast.py`: `hmac.new`/`hmac.digest` с md5/sha1, `ssl.PROTOCOL_TLS`
    (`tls-min-version-weak`) и `ssl.TLSVersion.TLSv1/TLSv1_1`.
  - `tls.py::_cipher_assets`: `AES_128/AES_256` (TLS 1.3 `TLS_AES_256_GCM_SHA384`),
    OpenSSL-короткие имена без «CBC» (`AES256-SHA`, `ECDHE-RSA-AES256-SHA`)
    дают AES-*-CBC и RSA/ECDH kex, `RC2`, убрано ложное DES для `NULL`/`EXPORT`;
    `NULL`-шифры дают критичный актив `null-cipher` («NULL cipher»), а
    анонимный DH/ECDH (`ADH-*`, `*_anon_*`, `AECDH-*`) — `DH`/`ECDH` без
    ложного `RSA`.
- [x] Корпус и цитаты:
  - `pqreadiness/corpus.py`: в `RISK`/`WEAKNESS` добавлены `retire/retirement/
    retiring/phasing out`; канон `nist-sp-800-131a-r3` для md5/sha1/3des/des/ecb;
    вес канонических документов 2.0 (было 0.8) — SHA-1 теперь отдаёт в топ-2
    NIST SP 800-131A r3 («retirement of SHA-1»), ECB топ-1 — r3 («retirement
    of ECB»).
  - `scripts/build_corpus_citations.py`: предложения больше не режутся после
    сокращений (`Sec.`, `No.`, `Fig.`, `e.g.` и т.д.) — цитата r3 про ECB
    содержит «(Sec. 2.2)» целиком.
  - `scripts/collect_crypto_corpus.py`: тема `des` учитывает `tdea`/`triple
    data encryption`; `retag_corpus.py` переразметил темы (`nist-sp-800-67-r2`
    получил `des`).
  - `data/crypto-corpus/corpus-v2.jsonl.gz`: у `nist-sp-800-67-r2` `sha256`
    был хешем PDF, а не текста — исправлен (единственное расхождение из 1275);
    `citations-v2.json.gz` пересобран.
- [x] Проверка датасета на потери (PDF → корпус, 4 новых NIST-документа +
  весь корпус):
  - `audit_corpus_text.py` — 0 новых испорченных блоков; `audit_corpus_formulas.py`
    — 0 новых битых формул.
  - Сравнение с исходными PDF (PyMuPDF): после исключения колонтитулов,
    номеров страниц, оглавления и различий переноса/дефисов потери слов нет;
    оставшиеся «пропуски» — артефакты токенизации (`sha512` vs `SHA-512`,
    `keyagreement` vs `key-agreement`, `224,7` — сноски в таблицах). Формулы
    сохранены: `X = ( 1 6 / 5 0 0 ) * Σ_{i=0}^{15} [f(i)]^2 - 5 0 0 0`
    (FIPS 140-2 §4.11.1) в LaTeX-блоке; в тексте цифры формулы разнесены
    пробелами (`5 0 0 0`) — поиск по «5000» её не находит.
  - Весь корпус: 1275 записей, gzip/JSON валиден, id уникальны, пустых `text`
    нет, `sha256` совпадает с текстом у всех; структурные блоки покрывают
    `text` (RFC — полностью; у NIST/NSA расхождения только в дефисах/заголовках;
    `list`/`table`/`formula` хранят данные в `items`/`rows`/`latex`, а не в
    `text`, но `text` их содержит). 2421 пустая секция (только заголовок) —
    у 67r2 это раздел «3. TRIPLE DATA ENCRYPTION ALGORITHM» без тела (в PDF
    текст начинается с 3.1) — не потеря.
  - Артефакты извлечения U+FFFD (167 символов в 8 документах) и управляющие
    символы (`rfc-2459` 45 × `\x08`, `nist-fips-197` 5 × `\x01`) исправлены
    по исходникам PDF/RFC: 11 новых записей в `data/crypto-corpus/text-fixes.json`
    (`rfc-2459` overstrike → «Table of Contents», `rfc-2875` кавычки/апостроф,
    `nist-fips-140-2` маркер ❑, `nist-fips-197` скобки и штрихи, `nist-sp-800-186`
    √ и символ Лежандра, `nist-fips-186-5` скобки/Якоби/НОД/границы X,
    `nist-sp-800-208` H(H(H(x))), `nist-sp-800-38c` errata 07-20-2007 (параметр B),
    `nist-sp-800-90b` биномиальные/floor-скобки, √ и надчеркивания X̄/σ̂/X̃).
    `_replace_tokens` в `scripts/build_crypto_corpus_v2.py` теперь заменяет и
    пункты списков (`list.items`); корпус (`corpus-v2` и `corpus-v2.rfc`),
    `stats-v2.json`, `index.csv`, `citations-v2.json.gz` пересобраны; повторный
    скан — 0 U+FFFD и 0 управляющих символов в обоих файлах (тест
    `test_corpus_has_no_replacement_or_control_chars`).
- [x] Тесты этого прохода: добавлены в `tests/test_patterns_config.py`,
  `tests/test_legacy_detectors.py`, `tests/test_manifests.py`,
  `tests/test_ecosystems.py`, `tests/test_tls.py`, `tests/test_corpus_citations.py`,
  `tests/test_crypto_corpus.py` (`test_corpus_has_no_replacement_or_control_chars`,
  `test_replace_fix_updates_list_items`); `tests/test_tls.py` — 11 passed;
  тематический набор (`test_patterns_config`, `test_legacy_detectors`,
  `test_manifests`, `test_ecosystems`, `test_corpus_citations`) — 158 passed;
  корпусные (`test_crypto_corpus`, `test_corpus_citations`, `test_retag_corpus`,
  `test_corpus`, `test_corpus_formulas`, `test_corpus_incremental`,
  `test_benchmark_dataset`, `test_legacy_corpus`, `test_audit_corpus_text`,
  `test_golden_corpus`) — 127 passed; E2E-скан `/tmp/legacy-diag` (src+deps) —
  exit 0, 95 активов, 128 CVE, composer.json `guzzlehttp/guzzle 6.5.0` —
  14 совпадений. Полный прогон `tests` на итоговом дереве: `2062 passed,
  110 skipped` (250.08s, exit 0); `compileall` — OK; `git diff --check`
  по изменённым файлам этой правки — чисто.

## Файлы, изменённые этой задачей (для коммита)

Исходники/скрипты/документация:
- `pqreadiness/detect/patterns.py`, `pqreadiness/detect/config.py`,
  `pqreadiness/detect/python_ast.py`, `pqreadiness/detect/tls.py`
- `pqreadiness/manifests.py`, `pqreadiness/cli.py` (только хунки TLS; в этом же
  файле лежат незакоммиченные правки AUD-02/04 — при раздельном коммите
  использовать `git add -p pqreadiness/cli.py`)
- `pqreadiness/corpus.py`, `pqreadiness/ecosystems.py`, `pqreadiness/bankdata.py`
- `pqreadiness/benchmark.py`, `pqreadiness/rulepack.py`
- `scripts/collect_crypto_corpus.py`, `scripts/build_corpus_citations.py`,
  `scripts/build_crypto_corpus_v2.py`, `scripts/fetch_osv.py`,
  `scripts/retag_corpus.py` (если есть изменения)
- `docs/architecture-contract.md`, `docs/legacy-audit-remediation-2026-12-29.md` (новый)
- `benchmarks/dataset.json`, `benchmarks/report.json`, `benchmarks/report.md`
- `data/crypto-corpus/corpus-v2.jsonl.gz`, `corpus-v2.rfc.jsonl.gz`,
  `citations-v2.json.gz`, `stats-v2.json`, `index.csv`, `text-fixes.json`
- `pqreadiness/data/cve-nvd-full.json.gz`, `pqreadiness/data/osv/*.json.gz` (8 файлов)

Тесты/фикстуры:
- `tests/test_patterns_config.py`, `tests/test_manifests.py`, `tests/test_tls.py`,
  `tests/test_benchmark_dataset.py`, `tests/test_ecosystems.py`,
  `tests/test_corpus_citations.py`, `tests/test_crypto_corpus.py`
- новые: `tests/test_legacy_detectors.py`, `tests/test_legacy_corpus.py`,
  `tests/corpus/benchmark-expected.json`, `tests/corpus/legacy-audit/*`,
  `tests/corpus/legacy-audit-safe/*`

Не входят в коммит этой задачи (незакоммиченные AUD-02/AUD-04):
`pqreadiness/agents/orchestrator.py`, `pqreadiness/agents/stages.py`,
`pqreadiness/finding.py`, `pqreadiness/identity.py`, `pqreadiness/llm/*.py`,
`pqreadiness/models.py`, `pqreadiness/redact.py`, `tests/test_finding_model.py`,
`tests/test_integration_smoke.py`, `tests/test_lexer_and_redact.py`,
`tests/test_llm.py`, `tests/test_llm_discovery.py`, `tests/test_phase6_llm.py`,
`tests/test_stage3_llm.py`, `tests/test_aud02_endpoint_policy.py` (untracked),
а также прочие untracked-файлы пользователя (`docs/AUDIT_BACKLOG.md`,
`SP1_*.md`, `benchmark/`, `docs/benchmark/` и т.п.).

## Команды для будущего коммита, пуша и merge

```bash
# 1. Проверить, что в индекс не попало лишнее (AUD-02/04 и untracked)
git status --short

# 2. Закоммитить изменения legacy-аудита (пример; при раздельном коммите
#    сначала git add -p pqreadiness/cli.py и взять только хунок --tls-no-verify)
git add \
  pqreadiness/detect/patterns.py pqreadiness/detect/config.py \
  pqreadiness/detect/python_ast.py pqreadiness/detect/tls.py \
  pqreadiness/manifests.py pqreadiness/cli.py pqreadiness/corpus.py \
  pqreadiness/ecosystems.py pqreadiness/bankdata.py \
  pqreadiness/benchmark.py pqreadiness/rulepack.py \
  scripts/collect_crypto_corpus.py scripts/build_corpus_citations.py \
  scripts/build_crypto_corpus_v2.py \
  scripts/fetch_osv.py scripts/retag_corpus.py \
  docs/architecture-contract.md \
  docs/legacy-audit-remediation-2026-12-29.md \
  benchmarks/dataset.json benchmarks/report.json benchmarks/report.md \
  data/crypto-corpus/corpus-v2.jsonl.gz data/crypto-corpus/corpus-v2.rfc.jsonl.gz \
  data/crypto-corpus/citations-v2.json.gz data/crypto-corpus/stats-v2.json \
  data/crypto-corpus/index.csv data/crypto-corpus/text-fixes.json \
  pqreadiness/data/cve-nvd-full.json.gz pqreadiness/data/osv/*.json.gz \
  tests/test_patterns_config.py tests/test_manifests.py tests/test_tls.py \
  tests/test_benchmark_dataset.py tests/test_ecosystems.py \
  tests/test_crypto_corpus.py \
  tests/test_legacy_detectors.py tests/test_legacy_corpus.py \
  tests/corpus/benchmark-expected.json tests/corpus/legacy-audit \
  tests/corpus/legacy-audit-safe

git commit -m "Close legacy crypto audit gaps and refresh OSV/NVD/NIST data"

# 3. Пуш и PR (ветка feat/stage6-dependency-reporting, origin = pqreadiness)
git push origin feat/stage6-dependency-reporting

# 4. Слияние с main (через PR после CI, либо локально)
gh pr create --fill --base main --head feat/stage6-dependency-reporting
# после зелёного CI:
gh pr merge --squash --delete-branch
```

Важно: коммит и пуш не выполнялись в этой задаче — только подготовлено
рабочее дерево и эта инструкция.
