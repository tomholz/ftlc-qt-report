# Follow-ups to the report

Two questions that came up after the report was filed, each answered on 2026-12-28 with ftlc 0.5.0 and 0.5.1.

| Folder | Question | Answer |
|---|---|---|
| [`fork/`](fork/README.md) | A comment on [#870](https://github.com/rysana-os/ftlc/issues/870) suggested the fork `pakompom/ftlc`, which compiles each file in its own process to machine-code objects (`--separate`). Does that help this workload? | **Yes, for rebuilds and for memory.** With nine small patches the whole application builds in 23.3 / 23.8 s with a 3.9 GiB peak (ours, one command: 35.8 / 35.6 s, 9.7 GiB), an edited source file is rebuilt and linked in 0.5 to 1.2 s, and all 189 test programs pass at `-O3`. It costs 4.5 times the CPU, and we found two wrong-code bugs in the fork, one of them only partly fixed. |
| [`plugins/`](plugins/README.md) | Can ftlc's plugins make a Qt build cheaper or simpler? | **Cheaper: no. Simpler: a little.** No 0.5.0 hook runs before analysis, where the time goes. Side results: released 0.5.0 can build Qt's `moc` and `syncqt` itself, and edits to 164 Qt headers halve the Widgets build for a compiler without our header memo (54 s to 27 s) but add nothing with it. |

What the two change in the main report:

- "Every build is a full build" holds for upstream ftlc. The fork shows that separate machine-code objects remove it, at the price of cross-file inlining and one-definition checks.
- Our front-end changes and separate compilation add up: inside the fork's separate mode, the three of our changes its author adapted cut the application's clean build from 24.3 s to about 20 s and its peak from 8.2 to about 4 GiB.
- The released compiler's errors on Qt come mostly from compiling everything in one parser: one process per file, released 0.5.0 gets through all files of the Widgets program without the 403 errors of the one-command build. Of the application's 993 files, 17 fail that way.

Licences: the three `plugins/proto/qt-*.patch` files and `qt-x-*.patch` change Qt's source and fall under Qt's licences, like the kit's Qt patch. The patches under `fork/` change the fork's source, which is MIT like ftlc. Everything else here is under this repository's MIT licence.
