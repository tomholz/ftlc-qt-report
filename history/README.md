# The same builds on earlier ftlc releases

The [front page](../README.md) describes the latest release we measured. This page keeps what came before; none of it is maintained.
[`0.4.28.md`](0.4.28.md) is the original report, which explains each cost in depth.

**Whole application** (993 source files, 1,153 objects), two runs each. "Baseline" is the release plus our correctness fixes, "everything on" adds our speed and memory changes.
The rows were measured on different days, some with other programs running, so differences of 10% or so between rows say little; each page has the previous release measured beside the new one.
**Compare times only within one page.** A restart of the machine alone made the same builds 25 to 45% faster ([why](../update/0.6.1/README.md#why-the-times-are-lower)), and a day and a half later they were 10 to 20% slower again ([why](../update/0.6.3/README.md#why-the-times-are-higher)). The 0.6.1 row was measured a few hours after the restart. Peak memory can be compared.

| Release | Page | Released compiler on the Widgets program | Baseline | Everything on |
|---|---|---|---|---|
| 0.4.28 | [report](0.4.28.md) | 283 errors | 104.1 / 105.1 s, 18.4 GiB | 36.2 / 34.9 s, 10.5 GiB |
| 0.5.0 | [page](../update/0.5.0/README.md) | 403 errors | 139.4 / 145.0 s, 15.6 GiB | 36.2 / 33.3 s, 9.7 GiB |
| 0.5.5 | [page](../update/0.5.5/README.md) | 459 errors | 212.9 / 221.2 s, 15.2 GiB | 35.5 / 37.7 s, 9.8 GiB |
| 0.5.6 | [page](../update/0.5.6/README.md) | 402 errors | 215.3 / 221.3 s, 15.2 GiB | 38.7 / 40.3 s, 9.7 GiB |
| 0.5.7 | [page](../update/0.5.7/README.md) | 3 errors | 115.3 / 117.9 s, 14.4 GiB | 50.5 / 52.8 s, 10.7 GiB |
| 0.5.9 | [page](../update/0.5.9/README.md) | 3 errors | 134.0 / 130.5 s, 14.8 GiB | 69.1 / 69.3 s, 12.9 GiB |
| 0.5.10 | [page](../update/0.5.10/README.md) | 3 errors | 129.9 / 127.0 s, 14.8 GiB | 70 to 75 s (five runs), 12.9 GiB |
| 0.6.1 | [page](../update/0.6.1/README.md) | 3 errors | 88.8 / 89.2 s, 14.9 GiB | 40.5 / 38.4 s, 13.0 GiB |

0.5.1 to 0.5.4, 0.5.8 and 0.5.11 had shorter checks or are measured on the page of a neighbouring release; 0.6.0 and 0.6.2 were not run on these builds. The Widgets program's times are in [`../kit/README.md`](../kit/README.md#earlier-releases-history).

## What changed the numbers

- **0.5.0** read headers again far more often (#890) and has smaller records: slower baseline, lower peak. It needed one more fix (#885).
- **0.5.3** took four of our speed changes (#863, #864, #867, #869).
- **0.5.5** repaired the examples of twelve of our issues, and brought a loop that added about 100 s to the baseline (#1089, repaired in 0.5.7).
- **0.5.7** reworked how the files of one command are kept apart: 402 errors became 3. Since then a header with an unnamed namespace cannot be shared between files, which slows "everything on".
- **0.5.8** gives each file its own copy of local classes and lambdas in a header's `static` functions. That is right, and it makes ftlc read such headers again for every file.

## Where the older material is

| Folder | What |
|---|---|
| [`../final/`](../final/), [`../memory/`](../memory/), [`../profile/`](../profile/), [`../patches/`](../patches/), [`../blockers/`](../blockers/), [`../reproducers/`](../reproducers/), [`../issues/`](../issues/) | the chapters, patches and issue texts of the 0.4.28 report. They stay where they were because posted issues link to them |
| [`../update/`](../update/) | one folder per release since 0.5.0 |

The kit's patches for earlier releases are in tags:
[`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases) (0.4.28 to 0.5.4),
[`with-0.5.5`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.5),
[`with-0.5.6`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.6),
[`with-0.5.7`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.7),
[`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9) and
[`with-0.5.10`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.10),
[`with-0.6.1`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.6.1).
All patches before 0.5.5 contain the first version of our fix for #119, which rejects valid programs ([`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)).
