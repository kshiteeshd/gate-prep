"""Compiler-checked C output for question generators.

run(src) compiles a complete C program with clang and returns what it prints. Results are cached in content/c_cache.json
(keyed by the program text), so building the question pack on a machine without a compiler still works for every program
that was run before. Assumes the usual GATE model: 32-bit int, 8-byte double, 8-byte pointers on this host; generators
avoid `long` and anything else whose size differs between platforms.
"""
import atexit
import hashlib
import json
import os
import subprocess
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(_HERE, "c_cache.json")
HEAD = "#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <stdint.h>\n#include <limits.h>\n"
_c = None
_dirty = False


def _load():
    global _c
    if _c is None:
        try:
            _c = json.load(open(CACHE, encoding="utf-8"))
        except (OSError, ValueError):
            _c = {}
    return _c


@atexit.register
def _save():
    if _dirty and _c is not None:
        json.dump(_c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def run(src, pre="", timeout=6):
    """src = statements placed in main(); pre = globals/functions/types placed before main. Returns stdout (str)."""
    global _dirty
    prog = HEAD + pre + ("\n" if pre else "") + "int main(void) {\n" + src + "\n    return 0;\n}\n"
    c = _load()
    k = hashlib.sha1(prog.encode()).hexdigest()
    if k in c:
        return c[k]
    with tempfile.TemporaryDirectory() as d:
        f, exe = os.path.join(d, "p.c"), os.path.join(d, "p.exe")
        open(f, "w").write(prog)
        r = subprocess.run(["clang", "-w", "-O0", "-std=c11", f, "-o", exe], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("C compile failed:\n" + r.stderr[:600] + "\n" + prog)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=timeout)
        if r.returncode:
            raise RuntimeError("C program failed (%d):\n%s" % (r.returncode, prog))
        out = r.stdout
    c[k] = out
    _dirty = True
    return out


def show(src, pre=""):
    """The code a student sees: the program body, without includes."""
    return ("```c\n" + (pre + "\n\n" if pre else "") + "int main(void) {\n" + "\n".join("    " + l if l.strip() else l for l in src.strip("\n").split("\n")) + "\n}\n```")
