# Profiles for ellipog/calcite#1072

Raw files from the runs reported in https://github.com/ellipog/calcite/issues/1072. The `six-case/`, `diagnostic/` and `nightly/` runs were on the same 6 vCPU EPYC 7443 host. The `laptop/` runs were on a second, faster machine that was also running both game clients.

Open `.calcite-profile.json` files with Calcite's profile viewer and `.sparkprofile` files with https://spark.lucko.me (drag the file onto the page).

## six-case/ (issue body and the third comment)

Five minutes per server, two stationary players, same world snapshot. `summary` holds the run's start/end markers and the profiler's closing line. `samples` holds the harness's five-second resource samples.

| Folder | Server | Profile |
| --- | --- | --- |
| `calcite-all` | Calcite fork 2df5e86, three WASM plugins | `calcite-2026-12-17_14.29.21.calcite-profile.json` |
| `calcite-none` | Calcite fork 2df5e86, no plugins | `calcite-2026-12-17_14.35.12.calcite-profile.json` |
| `fabric-all` | Fabric + perf mods + gameplay mods + Spark | `profile-2026-12-17_14.41.29.sparkprofile` |
| `fabric-perf` | Fabric + Lithium, FerriteCore, Krypton + Spark | `profile-2026-12-17_14.47.42.sparkprofile` |
| `fabric-spark` | Fabric API + Spark only | `profile-2026-12-17_14.53.53.sparkprofile` |
| `vanilla` | Vanilla 26.4 | none (tick query samples only) |

## diagnostic/ (first comment)

The two 39-second profiler windows from the controlled run, used to check profiler overhead. Bare Calcite, fork 2df5e86.

- `calcite-2026-12-17_15.26.09.calcite-profile.json`: first window
- `calcite-2026-12-17_15.26.49.calcite-profile.json`: second window

## nightly/ (second comment)

`calcite-2026-12-17_15.42.36.calcite-profile.json` comes from the official `nightly-2026-12-17` binary (fb7e603) on seed 7691288805808601729. The profiler was on for the whole run, so its 58.8 ms/tick mean is not a clean baseline.

## laptop/ (fourth comment)

The same six-case harness on the second machine, plus the official nightly. Five minutes per server, two stationary players, same world snapshot, 60 samples each. `summary.json` holds mean, median and peak ms/tick, CPU percent and RSS. One run per server.

| Folder | Server | Profile |
| --- | --- | --- |
| `calcite-all` | Calcite fork 2df5e86, three WASM plugins | `calcite-2026-12-17_15.34.33.calcite-profile.json` |
| `calcite-none` | Calcite fork 2df5e86, no plugins | `calcite-2026-12-17_15.40.26.calcite-profile.json` |
| `calcite-nightly` | Official `nightly-2026-12-17` (fb7e603) | `calcite-2026-12-17_17.14.29.calcite-profile.json` |
| `fabric-all` | Fabric + perf mods + gameplay mods + Spark | `profile-2026-12-17_16.49.13.sparkprofile` |
| `fabric-perf` | Fabric + Lithium, FerriteCore, Krypton + Spark | `profile-2026-12-17_16.55.56.sparkprofile` |
| `fabric-spark` | Fabric API + Spark only | `profile-2026-12-17_17.02.41.sparkprofile` |
| `vanilla` | Vanilla 26.4 | none (tick query samples only) |
