# ONNX Runtime for Raspberry Pi 2 / ARMv7

Unofficial, source-built **ONNX Runtime 1.28.0** wheel for **CPython 3.13, Linux ARMv7 hard-float**. Built from Microsoft's public ONNX Runtime source; this repository is not an official Microsoft distribution or support channel.

## Download

Download the single `onnxruntime-rpi2-armv7-cp313-1.28.0.zip` bundle from [Releases](https://github.com/itshieulee/onnxruntime-rpi2-armv7/releases). It contains the original wheel, an offline protobuf dependency, checksums, license notices, installer, and a native smoke test. No trained model or traffic dataset is included.

| Item | Target |
| --- | --- |
| Device tested in the original deployment | Raspberry Pi 2 Model B Rev. 1.1, Cortex-A7 / NEON, 1 GB RAM |
| OS used on the device | Raspbian GNU/Linux 13 (trixie), 32-bit |
| Python ABI | CPython **3.13**, standard build (`cp313-cp313`) |
| Architecture | `armv7l`, 32-bit, hard-float; not ARMv6 or AArch64 |
| Provider | CPUExecutionProvider |
| Upstream source | [`da9b5e364c465de65c49d91e696cd6485270757f`](https://github.com/microsoft/onnxruntime/commit/da9b5e364c465de65c49d91e696cd6485270757f) |
| Wheel SHA-256 | `e8a08f7fd04d30b8aae8f8cf1b12e4f438be27004ec6aea9137f68c845849003` |

This is **not** a Python 3.10/3.11 wheel, a Windows wheel, or a general ARM wheel. The filename's generic Linux tag is not a manylinux compatibility guarantee. Referenced binary symbols include GLIBC 2.38, GLIBCXX 3.4.31, and CXXABI 1.3.15. Use the tested trixie environment; older Raspberry Pi OS releases may not satisfy the runtime libraries.

## Install on the Pi

Download the ZIP and its `.sha256` sidecar from the same release. After transfer:

```bash
sha256sum -c onnxruntime-rpi2-armv7-cp313-1.28.0.zip.sha256
unzip onnxruntime-rpi2-armv7-cp313-1.28.0.zip
cd onnxruntime-rpi2-armv7-cp313-1.28.0

sudo apt update
sudo apt install -y python3 python3-venv python3-numpy python3-flatbuffers python3-packaging libstdc++6 libgcc-s1

python3 verify_integrity.py
bash install.sh
```

The installer creates a **new**, separate environment at `~/.venvs/onnxruntime-rpi2-cp313`, uses the apt-provided NumPy/flatbuffers/packaging packages, and installs the two bundled wheels without contacting pip indexes. It refuses to overwrite an existing environment. To choose another fresh path:

```bash
bash install.sh "$HOME/.venvs/onnxruntime-rpi2-test"
```

Subsequent use does not require rebuilding:

```bash
source "$HOME/.venvs/onnxruntime-rpi2-cp313/bin/activate"
python -c 'import onnxruntime as ort; print(ort.__version__, ort.get_available_providers())'
python smoke_test.py
```

The smoke test uses the small multiplication model already distributed inside the ONNX Runtime wheel. It checks numerical output, not an application model's accuracy or latency. Save its JSON result as device-specific evidence.

## Provenance and validation scope

The wheel is byte-identical to the artifact used in the original native ARMv7 project deployment. Native Python 3.13.5 / ONNX Runtime 1.28.0 verification and subsequent application runs were reported during that deployment. Those private application models and raw device logs are not part of this repository. Packaging the artifact does not constitute a new native-device test.

An earlier Docker/QEMU import crashed in `cpuinfo_arm_linux_init` while discovering the emulated CPU/cache topology. The same wheel was retained for native acceptance rather than silently patched or represented as QEMU-verified. See [validation notes](docs/VALIDATION.md). The ZIP deliberately preserves the original wheel bytes and hash.

## Rebuilding

`build/Dockerfile` records the relevant upstream commit and original compilation flags. It exports build artifacts without requiring a successful QEMU import. With Docker Desktop in Linux-container mode on an x86 build host:

```bash
docker buildx build --platform linux/arm/v7 --build-arg JOBS=4 --target artifact --output type=local,dest=./artifacts ./build
```

This can take hours under emulation. A new build is a **new artifact**: verify it on native hardware and record its new hash. The upstream commit is pinned, but the apt mirror and base image tag are not an immutable snapshot; byte-for-byte reproducibility is not claimed. The build uses system Eigen and disables contrib/ML operators. Applications requiring those operators need a different build.

## Repository layout

Binary wheels are release assets rather than Git history. Download/extract a release bundle before running `install.sh`. The Git repository holds the packaging scripts, build recipe, provenance, and license notices. `package_release.py --source /path/to/original/artifact-directory` reconstructs the ZIP when the exact wheel and dependency are available.

## License

ONNX Runtime is licensed under the MIT license by Microsoft. The wheel's original license and third-party notices are preserved in `licenses/`. Packaging scripts in this repository are MIT-licensed; see `LICENSE`. Refer to the bundled third-party notices for individual dependency terms.
