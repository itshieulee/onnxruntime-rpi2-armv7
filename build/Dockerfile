# syntax=docker/dockerfile:1
ARG BASE_IMAGE=debian:trixie-slim
FROM --platform=linux/arm/v7 ${BASE_IMAGE} AS builder
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
ARG ORT_COMMIT=da9b5e364c465de65c49d91e696cd6485270757f
ARG JOBS=4
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git build-essential cmake ninja-build patchelf file \
    python3 python3-dev python3-pip python3-venv python3-numpy python3-packaging \
    python3-setuptools python3-wheel python3-flatbuffers python3-protobuf \
    libeigen3-dev libssl-dev libcurl4-openssl-dev zlib1g-dev libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git init onnxruntime && cd onnxruntime \
    && git remote add origin https://github.com/microsoft/onnxruntime.git \
    && git fetch --depth 1 origin "${ORT_COMMIT}" \
    && git checkout --detach FETCH_HEAD \
    && test "$(git rev-parse HEAD)" = "${ORT_COMMIT}" \
    && git submodule update --init --recursive --depth 1
WORKDIR /src/onnxruntime
RUN --mount=type=cache,id=ort-da9b5e36-armv7-cp313-build,target=/src/onnxruntime/build,sharing=locked \
    python3 -c 'import sys,struct; assert sys.version_info[:2]==(3,13); assert struct.calcsize("P")==4' \
    && mkdir -p /out \
    && python3 tools/ci_build/build.py --build_dir build/Linux --config Release \
       --update --build --build_wheel --parallel "${JOBS}" --skip_tests \
       --skip_submodule_sync --compile_no_warning_as_error --allow_running_as_root \
       --disable_contrib_ops --disable_ml_ops \
       --cmake_extra_defines onnxruntime_BUILD_UNIT_TESTS=OFF \
          onnxruntime_USE_XNNPACK=OFF \
          onnxruntime_USE_PREINSTALLED_EIGEN=ON \
          eigen_SOURCE_PATH=/usr/include/eigen3 \
          'CMAKE_C_FLAGS=-march=armv7-a -mfpu=neon -mfloat-abi=hard' \
          'CMAKE_CXX_FLAGS=-march=armv7-a -mfpu=neon -mfloat-abi=hard' \
       2>&1 | tee /out/build.log \
    && cp build/Linux/Release/dist/*.whl /out/ \
    && git rev-parse HEAD > /out/UPSTREAM_COMMIT.txt \
    && git submodule status --recursive > /out/SUBMODULES.txt \
    && dpkg-query -W > /out/BUILD_PACKAGES.txt \
    && cd /out && sha256sum *.whl > SHA256SUMS.txt
# QEMU import is not a native acceptance gate; run smoke_test.py on the Pi.
FROM scratch AS artifact
COPY --from=builder /out/ /
