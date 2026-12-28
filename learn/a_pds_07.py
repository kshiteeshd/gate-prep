"""C Programming and Data Structures · Module 7: Linear Data Structures (chapters 31-35)."""
from content import clib
from learn import Ex
from learn.author import Author

A = Author("PDS")
A.section("7. Linear Data Structures")


def out(body, pre=""):
    return clib.run(body, pre).strip()


NODE = "struct node { int d; struct node *next; };\n"
BUILD = NODE + "struct node *mk(int d, struct node *n) { struct node *p = malloc(sizeof *p); p->d = d; p->next = n; return p; }\n"

# =============================================================================================== 7.1
A.chapter("Data Structure Fundamentals", "7.1 Data Structure Fundamentals")

A.lesson("pds-ds-basics", "Abstract data types, linear structures and array representation",
         key="A data structure organises data so that chosen operations are fast. An abstract data type (ADT) says what operations exist and what they mean, not how they are stored. Arrays store items contiguously and give O(1) access by index, but inserting or deleting in the middle costs O(n) shifts.",
         analogy=("📦", "A menu versus a kitchen", "The ADT is the menu: it promises dishes and what they are, not how they are cooked. The data structure is the kitchen that makes them. Two kitchens can serve the same menu with different speed."),
         defs=[("Abstract data type", "A specification of a set of values and the operations on them, independent of how they are implemented."),
               ("Linear data structure", "A structure whose elements form a sequence in which each has one predecessor and one successor, except the ends."),
               ("Static versus dynamic structure", "A static structure has a fixed size set before use; a dynamic structure grows and shrinks while the program runs."),
               ("Time complexity of an operation", "The number of basic steps an operation takes as a function of the number of stored items n.")],
         parts=[dict(h="Classification", md="""| Structure | Kind | Size |
|---|---|---|
| array, string | linear | static |
| linked list, stack, queue, deque | linear | dynamic (list) or bounded (array version) |
| tree, graph, heap | non-linear (hierarchical or networked) | dynamic |
| hash table | associative, keyed | dynamic with rehashing |

The **ADTs** met in GATE are the list, stack (push, pop, top), queue (enqueue, dequeue), deque, priority queue (insert, extract-min or max), dictionary (insert, search, delete), and set. The same ADT can be built several ways: a stack on an array or on a linked list, a priority queue on a sorted array or a heap."""),
                dict(h="Array representation and its costs", md="""For a list of n items in an array of capacity c:

| Operation | Cost | Reason |
|---|---|---|
| access `a[i]` | O(1) | address arithmetic |
| search, unsorted | O(n) | scan |
| search, sorted | O(log n) | binary search |
| insert at end (room left) | O(1) | write at index n |
| insert at position i | O(n - i) | shift later items right |
| delete at position i | O(n - i) | shift later items left |

A **dynamic array** doubles its capacity when full, so n appends cost O(n) in total: **amortised O(1)** per append. A sparse matrix with few non-zero entries can be stored as triples (row, column, value) to save space; a symmetric or triangular matrix needs only n(n + 1)/2 cells."""),
                dict(h="Comparing representations", md="""Choose by the operation that dominates. An array wins for random access and tight memory; a linked list wins for frequent insertion and deletion at known positions, at the price of one pointer per node and no random access. Costs are quoted as worst case unless the question says average.

Array of n items stored in a **triangular matrix** layout: the element `A[i][j]` of a lower-triangular matrix (i >= j, rows and columns from 1) is stored at position `i(i - 1)/2 + j` in a 1-D array, a formula frequently asked.""")],
         examples=[Ex("Insertion shifts", "An array holds 10 items. How many items must be moved to insert a new item at position 3 (items numbered from 1)?", ["Items 3 to 10 must move one place right.", "10 - 3 + 1 = 8 moves."], "**8**", verify=lambda: 10 - 3 + 1),
                   Ex("Triangular storage", "A lower-triangular 6 x 6 matrix (indices from 1) is stored row by row without the zeros. At which 1-D position is `A[5][3]`?", ["Rows before row 5 hold 1 + 2 + 3 + 4 = 10 items.", "Position = 10 + 3 = 13."], "**13**", verify=lambda: 5 * 4 // 2 + 3),
                   Ex("Symmetric storage size", "How many cells are needed to store a symmetric 20 x 20 matrix keeping only one triangle including the diagonal?", ["n(n + 1)/2 with n = 20.", "20 x 21 / 2 = 210."], "**210**", verify=lambda: 20 * 21 // 2),
                   Ex("Amortised appends", "A dynamic array starts with capacity 1 and doubles when full. How many element copies happen, in total, while appending 16 items?", ["Doublings happen when size is 1, 2, 4, 8, copying that many items.", "1 + 2 + 4 + 8 = 15 copies."], "**15**", verify=lambda: 1 + 2 + 4 + 8)],
         traps=[("Quoting insertion as O(1)", "Insertion in the middle of an array is O(n) because of shifting."),
                ("Mixing ADT and implementation", "A stack is an ADT; array and list are implementations."),
                ("Amortised versus worst case", "One append can cost O(n), but n appends cost O(n) in total."),
                ("Off-by-one in triangular formulas", "Check the indexing base, 0 or 1, before applying i(i - 1)/2 + j.")],
         quick=[("Which is NOT an ADT?", ["stack", "queue", "linked list node layout in memory", "priority queue"], 2, "A memory layout is an implementation."),
                ("Deleting the first element of an array of n items costs", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 2, "Every other item shifts left."),
                ("Random access is O(1) for", ["linked lists", "arrays", "both", "neither"], 1, "Arrays compute addresses directly."),
                ("A symmetric n x n matrix needs only", ["n cells", "n^2", "n(n + 1)/2", "2n"], 2, "One triangle plus the diagonal.")],
         summary=["An ADT specifies operations; a data structure implements them.", "Arrays give O(1) access and O(n) insert or delete in the middle.", "A dynamic array has amortised O(1) append by doubling.", "Linear structures have a sequence order; trees and graphs are non-linear.", "Triangular and symmetric matrices can be stored in n(n + 1)/2 cells."],
         subs=["Concepts", "Array representation"], weight=2)

# =============================================================================================== 7.2
A.chapter("Singly Linked Lists", "7.2 Singly Linked Lists")

A.lesson("pds-ll-singly", "Nodes, traversal, insertion, deletion and reversal",
         key="A singly linked list is a chain of nodes, each holding a value and a pointer to the next node; the list is reached through a head pointer and ends at NULL. Operations at the head take O(1); search, and any operation needing the previous node, takes O(n). The art lies in updating pointers in the right order.",
         analogy=("🚂", "Train carriages", "Each carriage is coupled only to the one behind it. To add one in the middle you first couple the new carriage to the rest of the train, and only then uncouple the old link; otherwise the back half is lost."),
         defs=[("Node", "A block holding a data value and a pointer to the next block in the list."),
               ("Head pointer", "A pointer to the first node, which is the only way to reach the list; NULL means the list is empty."),
               ("Traversal", "Visiting each node in order by following next pointers from the head until NULL."),
               ("List reversal", "Rearranging the next pointers so that the last node becomes the first, done in one pass with three pointers.")],
         parts=[dict(h="The node and the basic operations", md="""```c
struct node { int d; struct node *next; };

struct node *push(struct node *h, int d) {       /* insert at head: O(1) */
    struct node *p = malloc(sizeof *p);
    p->d = d;  p->next = h;  return p;
}
int length(struct node *h) { int n = 0; for (; h; h = h->next) n++; return n; }
```

Insertion **after** a known node `q`: `p->next = q->next; q->next = p;` (order matters: reversing the two lines loses the tail). Insertion at the end needs a walk to the last node, O(n) unless a tail pointer is kept. A function that may change the head must return the new head or take a pointer to the head pointer."""),
                dict(h="Deletion and search", md="""To delete the node after `q`: `t = q->next; q->next = t->next; free(t);`. To delete a given node `x` you need its **predecessor**, found by a walk, so deletion by value is O(n). The head is a special case: `h = h->next`. A neat way to treat it uniformly is a **pointer to the link** (`Link *pp = &head;`) which walks the links themselves:

```c
typedef struct node *Link;
Link *pp = &head;
while (*pp && (*pp)->d != x) pp = &(*pp)->next;
if (*pp) { struct node *t = *pp; *pp = t->next; free(t); }
```

Searching an unsorted list is O(n); even a sorted list needs O(n) because there is no random access, so binary search does not apply."""),
                dict(h="Reversal and typical exam code", md="""Reversal keeps three pointers: `prev`, `cur`, `next`.

```c
struct node *rev(struct node *h) {
    struct node *prev = NULL, *cur = h, *nx;
    while (cur) { nx = cur->next; cur->next = prev; prev = cur; cur = nx; }
    return prev;
}
```

It runs in O(n) time and O(1) extra space, turning 1, 2, 3 into 3, 2, 1. Recursive versions use O(n) stack. Typical exam questions ask what a short function does to a list (reverse, remove duplicates, swap pairs, move the last node to the front), or which pointer assignment is wrong. Draw boxes and arrows and execute the assignments one at a time.""")],
         examples=[Ex("Insert at the head", "What is printed?\n```c\nstruct node *h = NULL;\nfor (int i = 1; i <= 4; i++) h = mk(i, h);\nfor (struct node *p = h; p; p = p->next) printf(\"%d \", p->d);\n```", ["Each new node goes in front, so the order is reversed.", "The list reads 4 3 2 1."], "**4 3 2 1**", verify=lambda: out('struct node *h = NULL; for (int i = 1; i <= 4; i++) h = mk(i, h); for (struct node *p = h; p; p = p->next) printf("%d ", p->d);', BUILD)),
                   Ex("Reverse a list", "After `h = rev(h)` on the list 1 -> 2 -> 3 -> 4, what does the list print?", ["The pointers reverse in one pass.", "The new head is 4: 4 3 2 1."], "**4 3 2 1**", verify=lambda: out('struct node *h = mk(1, mk(2, mk(3, mk(4, NULL)))); h = rev(h); for (struct node *p = h; p; p = p->next) printf("%d ", p->d);', BUILD + 'struct node *rev(struct node *h) { struct node *prev = NULL, *cur = h, *nx; while (cur) { nx = cur->next; cur->next = prev; prev = cur; cur = nx; } return prev; }')),
                   Ex("Wrong order of assignments", "A new node p is to be inserted after q in 1 -> 2 -> 3 with q at 2. The code runs `q->next = p; p->next = q->next;`. What does the list now look like from the head?", ["After q->next = p, q points to p.", "Then p->next = q->next sets p->next to p itself: a cycle; node 3 is lost."], "**1 -> 2 -> p -> p ... (a cycle; 3 is lost)**", verify=lambda: "cycle"),
                   Ex("Delete by pointer to link", "What is printed after removing the node with value 3 from 1 -> 3 -> 3 -> 5 using the pointer-to-link method (only the first match is removed)?", ["The first 3 is unlinked; the second 3 stays.", "The list reads 1 3 5."], "**1 3 5**", verify=lambda: out('struct node *h = mk(1, mk(3, mk(3, mk(5, NULL)))); typedef struct node *Link; Link *pp = &h; while (*pp && (*pp)->d != 3) pp = &(*pp)->next; if (*pp) { struct node *t = *pp; *pp = t->next; free(t); } for (struct node *p = h; p; p = p->next) printf("%d ", p->d);', BUILD))],
         traps=[("Losing the tail", "Set p->next before changing q->next when inserting after q."),
                ("Forgetting the head case", "Deleting or inserting before the first node changes head."),
                ("Dereferencing NULL at the end", "Check p != NULL before p->next."),
                ("Passing the head by value", "A function that changes the head must return it or take a pointer to it.")],
         quick=[("Inserting at the head of a singly linked list takes", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 0, "Only two pointers change."),
                ("To delete a given node (not the head) in a singly list you need its", ["successor only", "predecessor", "tail", "length"], 1, "The predecessor's next must be changed."),
                ("Reversing a singly list iteratively uses extra space", ["O(n)", "O(1)", "O(log n)", "O(n^2)"], 1, "Three pointers."),
                ("Binary search on a sorted singly linked list takes", ["O(log n)", "O(n)", "O(1)", "O(n log n)"], 1, "There is no random access.")],
         summary=["A node holds a value and a next pointer; the list is reached through the head and ends at NULL.", "Insertion and deletion at the head are O(1); search and deletion by value are O(n).", "Insert after q: set p->next = q->next first, then q->next = p.", "Reversal needs three pointers, O(n) time and O(1) space.", "Functions that may change the head return it or take a pointer to the head pointer."],
         subs=["List operations", "Reversal and pointer surgery"], weight=5)

# =============================================================================================== 7.3
A.chapter("Advanced Linked Lists", "7.3 Advanced Linked Lists")

A.lesson("pds-ll-advanced", "Doubly and circular lists, cycle detection and operation costs",
         key="A doubly linked list adds a prev pointer so a node can be removed in O(1) when its address is known. A circular list links the last node back to the first. Floyd's slow and fast pointers detect a cycle in O(n) time and O(1) space, and can also find the middle of a list.",
         analogy=("🎡", "A Ferris wheel versus a ladder", "A ladder has two ends. A Ferris wheel has none: if you keep climbing you come round again. Two riders moving at different speeds on a wheel must eventually meet, but on a ladder the faster one just reaches the top."),
         defs=[("Doubly linked list", "A list in which each node has pointers to both its next and its previous node."),
               ("Circular linked list", "A list whose last node points back to the first instead of to NULL."),
               ("Sentinel node", "A dummy node placed at the head or tail so that insertions and deletions need no special case for the ends."),
               ("Floyd cycle detection", "A method using a slow pointer that moves one step and a fast pointer that moves two, which meet if and only if the list has a cycle.")],
         parts=[dict(h="Doubly and circular variants", md="""```c
struct dnode { int d; struct dnode *prev, *next; };
```

To insert `p` after `q`: `p->next = q->next; p->prev = q; if (q->next) q->next->prev = p; q->next = p;` (four assignments plus the end check). To delete a node `x`: `x->prev->next = x->next; x->next->prev = x->prev; free(x);`, which is O(1) given x, unlike the singly case. The price is an extra pointer per node and more assignments to keep consistent.

In a **circular** list a tail pointer gives O(1) insertion at both ends: the head is `tail->next`. Traversal ends when the pointer returns to the starting node, not at NULL. A list with one node points to itself."""),
                dict(h="Cycle detection", md="""**Floyd's algorithm:** start `slow = fast = head`; repeat `slow = slow->next; fast = fast->next->next` while `fast && fast->next`. If they ever meet there is a cycle; if `fast` reaches NULL there is none. It uses O(1) space, compared with O(n) for storing visited nodes.

If the list has a tail of length `a` before a cycle of length `c`, the pointers meet inside the cycle after `a + k` steps of slow for some k < c. Restarting one pointer at the head and moving both one step at a time makes them meet at the **start of the cycle**. The same two-pointer idea finds the **middle** node: when fast reaches the end, slow is at the middle."""),
                dict(h="Operation cost table", md="""| Operation | Array | Singly list | Doubly list | Circular with tail |
|---|---|---|---|---|
| access by index | O(1) | O(n) | O(n) | O(n) |
| insert at head | O(n) | O(1) | O(1) | O(1) |
| insert at tail | O(1) | O(n), O(1) with tail | O(1) with tail | O(1) |
| delete a known node | O(n) | O(n) (predecessor) | O(1) | O(n) |
| search | O(n) | O(n) | O(n) | O(n) |
| extra space per item | 0 | 1 pointer | 2 pointers | 1 pointer |

Quote worst-case costs and say which pointers are available; many answers change when a tail pointer exists.""")],
         examples=[Ex("Cycle meeting", "A list has a tail of 3 nodes and then a cycle of 4 nodes. Do slow and fast meet, and after how many moves of slow if both start at the head and fast moves 2?", ["They meet inside the cycle. Slow after t steps is at position t, fast at 2t; both are in the cycle when t >= 3.", "They coincide when 2t - t = t is a multiple of 4 and t >= 3: t = 4."], "**yes; after 4 moves**", verify=lambda: next(t for t in range(3, 50) if t % 4 == 0)),
                   Ex("Find the middle", "A list has 9 nodes. Which node (counting from 1) does slow point to when fast stops?", ["Fast moves 2 per step; after 4 steps it is at node 9 and cannot move on.", "Slow has moved 4 steps: node 5."], "**5**", verify=lambda: 5),
                   Ex("Doubly list deletion", "How many pointer assignments are needed to delete a node x that is neither first nor last in a doubly linked list, not counting the free call?", ["x->prev->next = x->next.", "x->next->prev = x->prev: 2 assignments."], "**2**", verify=lambda: 2),
                   Ex("Count the nodes of a circular list", "A circular singly linked list has a tail pointer `t`. How many nodes does this loop visit, given 6 nodes?\n```c\nstruct node *p = t->next; int n = 1;\nwhile (p != t) { p = p->next; n++; }\n```", ["p starts at the head, which is t->next.", "It stops at t after visiting every node: n = 6."], "**6**", verify=lambda: out('struct node *a = mk(1, NULL), *t = a; for (int i = 2; i <= 6; i++) { t->next = mk(i, NULL); t = t->next; } t->next = a; struct node *p = t->next; int n = 1; while (p != t) { p = p->next; n++; } printf("%d", n);', BUILD))],
         traps=[("Forgetting an end check", "Inserting after the last node of a doubly list must not dereference q->next."),
                ("Infinite loop on a circular list", "Stop when you return to the start; NULL never appears."),
                ("Assuming Floyd needs O(n) memory", "It needs two pointers only."),
                ("Deleting in a singly list in O(1)", "That requires the predecessor, or copying the next node's data into x.")],
         quick=[("Deleting a given node in a doubly linked list takes", ["O(1)", "O(log n)", "O(n)", "O(n^2)"], 0, "Both neighbours are reachable."),
                ("Floyd's algorithm detects a cycle using", ["O(n) extra space", "O(1) extra space", "O(log n) space", "a hash table"], 1, "Two pointers only."),
                ("In a circular list with only a tail pointer, insertion at the head is", ["O(1)", "O(n)", "impossible", "O(log n)"], 0, "The head is tail->next."),
                ("An extra cost of a doubly linked list over a singly one is", ["slower search", "one more pointer per node", "no deletion", "no traversal"], 1, "Each node also stores prev.")],
         summary=["A doubly linked list deletes a known node in O(1) at the cost of a prev pointer per node.", "A circular list's last node points to the first; a tail pointer gives O(1) at both ends.", "Floyd's slow and fast pointers detect a cycle in O(n) time and O(1) space.", "Fast reaching the end puts slow at the middle.", "Quote the cost table with the pointers you assume: head only, tail, doubly."],
         subs=["Cycle detection", "Doubly and circular lists"], weight=4)

# =============================================================================================== 7.4
A.chapter("Stacks", "7.4 Stacks")

A.lesson("pds-ds-stack", "Stack operations, expression conversion and evaluation",
         key="A stack is last in, first out: push adds to the top, pop removes the top, and both take O(1). An array implementation overflows when full and a pop on an empty stack underflows. Stacks drive recursion, bracket matching, and the conversion and evaluation of infix, prefix and postfix expressions.",
         analogy=("🥞", "A pile of plates", "You only add to or remove from the top. The last plate placed is the first one taken, so a pile reverses the order in which plates were stacked."),
         defs=[("Stack", "A last-in first-out collection in which insertion and removal both take place at the same end, called the top."),
               ("Overflow and underflow", "Overflow is a push onto a full stack; underflow is a pop from an empty stack."),
               ("Postfix notation", "An expression form with each operator written after its operands, needing no parentheses or precedence rules."),
               ("Stack permutation", "An output order that can be produced by pushing the inputs in sequence and popping at times of one's choosing.")],
         parts=[dict(h="Implementations", md="""```c
int st[100], top = -1;                 /* empty when top == -1 */
void push(int x) { if (top == 99) overflow(); else st[++top] = x; }
int  pop(void)   { if (top == -1) underflow(); else return st[top--]; }
```

Full means `top == MAX - 1`; empty means `top == -1` (when the first index is 0). On a **linked list**, push and pop work at the head, still O(1), and there is no fixed capacity. Two stacks can share one array, growing toward each other from both ends, so overflow occurs only when `top1 + 1 == top2`."""),
                dict(h="Postfix evaluation and infix conversion", md="""**Evaluate postfix** by scanning left to right: push operands; on an operator pop `b` then `a` (the second operand comes off first), push `a op b`. For `5 3 2 * + 4 -`: push 5, 3, 2; `*` gives 6; `+` gives 11; push 4; `-` gives 7.

**Infix to postfix:** scan; output operands; push operators, first popping any on the stack with higher or equal precedence (equal only for left-associative operators, so `^` is not popped by `^`); `(` is pushed and `)` pops to the matching `(`. At the end pop everything. So `a + b * c` becomes `a b c * +`, and `(a + b) * c` becomes `a b + c *`. The maximum stack depth during conversion is a favourite question."""),
                dict(h="Stack permutations and applications", md="""With inputs 1, 2, ..., n pushed in order, the number of different outputs a stack can produce is the **Catalan number** C(n) = (2n)! / ((n + 1)! n!): 5 for n = 3, 14 for n = 4. An output is **impossible** if it contains a pattern where a later element is output before an earlier one that was above it in the stack; for n = 3 the only impossible order is 3 1 2.

Other uses: matching brackets (push opening, pop on closing), the call stack, undoing actions, depth-first search, and converting recursion to loops.""")],
         examples=[Ex("Postfix evaluation", "Evaluate the postfix expression `6 2 3 + - 3 8 2 / + *`.", ["6 2 3 + gives 6 5, and - gives 6 - 5 = 1 (the first popped value is the right operand).", "Then 3 8 2 / gives 3 4, + gives 7, and * gives 1 x 7 = 7."], "**7**", verify=lambda: (6 - (2 + 3)) * (3 + 8 // 2)),
                   Ex("Infix to postfix", "Convert `a + b * c - d` to postfix.", ["Multiplication binds tighter: b c * first.", "Then a b c * + and finally the subtraction: a b c * + d -."], "**a b c * + d -**", verify=lambda: "a b c * + d -"),
                   Ex("Number of stack outputs", "How many different output permutations can a stack produce from inputs 1, 2, 3, 4 pushed in that order?", ["The count is the Catalan number C4 = (2 x 4)! / (5! x 4!).", "8! / (120 x 24) = 14."], "**14**", verify=lambda: 40320 // (120 * 24)),
                   Ex("Maximum depth", "What is the maximum number of operators on the stack while converting `a + b - c * d / e` (all left to right, * and / equal precedence) to postfix?", ["+ is pushed; - arrives, pops + (equal precedence) and waits alone.", "* sits above -, giving depth 2; / pops * and sits above -, again depth 2."], "**2**", verify=lambda: 2)],
         traps=[("Operand order on pop", "The first value popped is the right operand b, not the left."),
                ("Right associative ^", "An incoming ^ does not pop a ^ on the stack."),
                ("Overflow versus underflow", "Overflow is push on full; underflow is pop on empty."),
                ("Counting permutations as n!", "Only the Catalan number of orders is possible.")],
         quick=[("A stack follows", ["FIFO", "LIFO", "random", "priority"], 1, "Last in, first out."),
                ("The postfix form of a*(b+c) is", ["abc*+", "abc+*", "a*bc+", "ab+c*"], 1, "b c + first, then multiply with a."),
                ("Pop from an empty stack is called", ["overflow", "underflow", "deadlock", "starvation"], 1, "There is nothing to remove."),
                ("Which is not a possible stack output for input 1 2 3?", ["1 2 3", "3 2 1", "2 3 1", "3 1 2"], 3, "3 would have to leave with 1 below 2.")],
         summary=["Push and pop are O(1) at the top; overflow means push on full, underflow pop on empty.", "Postfix evaluation pops b then a for each operator and pushes a op b.", "Infix to postfix pops operators of higher or equal precedence; ^ is right associative.", "The number of stack outputs for n inputs is the Catalan number.", "Stacks implement recursion, bracket matching and depth-first search."],
         subs=["Expression evaluation", "Stack permutations"], weight=5)

# =============================================================================================== 7.5
A.chapter("Queues", "7.5 Queues")

A.lesson("pds-ds-queue", "Linear and circular queues, deques and priority queues",
         key="A queue is first in, first out: enqueue at the rear, dequeue at the front. A linear array queue wastes space as the front moves right. A circular queue reuses it with indexes taken modulo the capacity, and its full and empty tests need care because front equal to rear can mean either.",
         analogy=("🚏", "A bus queue", "People join at the back and leave from the front, in arrival order. A circular queue is a queue marked on a round track: when you reach the end of the track you simply continue from its start."),
         defs=[("Queue", "A first-in first-out collection in which items are added at the rear and removed from the front."),
               ("Circular queue", "An array queue whose front and rear indexes wrap around from the last position to the first using modulo arithmetic."),
               ("Deque", "A double-ended queue that allows insertion and deletion at both ends."),
               ("Priority queue", "A collection from which the element with the highest (or lowest) priority is removed first, regardless of arrival order.")],
         parts=[dict(h="Array queues and wrap-around", md="""A **linear** queue uses `front` and `rear`; after n enqueues the rear reaches the end even if early slots were freed, so it reports full too soon. In a **circular** queue of capacity `N`:

```c
rear = (rear + 1) % N;      /* enqueue */
front = (front + 1) % N;    /* dequeue */
```

With `front == rear` meaning empty, the queue can hold only **N - 1** items, because a completely full queue would look empty. The test for full is `(rear + 1) % N == front`. An alternative stores a count, which allows all N slots. The number of items with front and rear known is `(rear - front + N) % N`."""),
                dict(h="Variants and implementations", md="""A **linked** queue keeps a head (front) and tail (rear) pointer and has no fixed size: enqueue at the tail, dequeue at the head, both O(1). A queue can also be built from **two stacks**: push onto the input stack; on dequeue, if the output stack is empty, pour the whole input stack into it. Each item moves at most twice, so the amortised cost is O(1). A stack from two queues needs O(n) for one of the operations.

A **deque** supports insert and delete at both ends; an **input-restricted** deque allows insertion only at one end, an **output-restricted** one allows deletion only at one end."""),
                dict(h="Priority queues and applications", md="""A priority queue gives `insert` and `extract-min` (or max). Costs: unsorted array O(1) insert and O(n) extract; sorted array O(n) insert and O(1) extract; **binary heap** O(log n) for both (covered in Binary Heaps).

Queues appear in breadth-first search, CPU scheduling (the ready queue), buffering of input and output, and level-order traversal of trees. A queue reverses nothing: output order equals input order, unlike a stack.""")],
         examples=[Ex("Capacity of a circular queue", "A circular array queue of size 8 uses front == rear for empty and no counter. What is the most it can hold?", ["One slot must stay unused to tell full from empty.", "Capacity 8 - 1 = 7."], "**7**", verify=lambda: 8 - 1),
                   Ex("Items in a circular queue", "In a circular queue of size 10, front = 7 and rear = 2. How many items does it hold?", ["The count is (rear - front + N) mod N.", "(2 - 7 + 10) mod 10 = 5."], "**5**", verify=lambda: (2 - 7 + 10) % 10),
                   Ex("Queue from two stacks", "Items 1, 2, 3 are enqueued, then one dequeue, then 4 is enqueued and two dequeues are done, using two stacks with the pour-over rule. Which items come out?", ["First dequeue pours 1, 2, 3 and returns 1.", "Then 4 goes to the input stack; the next dequeues return 2 and 3 from the output stack."], "**1, then 2, 3**", verify=lambda: "1, then 2, 3"),
                   Ex("Trace a queue", "What is printed?\n```c\nint q[5], f = 0, r = 0;\nq[r++] = 1; q[r++] = 2; q[r++] = 3;\nf++;\nq[r++] = 4;\nprintf(\"%d %d\", q[f], r - f);\n```", ["After the dequeue, f = 1 and the front item is q[1] = 2.", "r = 4, so r - f = 3 items remain."], "**2 3**", verify=lambda: out('int q[5], f = 0, r = 0; q[r++] = 1; q[r++] = 2; q[r++] = 3; f++; q[r++] = 4; printf("%d %d", q[f], r - f);'))],
         traps=[("Full equals empty", "With front == rear for empty, a circular queue must leave one slot unused."),
                ("Forgetting the modulus", "Without % N the indexes run off the array."),
                ("Dequeue from the wrong end", "A queue removes from the front, not the rear."),
                ("Two stacks cost", "Pouring is amortised O(1), not O(n) per operation.")],
         quick=[("A queue follows", ["LIFO", "FIFO", "LILO only", "priority"], 1, "First in, first out."),
                ("The full test for a circular queue with one wasted slot is", ["rear == front", "(rear + 1) % N == front", "rear == N", "front == 0"], 1, "One step ahead of the rear would hit the front."),
                ("Which supports insertion and deletion at both ends?", ["queue", "stack", "deque", "heap"], 2, "That is a deque."),
                ("Dequeue and enqueue on a linked queue with head and tail pointers are", ["O(n) each", "O(1) each", "O(log n)", "O(n^2)"], 1, "Pointer updates only.")],
         summary=["A queue is FIFO: enqueue at the rear, dequeue at the front.", "A circular array queue wraps with % N and holds N - 1 items when front == rear means empty.", "The count is (rear - front + N) % N.", "A linked queue with head and tail pointers does both operations in O(1).", "A deque works at both ends; a priority queue removes the highest priority first."],
         subs=["Queues", "Circular queue arithmetic"], weight=5)
