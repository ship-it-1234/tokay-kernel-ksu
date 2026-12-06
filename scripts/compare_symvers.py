#!/usr/bin/env python3
"""Compare a built vmlinux.symvers against Google's reference build.

Every symbol exported by Google's kernel must still be exported by our kernel
with the same CRC and export type, otherwise the stock vendor modules on the
phone could fail to load. Symbols that exist only in our build are listed but
are not an error.

Exit code 0 = compatible, 1 = incompatible.
"""
import sys


def load(path):
    syms = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 4:
                sys.exit(f"{path}:{n}: unexpected line: {line!r}")
            crc, name, module, export = parts[0], parts[1], parts[2], parts[3]
            ns = parts[4] if len(parts) > 4 else ""
            syms[name] = (crc.lower(), module, export, ns)
    return syms


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: compare_symvers.py <reference.symvers> <built.symvers>")
    ref, built = load(sys.argv[1]), load(sys.argv[2])

    missing = sorted(s for s in ref if s not in built)
    changed = sorted(s for s in ref if s in built and ref[s] != built[s])
    added = sorted(s for s in built if s not in ref)

    print(f"reference symbols : {len(ref)}")
    print(f"built symbols     : {len(built)}")
    print(f"identical         : {len(ref) - len(missing) - len(changed)}")
    print(f"missing in build  : {len(missing)}")
    print(f"changed CRC/type  : {len(changed)}")
    print(f"only in build     : {len(added)}")

    for s in missing:
        print(f"MISSING  {s}  ref={ref[s]}")
    for s in changed:
        print(f"CHANGED  {s}  ref={ref[s]}  built={built[s]}")
    for s in added:
        print(f"ADDED    {s}  built={built[s]}")

    if missing or changed:
        print("RESULT: INCOMPATIBLE - do not flash")
        return 1
    print("RESULT: COMPATIBLE - every reference symbol matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
