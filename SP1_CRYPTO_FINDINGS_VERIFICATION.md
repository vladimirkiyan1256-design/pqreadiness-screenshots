# SP1 Crypto Findings Verification

Независимая проверка двух гипотез в `succinctlabs/sp1` на коммите `7534b7c89e2747b42a2b989abc9c2a7518118ab8`.
Проверка выполнена по коду и на реальных форк-зависимостях `0.4.3-succinct`; production-код SP1 и репозитория `pqreadiness` не менялся.

## A. Executive Summary

| Находка | Вердикт | Что доказано |
|---|---|---|
| 1. `MultiField32Challenger` | **Partially Confirmed** | Дефект примитива воспроизведён на реальной реализации: partial-chunk aliasing (`observe([7]) == observe([7,0])`) и неинъективное сжатие/усечение (`split_32` теряет старшие биты, разные BN254-дайджесты дают одинаковый challenge). Нарушение security property в реальном протоколе SP1 не продемонстрировано. |
| 2. `PaddingFreeSponge` | **Partially Confirmed** | Коллизии sponge в overwrite-mode воспроизведены для обеих реализаций: `MultiField32PaddingFreeSponge` (`H([1,2,3]) == H([1,2,3,0])`) и обычного `PaddingFreeSponge` (`H([h0..h9]) == H([h0..h9,p21])`). Достижимость через Jagged verifier не доказана: хэш начинается с длины `round_column_counts.len()`, что ломает простую атаку добавлением хвостовых нулей. |

Обе находки разделены: каждая имеет собственный PoC и собственный вердикт.

## B. Environment and Reproducibility

- SP1 commit: `7534b7c89e2747b42a2b989abc9c2a7518118ab8` (`succinctlabs/sp1`, проверен `git rev-parse HEAD` в `/vercel/sandbox/audit-tmp/sp1`).
- Зависимости: `p3-challenger = "=0.4.3-succinct"`, `p3-symmetric = "=0.4.3-succinct"`, `p3-field = "=0.4.3-succinct"` (SP1 `Cargo.toml:172` и выше; исходники скачаны с crates.io в `/tmp/p3cr/`).
- Rust/Cargo: `rustc 1.100.1`, `cargo 1.100.1` (окружение песочницы).
- Сканирование нашим инструментом: `pqreadiness scan` по `slop/crates/{bn254,jagged,challenger,symmetric}` — 20 файлов, 0 находок: сканер не распознаёт эти ZK-примитивы как криптоактивы; проверка выполнена анализом кода и PoC-тестами.
- PoC-тесты: `cargo test -p slop-bn254 --test poc_audit` из `/vercel/sandbox/audit-tmp/sp1`.
  Результат: `test result: ok. 5 passed; 0 failed` (RC=0).
- Штатные circuit-тесты SP1 (`cargo test -p sp1-recursion-circuit --lib -- test_challenger_outer test_p2_hash`) **не запущены**: сборка упала на `crates/build/src/command/local.rs:50` из-за отсутствующего кастомного toolchain `succinct` (`override toolchain 'succinct' is not installed`). Это ограничение окружения, не результат проверки. Native/circuit parity проверено по исходникам.
- PoC-файл: `/vercel/sandbox/audit-tmp/sp1/slop/crates/bn254/tests/poc_audit.rs` (временный checkout, не репозиторий проекта). Для его запуска в временном checkout добавлены `[dev-dependencies] slop-koala-bear = { workspace = true }` в `slop/crates/bn254/Cargo.toml`, соответствующая строка в `Cargo.lock` и сам PoC-файл. В `pqreadiness` production-код не менялся.

## C. Finding 1 — MultiField32Challenger

### Файлы и строки

- Форк-зависимость: `/tmp/p3cr/p3-challenger-0.4.3-succinct/src/multi_field_challenger.rs`
  - `duplexing`: строки 65–99; `for (i, f_chunk) in self.input_buffer.chunks(self.num_duplex_elms)` (строка 68), `state[i] = reduce_31(f_chunk)` (строка 69);
  - выдача: `split_32(pf_val, self.num_f_elms)` (строка 78);
  - `observe(Hash<F, PF, N>)`: строки 135–137 (`split_32(pf_val, self.num_f_elms)`);
  - `sample`: строка 170; `sample_bits`: строка 192.
- `reduce_31`/`split_32`: `/tmp/p3cr/p3-field-0.4.3-succinct/src/helpers.rs:134` и далее.
- Конфигурация SP1: `slop/crates/bn254/src/lib.rs:75-80` (`MultiField32Challenger<..., OUTER_CHALLENGER_RATE=2, WIDTH=3>`), `:102-110` (`default_challenger`), `OUTER_CHALLENGER_RATE = 2` (`:27`).
- Circuit-side: `crates/recursion/circuit/src/challenger.rs:284-300` (`duplexing`), `:302-310` (`split_var`), `:311-318` (`observe`), `:323-331` (`observe_commitment`), `:333-347` (`sample`), `:355-358` (`sample_bits`), `:444-453` (`reduce_31`), `:455-473` (`split_32`), `:259` (`MultiField32ChallengerVariable`).
- Реальное использование: `crates/recursion/circuit/src/challenger.rs` (outer challenger в рекурсии), `slop/crates/bn254/src/lib.rs:75`, тест `test_challenger_outer` (`crates/recursion/circuit/src/challenger.rs:585`).

### Механизм дефекта

1. **Partial-chunk aliasing.** `duplexing` режет буфер на чанки по `num_duplex_elms = 8` и упаковывает `reduce_31`, который трактует элементы как base-2^31 цифры и не фиксирует длину чанка. Поэтому `reduce_31([7]) == reduce_31([7,0])`; после `observe(7); sample()` и `observe(7); observe(0); sample()` состояние и challenge совпадают. Аналогично для 8 элементов и 8 элементов + завершающий ноль. При частичном чанке неиспользованные элементы просто не записываются, то есть длина не различается.
2. **Неинъективное сжатие / потеря старших битов.** `split_32(pf_val, 4)` разбивает 254-битный BN254-элемент на четыре 64-битных куска и каждый приводит в 31-битное поле (`from_wrapped_u64(digit)`), теряя старшие биты каждого куска (каждый кусок теряет ~33 бита). Разные BN254-значения, отличающиеся на `p` (порядок KoalaBear) в младшем куске, дают одинаковый `split_32` и одинаковый challenge. `sample_ext` выдаёт 4 элемента `SP1Field`, то есть фактически ~124 бита challenge. `sample_bits` берёт младшие биты, смещения/усечения сверх этого не добавляет.

### PoC (native, фактический крейт)

`poc_multi_field_challenger_partial_chunk_aliasing`: входы `observe([7])` vs `observe([7,0])` и `observe([1..8])` vs `observe([1..8,0])`; ожидается равенство challenge; фактически `assert_eq!` прошёл (тест зелёный).

`poc_multi_field_challenger_high_bit_truncation`: два `Hash<KoalaBear, Bn254Fr, 1>`: `1` и `1 + 2130706433`; ожидается одинаковый `sample_ext`; фактически равенство `split_32` и challenge подтверждено (тест зелёный).

Команда: `cargo test -p slop-bn254 --test poc_audit`, результат: `5 passed`.

### Native/circuit parity

По исходникам circuit повторяет native поведение:
- `reduce_31` в circuit (`crates/recursion/circuit/src/challenger.rs:444-453`) суммирует `val_i * 2^(31*i)`; native считает `result * 2^31 + val` в обратном порядке — даёт ту же упаковку, включая aliasing хвостовых нулей.
- `split_32` в circuit (`:455-473`) берёт 256 битов и для каждого 64-битного куска складывает `bit_j * 2^j` с wrap-mod в `SP1Field`; native берёт `digit & (2^64-1)` и приводит `from_wrapped_u64` — результат совпадает, включая потерю старших битов.
- `observe`/`sample`/`split_var` и порядок LIFO-выдачи (`:302-347`) соответствуют native (`multi_field_challenger.rs:65-99,170`).
- Штатный тест `test_challenger_outer` проверяет только фиксированную последовательность без хвостовых нулей и без коллизий; выполнить его в этом окружении не удалось из-за toolchain `succinct`.

### Реальные места использования и exploitability

`MultiField32Challenger` используется как `IopCtx::Challenger` для outer/BN254 контекста (`slop/crates/bn254/src/lib.rs:75-80,102-110`), в recursive verifier (`crates/recursion/circuit/src/challenger.rs`). В протоколе последовательность `observe` фиксирована (публичные значения, коммиты, точки), а `observe_commitment` всегда передаёт `split_32` полного коммита. Продемонстрировать обход проверки или принятие некорректного proof за счёт aliasing/усечения не удалось: для этого нужно было бы предъявить два разных транскрипта или два разных коммита с одинаковым challenge, которые протокол примет как валидные; в стандартном fixed-sequence пути такая возможность не показана. Усечение до ~124 бит — свойство дизайна (soundness ~124 бита), а не обход; практическая эксплуатация не доказана.

### Ограничения и контрмеры

- Требуется аудит всех реальных вызовов `observe`/`observe_slice` на предмет переменной длины и контролируемых хвостовых нулей; в текущем коде внешний контекст использует фиксированные последовательности.
- Контрмера для библиотеки: кодировать длину чанка/дополнять доменом перед `reduce_31`; для `split_32` — увеличить число/основание кусков, чтобы суммарно сохранять достаточную энтропию, либо явно учитывать bias в оценке soundness.

## D. Finding 2 — PaddingFreeSponge

### Файлы и строки

- Форк-зависимость: `/tmp/p3cr/p3-symmetric-0.4.3-succinct/src/sponge.rs`
  - обычный `PaddingFreeSponge`: `hash_iter` строки 28–47 (`chunks(RATE)`, `state.iter_mut().zip(input_chunk).for_each(...)`, строка 40; `permute`, строка 41);
  - `MultiField32PaddingFreeSponge`: строки 85–110 (`block_chunk` chunks(RATE), строка 98; `chunks(self.num_f_elms)`, строка 99; `state[chunk_id] = reduce_31(...)`, строка 103).
- Использование в SP1: `slop/crates/bn254/src/lib.rs:83-84` — `type Hasher = MultiField32PaddingFreeSponge<SP1Field, Bn254Fr, OuterPerm, 3, 16, 1>`; `default_hasher_and_compressor` `:95-100`.
- Circuit-side: `crates/recursion/circuit/src/hash.rs:202-205` (`chunks(POSEIDON_2_BB_RATE)`, `state[chunk_id] = reduce_31(...)`), `RATE=16` и `OUT=1` (`BN254_DIGEST_SIZE`, строка 173).
- Jagged verifier: `slop/crates/jagged/src/verifier.rs:258-288`: хэшируется `once(round_column_counts.len()).chain(round_row_counts).chain(round_column_counts)` (строки 277–285), затем сравнение с `modified_commitment` (строки 286–288).

### Механизм дефекта

Реализации работают в overwrite-mode без padding и без длины: на каждом блоке перезаписываются только пришедшие позиции, остальные сохраняют состояние после предыдущей перестановки; хвостовые нули внутри чанка не меняют `reduce_31`. Следствия:
- `MultiField32PaddingFreeSponge`: `reduce_31([1,2,3]) == reduce_31([1,2,3,0])`; для входа из 3 и 4 элементов (в одном блоке RATE=16) состояние до перестановки совпадает, следовательно одинаковый digest. Также `H([1..8]) == H([1..8,0])`.
- Обычный `PaddingFreeSponge` (WIDTH=16, RATE=8): для 10 элементов второй блок перезаписывает `state[0..2]`, остальные ячейки сохраняют результат permute первого блока. Добавление `p21`, равного сохранившейся ячейке `state[2]`, даёт 11-элементный вход с тем же состоянием перед финальной перестановкой и тем же digest: `H([h0..h9]) == H([h0..h9,p21])`, где `p21` детерминированно вычисляется из `h0..h9`.

### PoC

`poc_multi_field_sponge_collision`: входы `[1,2,3]` и `[1,2,3,0]`; `assert_eq!` прошёл (тест зелёный).

`poc_plain_padding_free_sponge_collision`: строятся `input10 = [1..10]`, `p21 = permute(block1)[2]`, затем `input11 = input10 + [p21]`; хэши `PaddingFreeSponge<KoalaPerm,16,8,8>` совпали (тест зелёный).

`poc_real_iopctx_paths`: `BNGC<KoalaBear, EF>::default_hasher_and_compressor()` (реальная конфигурация SP1OuterGlobalContext): `hash([1..7]) == hash([1..7,0])`; `assert_eq!` прошёл (тест зелёный).

### Jagged verifier

Хэш в `slop/crates/jagged/src/verifier.rs:277-285` начинается с `once(round_column_counts.len())`, затем идут `round_row_counts` и `round_column_counts`. Простое добавление хвостового нуля к тому же вектору меняет первый элемент (его длину), а значит меняется уже первый чанк `reduce_31`, и коллизия не возникает. Для атаки нужно подбирать оба входа с учётом length-префикса; прямой trailing-zero collision из PoC на этом пути не срабатывает. Проверка `:266` ограничивает длину `round_column_counts` порядком поля. Других проверок, запрещающих нулевые хвостовые элементы, в этом фрагменте нет, но и демонстрации принятия некорректного Jagged proof не получено.

Прочие реальные пути: `PaddingFreeSponge` (KoalaBear) применяется для хэширования public values/merkle-значений; входы там фиксированной длины и/или ограничены протоколом. Полный перебор всех вызовов `hash_iter` в prover/basefold в рамках этой проверки не выполнен.

### Native/circuit parity

Circuit `hash.rs:202-205` повторяет native-state/overwrite логику и тот же `reduce_31`, поэтому trailing-zero коллизия структурно присутствует и на circuit-side. Отсутствие запуска circuit-тестов из-за toolchain `succinct` указано в разделе B.

## E. Severity Assessment

**Finding 1 — MultiField32Challenger**
- Technical severity: Medium (дефект примитива подтверждён; влияние на soundness не доказано).
- Practical exploitability: Low / не продемонстрирована.
- Security impact: потенциально transcript/challenge bias и коллизии наблюдений; принятие некорректного proof не показано.
- Preconditions: два разных транскрипта/коммита, различающиеся хвостовыми нулями или старшими битами кусков, в путях с переменной длиной/наблюдением произвольных BN254-значений.
- Confidence level: High для дефекта библиотеки; Low для эксплуатации в SP1.

**Finding 2 — PaddingFreeSponge**
- Technical severity: Medium–High для библиотечной коллизии, если хэш используется как binding commitment к переменнодлинным данным.
- Practical exploitability: Low / не продемонстрирована (Jagged length-prefix блокирует простой trailing-zero вектор; остальные пути фиксированной длины не проверены полностью).
- Security impact: возможная коллизия `modified_commitment`/хэша входов при подходящих условиях; обход проверки не показан.
- Preconditions: хэширование данных, у которых атакующий может менять хвостовые элементы/длину, без length-domain separation.
- Confidence level: High для примитива; Low для end-to-end эксплуатации.

## F. Final Verdict

1. **Есть ли дефект в фактически используемом коде?** Да, в обеих fork-зависимостях `0.4.3-succinct`, которые подключены в `slop/crates/bn254/src/lib.rs` и используются в recursion/Jagged.
2. **Достижим ли он из реального пути SP1?** Не доказано. В recursion challenger последовательность наблюдений фиксирована; в Jagged хэш предваряется длиной, поэтому простой trailing-zero вход не коллизирует.
3. **Воспроизводится ли он?** Да, на реальных крейтах: 5 native PoC-тестов прошли; circuit-тесты не запущены из-за отсутствия toolchain `succinct`.
4. **Можно ли продемонстрировать нарушение security property?** Нет: показаны коллизии/усечение примитива, но не принятие некорректного proof и не обход проверки SP1.
5. **Что ещё нужно проверить для окончательного подтверждения?** Прогнать circuit-тесты SP1 с toolchain `succinct`; проверить все вызовы `hash_iter`/`observe` в prover/basefold/recursion на переменную длину и контроль хвостовых элементов; проверить, можно ли подобрать два валидных Jagged-транскрипта с коллизирующим `modified_commitment`; сравнить с исправленными версиями upstream Plonky3; оценить влияние усечения `split_32` на soundness конкретных протоколов.

## G. Changes Made

- Создан отчёт: `SP1_CRYPTO_FINDINGS_VERIFICATION.md` (этот файл) в корне `pqreadiness`.
- Временный checkout `/vercel/sandbox/audit-tmp/sp1` (вне репозитория):
  - добавлен `slop/crates/bn254/tests/poc_audit.rs`;
  - временно добавлен dev-dependency `slop-koala-bear` в `slop/crates/bn254/Cargo.toml` и соответствующая запись в `Cargo.lock`.
- Production-код SP1 и production-код `pqreadiness` не изменялись; commit/push/PR не выполнялись.
