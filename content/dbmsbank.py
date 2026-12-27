"""Statement banks for the Databases question sets: 'which statement is true / false' questions drawn from lists of checked facts.
   Every fact carries its own reason, so each question explains why the right answer is right and why one wrong option fails."""
import sys

from content import kit


def facts(S, topic, sub, about, true, false, n=None, diff="medium", marks=1):
    """true / false: lists of (statement, reason). Registers one generator that mixes both directions."""
    n = n or len(true) + len(false)

    def f(r):
        if r.random() < 0.55:
            (a, wa), rest = r.choice(true), r.sample(false, 3)
            text = "Which of the following statements about %s is TRUE?" % about
            expl = "%s %s. The statement \"%s\" is false: %s" % (wa.rstrip("."), "", rest[0][0].rstrip("."), rest[0][1].rstrip(".") + ".")
            return kit.mcq(r, text, a, [x[0] for x in rest], expl.replace(" . ", ". "))
        (a, wa), rest = r.choice(false), r.sample(true, 3)
        text = "Which of the following statements about %s is FALSE?" % about
        expl = "%s is false: %s. The statement \"%s\" is true: %s" % (a.rstrip("."), wa.rstrip(".") + ".", rest[0][0].rstrip("."), rest[0][1].rstrip(".") + ".")
        return kit.mcq(r, text, a, [x[0] for x in rest], expl)
    f.__name__ = "facts_" + sub.lower().replace(" ", "_").replace("&", "and").replace("'", "").replace("-", "_").replace(",", "")[:40]
    f.__module__ = sys._getframe(1).f_globals["__name__"]
    kit.REG.append(dict(subject=S, topic=topic, sub=sub, n=n, diff=diff, marks=marks, f=f, name=f.__name__))
    return f
