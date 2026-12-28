"""PDS data-structure question generators that need compiled C (linked lists) or small exact formulas."""
from content import clib
from content.g_pds_c import P, family, rr
from content.kit import nat

NODE = "struct node { int d; struct node *next; };\nstruct node *mk(int d, struct node *n) { struct node *p = malloc(sizeof *p); p->d = d; p->next = n; return p; }\n"
SHOW = "void show(struct node *h) { for (; h; h = h->next) printf(\"%d \", h->d); }\n"


def lst(r, n=None):
    n = n or rr(r, 4, 6)
    vals = [rr(r, 1, 9) for _ in range(n)]
    e = "NULL"
    for v in reversed(vals):
        e = "mk(%d, %s)" % (v, e)
    return e


def t_rev(r):
    return P(r, 'struct node *h = %s;\nh = rev(h);\nshow(h);' % lst(r), pre=NODE + SHOW + "struct node *rev(struct node *h) { struct node *p = NULL, *c = h, *n; while (c) { n = c->next; c->next = p; p = c; c = n; } return p; }",
             expl="Reversal flips each next pointer in one pass.")


def t_ins(r):
    k = rr(r, 0, 2)
    return P(r, 'struct node *h = %s;\nstruct node *q = h;\nfor (int i = 0; i < %d; i++) q = q->next;\nstruct node *p = mk(%d, NULL);\np->next = q->next;\nq->next = p;\nshow(h);' % (lst(r, 5), k, rr(r, 1, 9)), pre=NODE + SHOW,
             expl="Insert after q: set p->next first, then q->next.")


def t_del(r):
    k = rr(r, 0, 2)
    return P(r, 'struct node *h = %s;\nstruct node *q = h;\nfor (int i = 0; i < %d; i++) q = q->next;\nstruct node *t = q->next;\nq->next = t->next;\nfree(t);\nshow(h);' % (lst(r, 5), k), pre=NODE + SHOW,
             expl="Deleting the node after q relinks q to the node after the deleted one.")


def t_alt(r):
    return P(r, 'struct node *h = %s;\nint s = 0, k = 0;\nfor (struct node *p = h; p; p = p->next, k++) if (k %% 2 == 0) s += p->d; else s -= p->d;\nprintf("%%d", s);' % lst(r, rr(r, 4, 7)), pre=NODE, expl="Alternate signs along the list.")


def t_moveend(r):
    return P(r, 'struct node *h = %s;\nstruct node *p = h;\nwhile (p->next->next) p = p->next;\nstruct node *l = p->next;\np->next = NULL;\nl->next = h;\nh = l;\nshow(h);' % lst(r, 5), pre=NODE + SHOW, expl="The last node is detached and made the new head.")


family("Singly Linked Lists", "Reversal and pointer surgery", [t_rev, t_ins, t_del, t_moveend], n=45, diff="medium", marks=2)
family("Singly Linked Lists", "Traversal and counting", [t_alt, t_rev, t_ins], n=36, diff="easy")


def t_circ(r):
    n = rr(r, 3, 8)
    return P(r, 'struct node *a = mk(1, NULL), *t = a;\nfor (int i = 2; i <= %d; i++) { t->next = mk(i, NULL); t = t->next; }\nt->next = a;\nstruct node *p = t->next; int n = 1;\nwhile (p != t) { p = p->next; n++; }\nprintf("%%d", n);' % n, pre=NODE, expl="Walk from the head until the tail is reached.")


def t_floyd(r):
    a, c = rr(r, 0, 5), rr(r, 2, 6)
    return P(r, 'int tail = %d, cyc = %d;\nint s = 0, f = 0, steps = 0;\ndo {\n    s = s < tail ? s + 1 : tail + (s - tail + 1) %% cyc;\n    for (int k = 0; k < 2; k++) f = f < tail ? f + 1 : tail + (f - tail + 1) %% cyc;\n    steps++;\n} while (s != f);\nprintf("%%d", steps);' % (a, c),
             ask="A list has a tail of %d nodes followed by a cycle of %d nodes (positions 0..tail+cycle-1; the last node links back to position `tail`). The program moves a slow pointer one step and a fast pointer two steps from position 0 until they meet. What does it print (the number of rounds)?" % (a, c), expl="Simulate both pointers until they coincide.")


def t_dll(r):
    n = rr(r, 3, 6)
    k = rr(r, 1, n - 2)
    return P(r, 'int d[%d], nx[%d], pv[%d];\nfor (int i = 0; i < %d; i++) { d[i] = i * 10; nx[i] = i + 1 < %d ? i + 1 : -1; pv[i] = i - 1; }\nint x = %d;\nnx[pv[x]] = nx[x];\npv[nx[x]] = pv[x];\nint c = 0;\nfor (int i = 0; i != -1; i = nx[i]) c += d[i];\nprintf("%%d", c);' % (n, n, n, n, n, k),
             ask="A doubly linked list is stored in arrays (index -1 means none). Node x is unlinked by the two assignments shown. What does the program print (the sum of the values still reachable from node 0)?", expl="Unlinking node x leaves the other nodes reachable.")


def t_ops(r):
    kind = r.choice(["ins", "del", "sizes"])
    if kind == "ins":
        return nat(r, "How many pointer assignments are needed to insert a new node between two adjacent nodes of a doubly linked list (not at either end)?", 4, "p->next, p->prev, q->next->prev and q->next.")
    if kind == "del":
        return nat(r, "How many pointer assignments unlink a known interior node from a doubly linked list (not counting free)?", 2, "x->prev->next = x->next and x->next->prev = x->prev.")
    n = rr(r, 10, 200)
    return nat(r, "A doubly linked list node holds a 4-byte int and two 8-byte pointers (no padding assumed). How many bytes do %d nodes occupy?" % n, 20 * n, "4 + 8 + 8 = 20 bytes per node.")


family("Advanced Linked Lists", "Doubly and circular lists", [t_circ, t_floyd, t_dll, t_ops], n=45, diff="medium", marks=2)


def t_cq(r):
    N = rr(r, 5, 16)
    f, rear = rr(r, 0, N - 1), rr(r, 0, N - 1)
    kind = r.choice(["count", "full", "cap", "next"])
    if kind == "count":
        return nat(r, "A circular queue of size %d has front = %d and rear = %d (rear is the index of the last item; the queue is not empty). How many items does it hold if front <= rear is read as (rear - front + 1) mod %d?" % (N, f, rear, N), (rear - f) % N + 1, "Use (rear - front) mod N + 1.")
    if kind == "full":
        return nat(r, "A circular array queue of size %d uses front == rear to mean empty and keeps no counter. What is the maximum number of items it can hold?" % N, N - 1, "One slot must stay free.")
    if kind == "cap":
        e = rr(r, N // 2, N - 1)
        d = rr(r, 1, e)
        return nat(r, "After %d enqueues and %d dequeues on an empty circular queue of size %d (no overflow), how many items remain?" % (e, d, N), e - d, "enqueues minus dequeues.")
    return nat(r, "In a circular queue of size %d, rear is %d. What is rear after one more enqueue, computed as (rear + 1) %% %d?" % (N, rear, N), (rear + 1) % N, "Wrap around with the modulus.")


family("Queues", "Circular queue arithmetic", [t_cq], n=40, diff="easy")


def t_arr(r):
    kind = r.choice(["ins", "tri", "sym", "amort"])
    if kind == "ins":
        n, p = rr(r, 8, 40), rr(r, 1, 7)
        return nat(r, "An array holds %d items. How many items must be shifted to insert a new item at position %d (positions numbered from 1)?" % (n, p), n - p + 1, "Items p through n move one place.")
    if kind == "tri":
        n, i = rr(r, 6, 15), rr(r, 3, 8)
        j = rr(r, 1, i)
        return nat(r, "A lower-triangular %d x %d matrix (indexes from 1) is stored row by row without its zeros. At which 1-D position (from 1) is A[%d][%d]?" % (n, n, i, j), i * (i - 1) // 2 + j, "position = i(i - 1)/2 + j.")
    if kind == "sym":
        n = rr(r, 4, 30)
        return nat(r, "How many cells are needed to store a symmetric %d x %d matrix keeping one triangle and the diagonal?" % (n, n), n * (n + 1) // 2, "n(n + 1)/2.")
    k = rr(r, 3, 7)
    return nat(r, "A dynamic array of initial capacity 1 doubles when full. How many element copies happen in total while appending %d items? (copy on each doubling)" % (2 ** k), 2 ** k - 1, "1 + 2 + 4 + ... + 2^(k-1).")


family("Data Structure Fundamentals", "Array representation", [t_arr], n=40, diff="easy")
