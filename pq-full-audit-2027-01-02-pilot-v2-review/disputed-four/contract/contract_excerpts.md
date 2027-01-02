# Контрактные выдержки (на 2027-01-02, основной репозиторий)

## docs/architecture-contract.md, §2.4 (строки 72-98) — паспорт ревизии и source_commit()
## 2.4. Паспорт ревизии и `source_commit()`

Ревизия, которую описывает отчёт, берётся из `git.source_commit()`:

* манифест скана (`cli._manifest_target` → `scan.json.manifest.project_commit`,
  SARIF, CBOM);
* паспорт отчёта (`report._project_commit`: первые 12 символов и дата в
  `report.md`/`report.html`/PDF).

`source_commit()` возвращает последний коммит, который менял что-либо, кроме
отчётных артефактов: исключены `pqreadiness-out/`, `benchmarks/report.json`
и `benchmarks/report.md`. Коммит, который только пересобирает эти артефакты,
не меняет описываемую ревизию, поэтому паспорт остаётся на исходном
коммите; изменение кода, правил, тестов, датасета, документации или
`benchmarks/dataset.json` сдвигает `source_commit()`. `head_commit()` —
фактический HEAD — для паспорта не используется. Покрыто
`tests/test_git.py::test_head_and_history_report` и тестом манифеста в
`tests/test_phase10_reporting.py`.

`scripts/check_reports.py` сверяет закоммиченные 8 артефактов с генератором,
включая `project_commit`: полный SHA в `scan.json`/SARIF/CBOM и 12-символьная
форма в отчётах приводятся к одному виду и сравниваются между форматами и с
`source_commit()`, поэтому устаревший паспорт ловится
(`tests/test_check_reports.py::test_stale_commit_in_committed_json_is_reported`,
`test_commit_sha_is_cross_checked_between_formats`,
`test_full_and_short_commit_are_the_same_snapshot`).


## docs/architecture-contract.md, §2.7 (строки 232-305) — граница изоляции P1-C
## 2.7. Граница изоляции P1-C: build phase и run phase

Trusted-компоненты (`_SUPERVISOR`, `_LAUNCHER` и relay из
`pqreadiness/harness.py`) пишутся хостом в отдельный временный каталог
`pqreadiness-trusted-*` и монтируются в sandbox только для чтения в
`/run/pqr-trusted` (`TRUSTED_MOUNT`). В `workdir` остаётся только
untrusted-цель. Один и тот же механизм используется для probe
(`_execute_probe`) и для run-phase сгенерированной программы
(`_execute_program`, фаза не `build`):

* probe запускается как `TRUSTED_SUPERVISOR --pqr-confined-relay`, который
  запускает `TRUSTED_LAUNCHER` с `--pqr-relay --pqr-confine`; run-phase
  программы запускает `TRUSTED_LAUNCHER` с теми же двумя флагами;
* worker получает seccomp-фильтр с USER_NOTIF на `execve`: relay разрешает
  ровно один `CONTINUE` для начального `execve` цели, после чего переходит в
  deny-all для всех последующих `execve`/`execveat`; `fork`/`vfork`/`clone`
  без `CLONE_THREAD` и `execveat` запрещены фильтром;
* `PATH` и manifest разрешения (`_program_path`, `_confined_manifest`)
  строятся только из read-only корней; `workdir` и хостовые каталоги вне
  `ro_roots` (например `/home/runner/.cargo/bin`) в разрешение не попадают;
* bwrap всегда передаёт `--unshare-user --cap-drop ALL` (`SANDBOX_IDENTITY_OPTIONS`)
  перед `--unshare-net --unshare-pid --unshare-ipc --unshare-uts`, скрывает
  `/tmp` за `--tmpfs /tmp`, монтирует read-only корни (`--ro-bind`) и
  `workdir` для записи (`--bind`); при отсутствии bwrap или доступов
  `available()` возвращает false, и выполнение не начинается;
* инвариант идентичности в sandbox: внутри нет capabilities
  (`CapInh/CapPrm/CapEff/CapBnd/CapAmb` равны нулю, `NoNewPrivs=1`), root
  сохраняет uid 0 (`uid_map 0 0 1`), non-root сохраняет uid 1000, что
  эффективно задаёт соответствие inside 1000 ↔ host 1000; host root (0) не
  отображён и виден внутри как 65534. Значения `uid_map` относятся к
  user namespace читателя: при `--dev /dev` bwrap 0.12.0 создаёт
  промежуточный userns, поэтому non-root читает изнутри sandbox
  `1000 0 1` (второе поле относительно родительского userns), а из
  начального namespace тот же процесс показывает `1000 1000 1`;
  `--uid/--gid` не используются, поэтому права владельца `workdir` и
  trusted-каталога не меняются.

Защита файловых дескрипторов доверенного relay. Защищаемый актив — сами
дескрипторы relay, в особенности seccomp USER_NOTIF listener, а не номера
этих дескрипторов. Untrusted probe не должен иметь возможности получить цель
чужого FD, открыть соответствующий ресурс или получить дубликат
дескриптора. Доступ к `/proc/<relay>/fd/<n>` для чтения цели или открытия FD
должен блокироваться проверками доступа к процессу; получение FD через
`pidfd_getfd` также должно быть запрещено. Для root внутри user namespace
допускается перечисление имён `/proc/<relay>/fd`: совпадение UID 0 с
владельцем каталога может разрешать `readdir`, но само по себе не
предоставляет доступ к целям или дескрипторам. Запрет перечисления имён не
является частью этого security-контракта. Проверяющие тесты:
`tests/test_p1c_real_bwrap.py::test_real_bwrap_target_cannot_open_relay_proc_fds`,
`tests/test_p1c_real_bwrap.py::test_real_bwrap_target_pidfd_getfd_denied`.

### Build phase: отдельная threat model

Фаза `build` в `_execute_program` намеренно **не** использует seccomp
USER_NOTIF и запрет `execve`: компиляторам и сборочным инструментам нужны
`fork`/`exec`. Для неё действуют только:

* bwrap с теми же read-only bind-корнями, `--unshare-user --cap-drop ALL`,
  `--unshare-net --unshare-pid --unshare-ipc --unshare-uts`, скрытым `/tmp`,
  `workdir` для записи и `--ro-bind` trusted-каталога в
  `/run/pqr-trusted` (trusted-компоненты не лежат в `workdir`);
* ограничения времени, памяти, числа процессов и размера вывода, очистка
  окружения (`_program_env`) и удаление `workdir`/trusted-каталога после
  шага.

Гарантии program-run isolation (single-use `CONTINUE`, deny-all `execve`,
single-threaded target) на build phase **не распространяются**. Артефакты
сборки считаются untrusted-входом для отдельного run phase, который
запускается заново через confined relay и проверяет их уже под полной
изоляцией. Тесты границы:
`tests/test_p1c_real_bwrap.py::test_real_bwrap_build_boundary_allows_fork_and_run_stays_confined`,
`tests/test_p1c_real_bwrap.py::test_real_bwrap_probe_trusted_mount_immutability_and_fds`,
`tests/test_p1c_real_bwrap.py::test_real_bwrap_program_run_trusted_mount_immutability_and_exec`;
source-level контракт —

## README.md, раздел «Объяснения и LLM» (строки 338-362)
```

Повторный импорт тех же записей рёбер не дублирует. Запись датасета — это `CVE-… --reported_by--> вендор`, `CVE-… --affects--> продукт` и `CVE-… --has_topic--> MD5`; находка скана получает такую же связь с темой, поэтому `--vendors` можно сузить до того, что реально открыто у клиента (`--target`), и не выдумывать вердикт по требованиям.

## Объяснения и LLM

`explanations.md` и `explanations.json` пишутся всегда: по умолчанию это детерминированные объяснения из реестра (почему алгоритм опасен, на что менять, какой вызов в коде заменить) — источник `rule`, без сети.

С ключом модель подключается сама:

```bash
export PQREADINESS_LLM_API_KEY=...      # ключ, формат OpenAI chat-completions
export PQREADINESS_LLM_BASE_URL=...     # по умолчанию api.openai.com/v1
export PQREADINESS_LLM_MODEL=...        # по умолчанию gpt-4o-mini
export PQREADINESS_LLM_TIMEOUT=30       # таймаут запроса, секунды
export PQREADINESS_LLM_STRUCTURED_OUTPUT=1   # просить ответ в JSON / JSON-схеме
pqreadiness agent ./src --explain --out out/
```

Ответ модели принимается только как JSON с ключами находок; чужие ключи отбрасываются, непокрытые находки считаются по правилам, сбой сети или разбор — тоже откат к правилам и запись в `trace.json`. Анализ и оценка LLM не касаются: находки и грейд остаются детерминированными.

## Семантический поиск (MemPalace, опция)

Отчёты и заметки можно сложить в [MemPalace](https://github.com/MemPalace/mempalace) и искать по ним смыслом, а не строкой. Пакет не входит в базовую установку — тяжёлые зависимости и ONNX-модель эмбеддингов:


## README.md, LLM Discovery Engine (строка 464)
LLM Discovery Engine (§5) — `pqreadiness/llm/context.py`, `hypothesis.py`, `discovery.py`: ограниченный контекст с бюджетом и управляемым расширением (участок, AST, соседи, вызовы, data-flow, импорты, библиотеки, крипто-активы, находки детекторов, нормативные требования, advisories), секреты маскируются, код обёрнут как недоверенные данные; три режима (`explain`, `deep`, `discovery`); строгая JSON-схема гипотезы и проверка утверждений по репозиторию (файлы, строки, функции, API, ссылки с источником, evidence); статус всегда `unverified`, модель не может поставить `confirmed`; внешний провайдер только с явным согласием; бюджеты токенов/стоимости/вызовов считаются суммарно за прогон (`--llm-max-calls`, `--llm-max-tokens`, `--llm-max-cost-usd`, `--llm-cost-per-1k-tokens`), ретраи с backoff только для повторяемых ошибок (429/5xx/таймаут), `PQREADINESS_LLM_TIMEOUT`, `PQREADINESS_LLM_STRUCTURED_OUTPUT` (JSON/JSON-схема); в audit log пишутся версия промпта, длительность, токены и попытки, без промптов и секретов; patch suggestion помечается предложением и не применяется. Eval-набор с метриками accuracy/latency/cost и replay-клиентом — `pqreadiness llm-eval tests/fixtures/llm_eval/cases.json`, подробности в `docs/llm-discovery.md`.

## README.md, тесты и bwrap (строка 533)
Перед тестами workflow ставит bubblewrap и все девять языковых toolchain'ов (Go, Java, JavaScript/Node, TypeScript — `typescript` через npm, Kotlin — компилятор `kotlinc`, Rust, C, C++, C# — `mono-devel`), затем отдельным шагом компилирует и запускает минимальную программу для каждого из них и для песочницы: при недоступном компиляторе, runtime или bwrap job падает сразу, до запуска тестов. Тесты идут с `PQR_REQUIRE_TOOLCHAINS=1` (в GitHub Actions это превращает недоступный toolchain в `pytest.fail`, а не в `skip`; локально без этой переменной такие тесты пропускаются с причиной). Прогон `pytest -q --tb=short` пишется в лог через `tee` под `pipefail`, без `continue-on-error`; при падении шаг «Report pytest failures» публикует в аннотациях GitHub до 80 строк `FAILED`/`ERROR` и блок первого падения. Шаги публикации отчётов и артефактов ниже выполняются с `if: always()` (или с дополнительным условием на наличие файла), но результат упавшего job не подменяют.
