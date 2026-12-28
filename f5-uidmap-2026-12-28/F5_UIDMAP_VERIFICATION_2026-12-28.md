# F5: повторная проверка uid_map при `--unshare-user --cap-drop ALL`

Дата: 2026-12-28.
Машина: instabox `traffic-sim-3`, Debian, ядро `6.18.60-instabox`, bubblewrap `0.12.0`
(`/usr/bin/bwrap`, `-rwxr-xr-x 1 root root`, не setuid, file capabilities отсутствуют).
Внешнее окружение вызывающего: начальный user namespace `user:[4026531837]`,
`uid_map = 0 0 4294967295` (и для uid 1000, и для `sudo` uid 0).

Статус: только чтение и измерения. Исходники, тесты, `pqreadiness-out/*` и Git-refs не
изменялись (`HEAD` = `de18d5104d03459cb3fb23514890123022c5a9c4`). Добавлен только этот
каталог артефакта аудита.

## Итог

Строка F5 «non-root UID 1000 → `uid_map 1000 0 1`» верна только буквально — как то, что
печатает `/proc/self/uid_map` **изнутри** sandbox при `--dev /dev`. Она не означает, что
непривилегированный процесс отобразил host root (uid 0).

При `--dev /dev` (а harness всегда передаёт `--dev /dev`: `pqreadiness/harness.py:1383`
для probe и `pqreadiness/harness.py:2578` для program) bubblewrap 0.12.0 для non-root
создаёт **два вложенных user namespace**:

1. Промежуточный `P`: `0 1000 1` (uid 0 внутри P ↔ uid 1000 в начальном ns) — нужен
   для монтирования devpts (`opt_needs_devpts`, bubblewrap.c:3278-3288, 2140-2144).
2. Итоговый `C`: `1000 0 1` относительно родителя `P` (в коде
   `write_uid_gid_map(opt_sandbox_uid, ns_uid, ...)` при `opt_needs_devpts`,
   bubblewrap.c:3398-3436).

Ядро печатает второе поле `uid_map` относительно namespace того процесса, который
открыл файл (`uid_m_show` в `kernel/user_namespace.c`, v6.18.60, строки 613-631:
`lower_ns = seq_user_ns(seq); if ((lower_ns == ns) && lower_ns->parent) lower_ns = lower_ns->parent;`).

- Читатель внутри `C`: `lower_ns = C->parent = P`, `from_kuid(P, 1000) = 0` → печатает
  `1000 0 1`.
- Читатель в начальном ns: `from_kuid(init, 1000) = 1000` → печатает `1000 1000 1`.

Итоговое (эффективное) отображение в host/начальный ns: **inside 1000 ↔ host 1000**.
Host root (0) не отображён: внутри он виден как `65534:65534` (overflowuid/overflowgid).

## Скорректированная таблица F5

| Caller | uid_map из начального ns | uid_map изнутри sandbox | uid внутри | caps внутри | фактическая принадлежность внутри |
|---|---|---|---|---|---|
| root (uid 0) | `0 0 1` | `0 0 1` | 0 | CapInh/Prm/Eff/Bnd/Amb = 0, NoNewPrivs=1 | root-owned файлы → 0:0; user(1000)-owned (`work`) → 65534:65534 |
| non-root (uid 1000), `--dev /dev` | `1000 1000 1` | `1000 0 1` | 1000 | CapInh/Prm/Eff/Bnd/Amb = 0, NoNewPrivs=1 | user(1000)-owned (`work`, `probe.txt`) → 1000:1000; root-owned (`trusted`, `/etc/hostname`) → 65534:65534 |
| non-root (uid 1000), без `--dev /dev` (контроль) | `1000 1000 1` | `1000 1000 1` | 1000 | — | один уровень userns; промежуточного `P` нет |

## Измеренные факты (полные выводы — в `raw/`)

Non-root (uid 1000), `bwrap --unshare-user --cap-drop ALL ... --dev /dev ...`:
- `inside uid=1000 gid=1000`; `inside uid_map=1000 0 1`; `inside ns/user=user:[4026532194]`;
  `uid_line=1000 1000 1000 1000`;
  `CapInh/CapPrm/CapEff/CapBnd/CapAmb = 0000000000000000, NoNewPrivs=1`.
- Из начального ns тот же процесс: `uid_map = 1000 1000 1`, `gid_map = 1000 1000 1`.
- `work` (host 1000:1000, 755) → внутри `uid=1000 gid=1000 mode=755`;
  `work/probe.txt` (host 1000:1000, 644) → `1000:1000 644`.
- `trusted` (host 0:0, 755) → `65534:65534 755`;
  `trusted/trusted.txt` (host 0:0, 644) → `65534:65534 644`;
  `trusted/secret.txt` (host 0:0, 600) → `65534:65534 600`;
  `/etc/hostname` (host 0:0, 644) → `65534:65534 644`.
- Trusted-mount (ro-bind): `trusted.txt` (0644) читается
  (`'trusted-root-0644'`); `secret.txt` (0600) — `Permission denied` (errno 13);
  запись в trusted (`new.txt`) — `Read-only file system` (errno 30).
- Workdir (rw-bind): создание `work/created.txt` — успешно, внутри `uid=1000 gid=1000`,
  снаружи файл `1000:1000` (`-rw-rw-r--`).

Root (uid 0), те же флаги:
- `inside uid=0 gid=0`; `inside uid_map=0 0 1`; `inside ns/user=user:[4026532104]`;
  `uid_line=0 0 0 0`; все Cap-поля = 0, `NoNewPrivs=1`.
- `work` (host 1000:1000, 755) → внутри `65534:65534 755`;
  `work/probe.txt` → `65534:65534 644`.
- `trusted` (host 0:0, 755) → `0:0 755`; `trusted.txt` → `0:0 644`; `secret.txt` → `0:0 600`;
  `/etc/hostname` → `0:0 644`.
- Trusted-mount: `trusted.txt` читается; `secret.txt` (0600) читается (владелец uid 0);
  запись в trusted — `Read-only file system` (errno 30).
- Workdir: запись в `work/created.txt` — `Permission denied` (errno 13). Оговорка:
  в combined-прогоне файл `work/created.txt` уже был создан предыдущей non-root фазой
  (владелец host 1000, mode 664), а сам каталог `work` внутри имеет владельца
  65534:65534 и mode 755; при всех Cap = 0 и uid 0 внутри нет ни owner-write, ни
  CAP_DAC_OVERRIDE. Отдельный прогон «root создаёт новый файл в пустом user-owned
  workdir» не выполнялся; ожидаемый результат тот же — EACCES. Это не проверено.

## Контрольные прогоны, подтверждающие причину

1. Без `--dev /dev` non-root внутри печатает `uid_map=1000 1000 1` (один userns,
   `ns=user:[4026532104]`), а с `--dev /dev` — `1000 0 1` (`ns=user:[4026532194]`).
   См. `raw/f5_uidmap_withdev_nodev_2026-12-28.txt`.
2. Ручной вложенный сценарий (`unshare(CLONE_NEWUSER)` P: `0 1000 1`, затем
   `unshare(CLONE_NEWUSER)` C: `1000 0 1` в P): изнутри C читается `1000 0 1`, из
   начального ns — `1000 1000 1`. См. `raw/f5_userns_nested_repro_2026-12-28.txt`.
3. Одиночный userns с картой `1000 1000 1` (без вложенности) читается изнутри как
   `1000 1000 1` — тот же файл `raw/f5_userns_nested_repro_2026-12-28.txt`.
4. Исходник bubblewrap (main, совпадает по поведению с установленным 0.12.0):
   `opt_needs_devpts` выставляется на `--dev` (строки 2140-2144); при нём первый map
   `ns_uid = 0` ↔ `real_uid` (3278-3288), затем второй уровень userns и map
   `opt_sandbox_uid` ↔ `ns_uid` (3398-3436).

## Вывод для спецификации F5 и тестов

- В спецификации/таблице для non-root нужно писать эффективную карту
  `1000 1000 1` (из начального ns) и отдельно пояснять, что `/proc/self/uid_map`
  изнутри при `--dev /dev` даёт `1000 0 1` из-за двухуровневого userns bubblewrap
  (второе поле — относительно родительского userns `P`, а не начального).
- Регрессионные тесты real-bwrap не должны проверять только строку `1000 0 1` изнутри
  как признак «uid 1000 ↔ 1000»: безопаснее проверять `os.getuid()==1000`,
  `stat` владельцев файлов внутри (host-1000 → 1000, host-root → 65534), отсутствие
  Cap (CapEff=0), запись в workdir и отказ (EACCES/EROFS) для trusted-mount.
  Для root — `uid_map=0 0 1`, CapEff=0, отсутствие доступа к user-owned workdir.

## Артефакты

- `raw/f5_uidmap_rootview_2026-12-28.txt` — exact output: non-root и root, оба с
  `--unshare-user --cap-drop ALL --dev /dev`; внутри sandbox: uid/uid_map/ns/caps,
  stat владельцев, чтение trusted, запись в workdir/trusted; снаружи — `ls -ln` до/после.
  Оговорка: в non-root фазе этого прогона строка `host pid` попала на `sudo`-обёртку
  (`uid_map 0 0 4294967295`, начальный ns); корректный внешний вид самого процесса
  `python3` в новом userns — в `raw/f5_uidmap_pidscan_2026-12-28.txt` и
  `raw/f5_uidmap_treetrace_2026-12-28.txt`.
- `raw/f5_uidmap_pidscan_2026-12-28.txt` — тот же прогон с внешним сканом `/proc/<pid>`:
  `uid_map` из начального ns (`1000 1000 1` для non-root, `0 0 1` для root),
  `ns/user`, `ns/pid`, `uid_line`, `cap_eff`.
- `raw/f5_uidmap_treetrace_2026-12-28.txt` — таблица процессов (`bwrap` в начальном ns,
  `bwrap`+`python3` в новом userns), плюс внутренние измерения non-root.
- `raw/f5_uidmap_withdev_nodev_2026-12-28.txt` — сравнение с `--dev /dev` и без него.
- `raw/f5_userns_nested_repro_2026-12-28.txt` — воспроизведение вложенных userns на Python.
- `probe/` — скрипты, которыми получены выводы (`rootview.sh`, `pidscan.sh`,
  `treetrace.sh`, `userns_test.py`).

Копии на instabox: `/tmp/pqr-audit-p2-20261228/f5_uidmap_rootview_20261228.txt`,
`f5_uidmap_pidscan_20261228.txt`, `f5_uidmap_treetrace_20261228.txt`.

Команда bwrap (сокращённо, как в probe/rootview.sh):

```
bwrap --unshare-user --cap-drop ALL --die-with-parent --new-session --clearenv \
  --ro-bind / / --dev /dev --proc /proc \
  --bind $BASE/work $BASE/work --ro-bind $BASE/trusted $BASE/trusted \
  --unshare-net --unshare-pid --unshare-ipc --unshare-uts --chdir $BASE/work \
  -- /usr/bin/python3 -I /tmp/pqr-audit-p2-20261228/inner_code.py
```
