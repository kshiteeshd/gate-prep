"""Post-processing shared by the Databases generators: no Python artefacts (None, {A} subscripts) may reach a question."""
import re

from content import kit

_NONE = re.compile(r"(?<![A-Za-z_])None(?![A-Za-z_])(?! of )")


def _sub(s):
    def rep(m):
        x = m.group(1).strip()
        return "_" + x if re.fullmatch(r"[A-Za-z0-9]+", x) else "_(" + x + ")"
    return re.sub(r"_\{([^{}]*)\}", rep, s)


def _clean(s, none=True):
    s = _sub(s)
    return _NONE.sub("NULL", s) if none else s


def install(module):
    def wrap(f):
        def g(r):
            q = f(r)
            q["text"] = _clean(q["text"])
            q["expl"] = _clean(q.get("expl", ""))
            q["options"] = [_clean(o, none=False) for o in q.get("options", [])]
            q["answer"] = [_clean(a, none=False) for a in q.get("answer", [])]
            return q
        g.__name__, g.__module__ = f.__name__, f.__module__
        return g
    for gen in kit.REG:
        if gen["f"].__module__ == module:
            gen["f"] = wrap(gen["f"])
