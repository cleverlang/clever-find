# CleverFind

CleverFind walks directory trees in parallel, applies ignore rules and prints file paths as workers discover them. It is written in CleverLang and has no external package dependencies.

```sh
sh build.sh
./out/cleverfind -g '*.clvr' src
./out/cleverfind --max-depth 2 .
./out/cleverfind --hidden --no-ignore -0 . | xargs -0 wc -c
```

## Build and test

Install [CleverLang 0.2.3](https://github.com/cleverlang/cleverlang/releases/tag/v0.2.3) and a working host C toolchain. Put the compiler on PATH or set `CLEVER` to its absolute path. The default build uses the standard directory scanner. Tests use Python 3.

```sh
sh build.sh
python3 tests/check.py
```

The tests generate temporary directory trees with nested ignores, exceptions, Unicode paths, embedded newlines, a symbolic link and enough long filenames to require multiple reads.

## Usage

```text
cleverfind [-g GLOB] [-j N] [-0] [--hidden] [--no-ignore] [--max-depth N] [PATH ...]
```

| Option | Meaning |
|---|---|
| `-g`, `--glob` | Filter names. Quote patterns such as `'*.c'` to keep your shell from expanding them. |
| `-j N` | Request up to 32 parallel workers. The portable build defaults to eight. |
| `-0`, `--null` | Terminate each path with a NUL byte for lossless use in pipelines. |
| `--hidden` | Include dotfiles. Ignore rules still apply. |
| `--no-ignore` | Skip ignore rules. Hidden paths remain excluded unless requested. |
| `--max-depth N` | Stop at depth N, with direct children at depth 1. |
| `--` | Treat remaining arguments as paths. |

Without a path, CleverFind starts in the current directory. An explicit `.` adds a `./` prefix. Output order can change across runs. Use `-0` for arbitrary names. Directory traversal skips symlinks and respects the runtime filesystem view. By default, paths are relative to that view. To use absolute paths, explicitly grant a root view with `CLEVER_ROOT=/`. The walker has a 64-level depth limit.

Exit status is 0 for matches, 1 for no matches and 2 for an error. A directory error can occur after some paths have already been emitted.

## Development scanner

A separate adapter targets development compilers that expose `Args.cpus`, `Fs.scanReadNames`, `Fs.scanReadSlim`, `Fs.scanReadFile` and `scanNameEntry`. This optional adapter uses a borrowed name view for narrow worker pools and bulk metadata for wider pools. It does not ship with the 0.2.3 toolchain. The direct build substitutes the adapter in a temporary source tree and leaves the portable sources unchanged.

```sh
CLEVER=/path/to/development/clever sh build.sh direct
python3 tests/check.py out/cleverfind-direct
```

## Origins

The walker and glob matcher were adapted from CleverGrep's file-listing implementation. CleverFind has its own command-line parser and omits content search, regular expressions and decompression. Its ignore-file behavior follows conventions from Git and ripgrep, including `.gitignore`, `.ignore` and `.rgignore`. It implements a subset of common file discovery options.

## macOS on Apple silicon

Download the [release archive and SHA-256 checksum](https://github.com/cleverlang/clever-find/releases/latest), verify the checksum and unpack it. The executable is in `out/`. The binary is ad hoc signed and has not been notarized. You can also build from source as described above.

The registry verifier does not yet support all the I/O operations used here. This version is distributed through GitHub.

## Release measurements

| Task | CleverFind | bfd 0.1.2 | Blood time / Clever time |
|---|---:|---:|---:|
| All files | 12.356 ms | 10.480 ms | 0.848× |
| Only C files | 12.181 ms | 10.488 ms | 0.861× |

Apple M5 Max, macOS arm64, CleverLang 0.2.3, default repository build. Median of 16 alternating warm runs per executable. Wall time includes startup and output to the null device. Both commands use their own default scheduling unless labeled. Ratios above 1 favor Clever. Small differences can vary across runs.

[Inputs, commands and raw results](BENCHMARKS.md)

## License

[Apache 2.0 with LLVM Exceptions](LICENSE). See [NOTICE](NOTICE) for attribution.
