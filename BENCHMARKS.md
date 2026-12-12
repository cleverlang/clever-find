# CleverFind benchmarks

| Task | CleverFind | bfd 0.1.2 | Blood time / Clever time |
|---|---:|---:|---:|
| All files | 12.356 ms | 10.480 ms | 0.848× |
| Only C files | 12.181 ms | 10.488 ms | 0.861× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

The script generates 16,384 files in 512 directories under 32 groups. The check sorts both lists of regular file paths before comparing them.

Build the default executable as described in the README. Install bfd 0.1.2 on PATH and run the following from the checkout with Python 3. The harness checks output before timing and writes a fresh results file.

```sh
python3 benchmark.py ./out/cleverfind bfd
```

[Recorded samples in milliseconds](benchmarks/samples.json). In each pair of arrays the first belongs to CleverFind and the second to bfd 0.1.2.
