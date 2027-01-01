# Working on BTC Loteria

Bitcoin solo mining for macOS on Apple Silicon. Start in the repository root. Use ./mine --help for discovery. No package installation is needed.

## Offline verification

1. Run zsh -n mine and zsh -n minerar separately for syntax checks.
2. In a clean checkout run ./mine --test. Expect genesis verification and MH/s. Report whether Metal ran or the CPU fallback was used.
3. Run /usr/bin/python3 test_hybrid.py after compilation. Full coverage requires Metal. Report failures or skipped checks explicitly.

Never invoke the bare legacy launcher during tests. It starts live mining. Only use ./mine --live with explicit operator authorization. Avoid reading or copying address files, .painel, logs and measurements. Do not remove a running session's lock.

## Source map

- mine handles CLI options. minerar compiles hybrid.dylib and the optional temperatura helper.
- miner.py owns Stratum, work scheduling, thermal pause and the terminal dashboard.
- arm.c and scan.c contain the CPU implementation and reference code.
- metal.m loads lottery.metal and verifies GPU candidates. temperatura.c reads IOKit sensors.
- test_hybrid.py exercises both backends offline.

The root .gitignore is an allowlist. Add explicit exceptions for new source files. Check git status and review staged changes before sharing. Keep wallet files, binaries and runtime output local.
