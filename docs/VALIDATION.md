# Validation and limitations

## What was checked for publication

- Wheel SHA-256 equals the original native-deployment identity: `e8a08f7fd04d30b8aae8f8cf1b12e4f438be27004ec6aea9137f68c845849003`.
- Both retained local copies have identical bytes.
- The wheel is a valid ZIP, declares `cp313-cp313-linux_armv7l`, and contains 32-bit ARM ELF binaries.
- Original upstream license and third-party notices are retained.
- Install requirements and archive members are hashed. These hashes establish integrity against the recorded artifact, not trust in arbitrary distributors.
- The native smoke test is executable only on a suitable ARMv7/CPython 3.13 device. It is not presented as newly executed on the Windows packaging host.

## Original build history

The build completed and the wheel installed under ARMv7 emulation. Import initially produced SIGSEGV in `cpuinfo_arm_linux_init`. Local investigation identified an emulated CPU/cache-discovery problem; masking the offending emulated cache information allowed the same wheel to import and run application fixtures. That workaround is not needed or installed by this bundle, and a successful emulator workaround is not equivalent to native acceptance.

The original project subsequently reported successful native Pi execution with this exact wheel hash, and retained separate community and self-built environments. This repository does not publish the private fixture model, its dataset, certificates, client configuration, or original benchmark traces. Users should run `smoke_test.py` and their own model validation on each deployment.

## Compatibility

- Intended: Pi 2B Rev. 1.1 Cortex-A7 with NEON, Raspbian 13 / CPython 3.13, 32-bit hard-float.
- Not supported by this artifact: ARMv6/Pi Zero original, 64-bit AArch64 Python, CPython 3.10/3.11/3.12/3.14, free-threaded `cp313t`, Windows.
- Highest observed versioned dynamic-library references: GLIBC 2.38; GLIBCXX 3.4.31; CXXABI 1.3.15. This is a binary-symbol inventory, not a complete compatibility proof.
- Metadata version 1.28.0 comes from the pinned source checkout. The exact Git commit is authoritative; do not infer that this binary is an official Microsoft release wheel.
- No GPU, XNNPACK, contrib-op or ML-op support is promised. The build disables contrib/ML ops and unit tests. Per-model parity tests remain necessary.
- Dependency and OS patch updates can alter behavior. Record the installed apt versions and `pip freeze` alongside each native validation.
