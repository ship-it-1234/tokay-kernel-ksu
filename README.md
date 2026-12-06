# tokay-kernel-ksu

GKI kernel for the Pixel 9 (`tokay`) with KernelSU built in.

It rebuilds the same kernel that runs on build `CP2A.260705.006`. The only change is that KernelSU is added.

| | |
|---|---|
| Kernel source | `kernel/common` `android14-6.1-2025-12_r9` (`bd23337e42e7`), 6.1.157 |
| Reference build | Google CI `ab14791245` (`manifest/manifest_14791245.xml`) |
| Build command | `tools/bazel run --config=android_ci //common:kernel_aarch64_dist` |
| KernelSU | `tiann/KernelSU` `v3.3.1` (`0c0fdb96`), version 32680, built in (GKI mode) |

## Checks run by the workflow
- Every synced project must be at the revision in Google's manifest.
- The KernelSU tag and version number must match the manager app (32680).
- `compare_config.py`: compares the built config with the phone's `/proc/config.gz` (`reference/`). Only `CONFIG_KSU*` options may differ.
- `compare_symvers.py`: compares every symbol exported by Google's `ab14791245` kernel with our build. Each one must have the same CRC. Otherwise the stock vendor modules might not load.

If any check fails, do not flash the result.

## One change besides KernelSU
`common/android/abi_gki_protected_exports_aarch64` is emptied. Our kernel uses its own module signing key, so the stock `system_dlkm` modules count as unsigned. With an empty list, these modules can still export their symbols. This change does not alter the KMI.

## Running
Actions → "Build tokay GKI kernel + KernelSU" → Run workflow. The results are attached to the run as an artifact.
