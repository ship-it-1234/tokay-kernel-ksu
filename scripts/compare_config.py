#!/usr/bin/env python3
"""Compare the built kernel config with the config read from the phone.

The only differences allowed are the KernelSU options (CONFIG_KSU*).
Anything else means the build does not match the phone's kernel.

Exit code 0 = only allowed differences, 1 = unexpected differences.
"""
import re
import sys

SET = re.compile(r"^(CONFIG_[A-Za-z0-9_]+)=(.*)$")
UNSET = re.compile(r"^# (CONFIG_[A-Za-z0-9_]+) is not set$")
ALLOWED_PREFIXES = ("CONFIG_KSU",)


def load(path):
    cfg = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            m = SET.match(line)
            if m:
                cfg[m.group(1)] = m.group(2)
                continue
            m = UNSET.match(line)
            if m:
                cfg[m.group(1)] = "n"
    return cfg


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: compare_config.py <phone.config> <built.config>")
    phone, built = load(sys.argv[1]), load(sys.argv[2])

    keys = sorted(set(phone) | set(built))
    allowed, unexpected = [], []
    for k in keys:
        a, b = phone.get(k, "<absent>"), built.get(k, "<absent>")
        if a == b:
            continue
        (allowed if k.startswith(ALLOWED_PREFIXES) else unexpected).append((k, a, b))

    print(f"phone options : {len(phone)}")
    print(f"built options : {len(built)}")
    print(f"allowed diffs : {len(allowed)}")
    print(f"other diffs   : {len(unexpected)}")
    for k, a, b in allowed:
        print(f"ALLOWED     {k}: phone={a} built={b}")
    for k, a, b in unexpected:
        print(f"UNEXPECTED  {k}: phone={a} built={b}")

    if unexpected:
        print("RESULT: CONFIG DIFFERS from the phone beyond KernelSU options")
        return 1
    print("RESULT: CONFIG MATCHES the phone (only KernelSU options added)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
