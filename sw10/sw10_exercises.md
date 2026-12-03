# SW10 · Exercise sheet: comprehension & lambda

**Sheet:** `exercises.pdf` ("Exercise Sheet SW10") · **Theory:** [SW10 notes](sw10_short_expressions.md)
**Code:** [exercise/sw10_exercises.ipynb](exercise/sw10_exercises.ipynb) · [exercise/comp_lambda_i_solution.py](exercise/comp_lambda_i_solution.py) · [exercise/comp_lambda_ii_solution.py](exercise/comp_lambda_ii_solution.py)

Both official solution files are in [`exercise/`](exercise/). Everything below was run on Python 3.13 and matches them. Solutions are collapsed, try the task first.

---

## Exercise 1: comprehension & lambda

Where not specified, solve the following problems once with for-loops and once with list-comprehension. Use the following lists:

```python
nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
primes = [1, 2, 3, 5, 7, 11, 13, 17, 19, 23]
```

> The sheet's `primes` list starts with **1**, which is not a prime number. It changes the answer to task 4, where every nested list then begins with 1. Use the list as given so your output matches the official solution, but do not carry that definition into anything else.

**Task 1:** Save all the even elements from `nums` into a new list.

**Task 2:** Calculate the square of each element in the list `nums`.

**Task 3:** Calculate the square of each element in the list `nums` by applying a lambda function on the list (using map function).

**Task 4:** Create nested lists comprising all lower prime numbers up to the given number in `nums`.

<details>
<summary>Solution</summary>

**Task 1, even elements.**

```python
my_list = []
for n in nums:
    if not n % 2:
        my_list.append(n)
```

```python
my_list = [elem for elem in nums if elem % 2 == 0]
```

```
[2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
```

The `if` sits **after** the `for`, so it is a filter and the output is shorter than the input. There is no `else`, and there cannot be one.

The two conditions are the same test written two ways. `not n % 2` leans on `0` being falsy, `elem % 2 == 0` says it outright. The second is the one to write.

**Task 2, squares.**

```python
my_list = []
for n in nums:
    my_list.append(n*n)
```

```python
my_list = [elem**2 for elem in nums]
```

```
[1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144, 169, 196, 225, 256, 289, 324, 361, 400]
```

No condition, so the output has exactly as many elements as the input.

**Task 3, the same thing with map and a lambda.**

```python
my_list = list(map(lambda x: x**2, nums))
```

```
[1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144, 169, 196, 225, 256, 289, 324, 361, 400]
```

Identical to task 2's result, which is the point of setting both: `map(f, xs)` and `[f(x) for x in xs]` do the same job.

**The `list()` is not optional.** `map` returns a lazy iterator. Without the cast you get `<map object at 0x…>`, and the iterator is exhausted after one pass, so a second `list()` on the same object returns `[]`.

Which to prefer: the comprehension, in almost every case. `map` only reads better when you already have a named function to pass (`map(str.upper, words)`), since `[str.upper(w) for w in words]` repeats the name. With a lambda, the comprehension is shorter and avoids the cast.

**Task 4, nested lists of lower primes.**

```python
my_list = []
for n in nums:
    p_list = []
    for p in primes:
        if p <= n:
            p_list.append(p)
    my_list.append(p_list)
```

```python
my_list = [[p for p in primes if p <= n] for n in nums]
```

```
[[1], [1, 2], [1, 2, 3], [1, 2, 3], [1, 2, 3, 5], [1, 2, 3, 5], [1, 2, 3, 5, 7],
 [1, 2, 3, 5, 7], [1, 2, 3, 5, 7], [1, 2, 3, 5, 7], [1, 2, 3, 5, 7, 11],
 [1, 2, 3, 5, 7, 11], [1, 2, 3, 5, 7, 11, 13], [1, 2, 3, 5, 7, 11, 13],
 [1, 2, 3, 5, 7, 11, 13], [1, 2, 3, 5, 7, 11, 13], [1, 2, 3, 5, 7, 11, 13, 17],
 [1, 2, 3, 5, 7, 11, 13, 17], [1, 2, 3, 5, 7, 11, 13, 17, 19],
 [1, 2, 3, 5, 7, 11, 13, 17, 19]]
```

This is the **nested-return** form from the notes, not the flattened one. The inner brackets are what keep one list per element of `nums`:

```python
[[p for p in primes if p <= n] for n in nums]   # 20 lists
[p for n in nums for p in primes if p <= n]     # one flat list of 150 numbers
```

Read the outer comprehension first: for each `n`, build a list. The inner comprehension is the expression, and it is re-evaluated for every `n`.

Note 23 never appears, since `nums` stops at 20, and `p <= n` is inclusive, so 19 does appear in the last two lists.

</details>

## Exercise 2: counting characters

Use the following code snippet:

```python
import string
chars = string.ascii_lowercase
lorem = """Lorem ipsum dolor sit amet, consetetur sadipscing elitr, sed
diam nonumy eirmod tempor invidunt ut labore et dolore magna aliquyam erat,
sed diam voluptua. At vero eos et accusam et justo duo dolores et ea
rebum. Stet clita gubergren, no sea takimata sanctus est Lorem ipsum dolor
sit amet."""
```

**Task 1:** Use the map function to apply a lambda function for counting all characters in the text.

**Task 2:** Solve the same problem by means of a dictionary comprehension.

<details>
<summary>Solution</summary>

**Task 1, map.**

```python
count1 = dict(map(lambda x: (x, lorem.count(x)), chars))
print(count1)
print(count1["e"])
```

**Task 2, dictionary comprehension.**

```python
count2 = {k: v for (k, v) in map(lambda x: (x, lorem.count(x)), chars)}
print(count2)
print(count2["e"])
```

Both give `count1 == count2 → True` and `count1["e"] → 28`.

The six most frequent letters:

| Letter | Count |
|---|---|
| e | 28 |
| t | 25 |
| a | 21 |
| o | 21 |
| s | 17 |
| m | 16 |

and `f`, `h`, `w`, `x`, `z` never appear.

**How the lambda builds a dict.** The lambda returns a **tuple** `(char, count)`, so `map` produces a stream of pairs. `dict()` accepts any iterable of 2-tuples, which is what makes task 1 a one-liner.

**Task 2 as written still uses map.** The official solution keeps the `map` call and only wraps it in comprehension syntax, so the `{k: v for (k, v) in ...}` part is pure repackaging — it rebuilds a dict from pairs that were already pairs. The version that actually replaces `map` is shorter:

```python
count2 = {c: lorem.count(c) for c in chars}
```

Same result, and it is what "solve the same problem by means of a dictionary comprehension" is really asking for. Worth handing in both, with a line saying why.

**It is counting letters, not characters.** `chars` is `string.ascii_lowercase`, so only the 26 lowercase letters are looked up. The text contains four uppercase letters that are missed: **L** twice in "Lorem", **A** in "At", **S** in "Stet". The counts sum to **231** while the text holds **235** letters.

If case should not matter, fold it first:

```python
count3 = {c: lorem.lower().count(c) for c in chars}
```

which moves `l` from 9 to 11, `a` from 21 to 22 and `s` from 17 to 18.

**`str.count` is O(n) per call**, so this scans the whole text 26 times. Fine for a paragraph, wasteful for a book. The one-pass alternative is `collections.Counter(lorem)`, which also picks up spaces and punctuation, so filter it if you only want letters:

```python
from collections import Counter
count4 = {c: n for c, n in Counter(lorem.lower()).items() if c in chars}
```

Note this drops the letters with count 0, where the comprehension over `chars` keeps them at 0. Which behaviour you want depends on whether the result is a report or a lookup table.

</details>

---

## Notes for the exam

- Copying a variable copies the **reference**. Rebinding (`x = ...`) is private to that name, mutation (`x[0] = ...`) is visible through every name.
- `copy()` is shallow: new outer object, shared sub-objects. `copy.deepcopy()` goes all the way down.
- Passing a DataFrame to a function does not copy it, and `inplace=True` inside that function mutates the caller's frame.
- A lambda holds **one expression** and returns it. No statements, no `return` keyword.
- `map()` returns a lazy iterator, so wrap it in `list()` and remember it is single-use.
- `sort(key=...)` computes a sort value per element, it is not a comparator. Python's sort is stable.
- `@deco` above a `def` means exactly `name = deco(name)`.
- In a comprehension: `if` **after** the `for` filters, `if … else` **before** the `for` chooses a value. Only the first can shorten the output.
- Nested comprehension: `[[... for y in x] for x in ll]` keeps the structure, `[... for x in ll for y in x]` flattens it. The `for` clauses read in the same order as nested loops.
- There is **no tuple comprehension**. `(expr for i in t)` is a generator, use `tuple([...])`.
- `{k: v for ...}` is a dict comprehension, `{v for ...}` is a set comprehension. The colon is the difference.
- Duplicate keys in a dict comprehension silently keep the last value.
