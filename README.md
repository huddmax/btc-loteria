# BTC Loteria — Bitcoin solo miner for Apple Silicon

Experimental macOS terminal miner for Solo CKPool. It combines ARM CPU instructions and Apple Metal GPU compute with a Python Stratum client. The odds of finding a Bitcoin block on a Mac are extremely low.

## Offline quick start

Use an Apple Silicon Mac with Xcode Command Line Tools, zsh and Python 3.9+ at /usr/bin/python3. No pip dependencies. From the repository root run

    ./mine --help
    ./mine --test

Help works without compiling. The test builds the native library, checks the Bitcoin genesis block and reports throughput in MH/s after five seconds. It needs no wallet or network. Metal initialization failure selects CPU mode. Use a separate checkout if another session holds the miner lock.

For the full offline suite, run the following after the benchmark on a Metal-capable Mac.

    /usr/bin/python3 test_hybrid.py

The suite checks thermal thresholds, CPU and GPU results, range boundaries and local share submission. See [AGENTS.md](AGENTS.md) for automation and file ownership.

## Live mining

Only use hardware you have permission to run. Create a local address.txt containing one public Bitcoin mainnet payout address. Verify it in your wallet. The miner checks format only. Never enter a private key or recovery phrase.

    ./mine --live

This sends the address to [Solo CKPool](https://solo.ckpool.org/) over unencrypted Stratum TCP on port 3333. Check pool terms and fees. The address can appear in process arguments and the dashboard displays part of it. Keep logs and screenshots private.

The first session starts mining. A second session in the same folder displays a read-only dashboard. Ctrl+C stops the primary session or closes a viewer. The dashboard refreshes every two seconds. Best difficulty is session-only. Check any candidate in candidatos.log against the blockchain. An accepted share does not establish a payout.

## Resource use

The targets are 25% of logical CPU capacity and 25% GPU duty time. These are approximate. GPU time does not measure power or core occupancy. The dashboard uses the highest PMU tdie reading. Mining pauses at 85 °C and resumes at or below 75 °C. The sensor uses private IOKit APIs. Missing readings preserve the last pause state. If the sensor never works, thermal pausing is unavailable.

## Compatibility

The original ./minerar launcher still starts live mining from endereco.txt by default and accepts --teste for offline use. Existing aliases can keep using it. New automation should use ./mine with explicit flags.

## License

[MIT](LICENSE)
