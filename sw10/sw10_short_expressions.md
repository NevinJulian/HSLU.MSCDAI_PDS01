# SW10 · Short Expressions

**Date:** 2026-11-19, online
**Slides:** `sw10.short.fnc.pdf` (dated 18 Nov 2026) · **Exercises:** [SW10 exercise sheet](sw10_exercises.md)

Topics: deep vs shallow copy, lambda functions, decorators, list and dictionary comprehension.

> **The deck does not match the semester plan.** The plan lists SW10 as "Shallow vs. deep copy, lambda functions, list comprehensions, **type annotations**". The deck covers **decorators** in that slot and type annotations appear nowhere in it. Going by the deck.

## Contents

1. [Deep vs shallow copy](#1-deep-vs-shallow-copy)
2. [Lambda functions](#2-lambda-functions)
3. [Decorators](#3-decorators)
4. [List comprehension](#4-list-comprehension)
5. [Comprehension on tuple and dictionary](#5-comprehension-on-tuple-and-dictionary)
6. [Code from the lecture](#code-from-the-lecture)

---

## 1. Deep vs shallow copy

Python only has **objects** and **references** to them. Variables are always references to objects stored in memory in one or more storage cells.

Consequently, when copying a variable, we copy the **reference** to a particular object, not the object itself.

```python
>>> x = 98765.4321
>>> y = x
>>> id(x)
140434081955632
>>> id(y)
140434081955632
```

After copying, `x` and `y` share the same reference to one and the same object:

- `id(x) == id(y)`
- Assigning a new value to `x` means `x` gets a **new** reference, so `id(x) != id(y)`

That second point is why integers feel safe. `x = 2; y = x; x = 3` leaves `y` at **2**, not because numbers are copied but because `x = 3` rebinds `x` to a different object and never touches the one `y` points at.

### Mutation is the thing that leaks

As for integer values, this holds for all objects including sequences such as `list`, `tuple`, `set`, `dictionary` and sub-sequences.

> **Object mutation affects all copies, namely all variables referring to the same object.**

```python
>>> x = [99, 100, 101]
>>> y = x
>>> y[1] = 200
>>> x
[99, 200, 101]
```

The distinction that matters is **rebinding versus mutating**. `y = [1,2]` gives `y` a new object and leaves `x` alone. `y[1] = 200` reaches through the reference and changes the object both names point at. Only mutable types can be mutated, which is why this never bites you with `int`, `str` or `tuple`.

### copy() gives a new object, one level deep

To create a copy of a sequence object with a new reference (ie. id), sequence objects implement the `copy()` method.

- The method `copy()` is **only** available for **mutable** objects
- Immutable types like `int` or `str` provide no `copy()` method

```python
>>> x = [99, [1,2], 101]
>>> y = x.copy()
>>> id(x)
140434079124544
>>> id(y)
140434078906688
```

Copying a sequence results in two different objects, `id(x) != id(y)`.

Yet, copying a sequence returns a **shallow** copy of the object **only**. References to **sub-sequences** still remain the **same** and are affected by the same side-effect as when duplicating the reference by re-assignment `y = x`.

```
>>> help(list)
 |  copy(self, /)
 |      Return a shallow copy of the list.
```

Run the demo file and the two cases separate cleanly:

```python
a = [1, 2, [1, 2], 3]
b = a.copy()

a[2][0] = "z"     # mutates the shared inner list
b                 # -> [1, 2, ['z', 2], 3]   changed

a[0] = "z"        # replaces an element of the outer list only
b                 # -> [1, 2, ['z', 2], 3]   unchanged
```

The outer list was copied, so `a[0] = "z"` is invisible to `b`. The inner list was not copied, only its reference was, so `a[2][0] = "z"` shows up in both. One `copy()` call, two different behaviours depending on how deep you reach.

### deepcopy recurses

```python
import copy

a = [1, 2, [1, 2], 3]
b = copy.deepcopy(a)

a[0] = "z"
a[2][1] = "z"

a   # -> ['z', 2, [1, 'z'], 3]
b   # -> [1, 2, [1, 2], 3]
```

`copy.deepcopy()` walks the structure and rebuilds every mutable object it finds, so nothing is shared at any depth. It costs more and it handles cycles by keeping a memo of what it has already copied.

Rule of thumb: `copy()` for a flat list, `deepcopy()` as soon as the list holds lists, dicts or objects.

### The same trap with a DataFrame

The last section of the demo file is the version of this that actually costs people time:

```python
df = pd.DataFrame({"a": [1,2,3], "b": ["x","y","z"]})

def drop_b_column(mydf):
    cdf = mydf
    cdf.drop("b", axis=1, inplace=True)
    print(cdf)

drop_b_column(df)
print(df)      # -> column b is gone
```

Passing `df` to a function does not copy it. `mydf`, `cdf` and `df` are three names for one object, and `inplace=True` mutates that object, so **the caller's DataFrame loses the column**. Verified on pandas 3.0.5: `df.columns` is `['a']` after the call.

Two ways out, and the second is better:

```python
def drop_b_column(mydf):
    cdf = mydf.copy()               # explicit copy, caller untouched
    cdf.drop("b", axis=1, inplace=True)
    return cdf

def drop_b_column(mydf):
    return mydf.drop("b", axis=1)   # no inplace at all, returns a new frame
```

A function that both mutates its argument and returns nothing is the worst of both worlds. Prefer returning a new frame and let the caller decide what to keep.

## 2. Lambda functions

### Concept

Usually, a function consists of a **header** that can be referred to and a **body**. Function references can be returned from another function, or associated to a variable:

```python
def my_fun():
    def inner_fun(x):
        return x
    return inner_fun

my_if = my_fun()          # my_fun() runs, returns the inner function
print(my_if('hello world'))
```

```python
my_if = my_fun            # the name itself, not a call
print(my_if()('hello world'))
```

The difference between those two is one pair of brackets. `my_fun` is the function object, `my_fun()` is the result of calling it. Here the result happens to be another function, which is why the second version needs `my_if()(...)`.

When associating a function to a variable, this can be done directly without function declaration first. Functions without explicit declarations are:

- called **lambda** functions
- comprise **one** expression only, and
- always return the result of the expression

> The slide spells this "labmda" in the bullet. The keyword is `lambda`.

Lambda functions are declared with the `lambda` keyword:

```
lambda parameters: expression
```

Associated to a variable, they can be called as regular functions by the variable as reference instead of the function name:

```python
>>> x = lambda x, y: x + y
>>> x(3, 6)
9
```

There is no `return` because the expression **is** the return value. And because the body is a single expression, anything needing a statement — a loop, an assignment, a `try` — cannot go in a lambda. That is the whole constraint.

> Assigning a lambda to a name, as above, is the one use PEP 8 advises against: `def f(x, y): return x + y` is the same thing with a better traceback and a real `__name__`. Lambdas earn their place when passed **anonymously** to another function, which is the next section.

### Use in map(), sort() or filter functions

Lambda functions are usually used as **anonymous** functions to **pass expressions** to other functions. They are typically used for expressions in combination with filter functions such as `map()` or `sort()`.

`map()` applies a function to every single item of an iterable and **returns an iterator**:

```python
>>> import math
>>> x = [0,15,30,45,60,75,90]
>>> list(map(lambda z: round(math.cos(z),3), x))
[1.0, -0.76, 0.154, 0.525, -0.952, 0.922, -0.448]
```

> **Those are radians.** The values 0, 15, 30 … 90 read like degrees, and the output looks wrong until you notice that `math.cos` takes radians. In degrees the same list gives `[1.0, 0.966, 0.866, 0.707, 0.5, 0.259, 0.0]`. Use `math.radians(z)` if degrees are what you meant.

The `list()` around `map()` is not decoration. `map` returns a lazy iterator, so without it you get `<map object at 0x…>`, and once consumed it is empty.

`sort()` sorts an iterable based on a given comparator:

```python
>>> x = [6,1,3,7,9,5,2,4,8,0]
>>> x.sort(key=lambda x: x%3)
>>> x
[6, 3, 9, 0, 1, 7, 4, 5, 2, 8]
```

`key` does not compare, it **computes a sort value** per element. Here the keys are 0, 1 and 2, so the list comes out in three blocks by remainder, and within each block the original order survives because Python's sort is stable.

Docs: [lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions)

## 3. Decorators

The deck builds the decorator up in four steps rather than presenting the syntax, which is the right order to learn it in.

**Step 1, a function calls another by name.** Hard-wired:

```python
def fnc_1(x):
    return x**2

def fnc_2(xi):
    xi += 10
    return fnc_1(xi)

print(fnc_1(10))    # 100
print(fnc_2(10))    # 400
```

**Step 2, pass the function in as a parameter.** Now `fnc_2` works with any function:

```python
def fnc_2(fx, xi):
    xi += 10
    return fx(xi)

print(fnc_2(fnc_1, 10))    # 400
```

The cost is that `fnc_2` no longer has the same interface as `fnc_1`. It takes two arguments where the original took one, so it is not a drop-in replacement.

**Step 3, wrap it so the interface matches.** A third function `merge` installs an arbitrary function by reference inside `fnc_2`:

```python
def merge(fx):
    def fnc_2(xi):
        xi += 10
        return fx(xi)
    return fnc_2

f2 = merge(fnc_1)
print(fnc_1(10))    # 100
print(f2(10))       # 400
```

`merge` returns a function that takes exactly one argument, like the original. `fx` stays available inside `fnc_2` after `merge` has returned, because the inner function closes over it.

**Step 4, the `@` syntax.** `@merge` above a definition is shorthand for `fnc_1 = merge(fnc_1)`:

```python
@merge
def fnc_1(x):
    return x**2

print(fnc_1(10))    # 400
```

Nothing new happens here. The name `fnc_1` is simply rebound to the wrapped version, which is why the output is 400 and the undecorated 100 is no longer reachable under that name.

### Examples

Measuring execution time of particular functions:

```python
def deco_timer(fnc):
    from time import time

    def wrapper(*args, **kwargs):
        t1 = time()
        fnc_res = fnc(*args, **kwargs)
        return fnc_res, time()-t1
    return wrapper

@deco_timer
def fnc_1(x):
    return x**1000000

res, t_elapsed = fnc_1(1000000)
print(f'{t_elapsed=}')
print(f'{res}')
```

`*args, **kwargs` is what makes the wrapper general: it accepts whatever the wrapped function accepts and passes it straight through. Note that this decorator **changes the return type**, from a value to a `(value, seconds)` tuple, so it is not transparent to callers.

> **The last line of that slide crashes.** `1000000**1000000` has about **6,000,001 digits**, and since Python 3.11 converting an int longer than 4300 digits to a string raises
>
> ```
> ValueError: Exceeds the limit (4300 digits) for integer string conversion
> ```
>
> The computation is fine, only the printing fails. Drop the `print(f'{res}')`, print `len(str(res))` after raising the limit with `sys.set_int_max_str_digits()`, or pick a smaller exponent. Worth knowing before you paste the slide into a notebook and wonder what you broke.

Properties: a property object has getter, setter and deleter methods usable as decorators.

```python
class C:
    def __init__(self):
        self._x = None

    @property
    def x(self):
        """I'm the 'x' property."""
        return self._x

    @x.setter
    def x(self, value):
        self._x = value

    @x.deleter
    def x(self):
        del self._x
```

Already seen in [SW06](../sw06/sw06_oop_i.md). The point here is that `@property` is not special syntax, it is the same mechanism as `@merge`.

Docs: [property](https://docs.python.org/3/library/functions.html#property)

## 4. List comprehension

### Concept

Extending combined `lambda` and `map` functions, list iterations can be done using comprehensions. Instead of iterating a list with a for loop to apply a **single expression** like `i**2` on **each** element:

```python
x = [1,2,3,4,5]
x2 = []
for i in x:
    x2.append(i**2)
```

a single expression can be applied in a simpler way on one line using a **list comprehension**:

```python
x2 = [i**2 for i in x]
```

In contrast, comprehensions can be applied **in-place**:

```python
x = [i**2 for i in x]
```

"In-place" here means rebinding the same name, not mutating the original list. The old list object is discarded and `x` points at a new one, which matters if something else still holds a reference to the old one — see [section 1](#1-deep-vs-shallow-copy).

Docs: [list comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)

### Conditional

Comprehensions **only** apply a **single expression** on each list element. However, it provides the option of defining conditions for the elements on which it should be applied.

| | |
|---|---|
| Expression | `i**2` |
| Condition | `i == odd number` |

```python
x = [1,2,3,4,5]
x2 = [i**2 for i in x if i%2]
# [1,2,3,4,5] -> [1, 9, 25]
```

This applies the expression on the elements **only** for those where the condition is **true**. There is **NO** else part, otherwise the element is skipped.

When an alternative expression should be applied, the expression must become a **shorthand if-else** clause:

```python
x2 = [i**2 if i%2 else i-10 for i in x]
# [1,2,3,4,5] -> [1, -8, 9, -6, 25]
```

The position of `if` is the whole distinction and it is easy to misread:

- **`if` after the `for`** is a **filter**. The output is shorter than the input.
- **`if … else` before the `for`** is part of the **expression**. The output is the same length as the input.

A filter has no `else` because there is nothing to put in the gap. A conditional expression requires `else` because every element must produce a value.

For enhanced complexity, the single expression can also be a regular **function** `f(x)`, in which case each element of the list is passed as a parameter:

```python
x = range(1,21)

def prim(x):
    p = [2,3,5,7,11,13,17,19,23,29]
    for i in p:
        if i >= x: break
        while x % i == 0:
            x //= i
    return x

prim_fac = [prim(i) for i in x]
# [1, 2, 3, 1, 5, 3, 7, 1, 1, 5, 11, 3, 13, 7, 5, 1, 17, 1, 19, 5]
```

> The slide comments this `# prime factorization`, which oversells it. It divides out every prime strictly below the current value and returns what is left, so it returns 1 for prime powers like 4, 8, 9 and 16, and the largest prime factor otherwise. A real factorisation would return the list of factors.

### Nested

Similar to for-loops, comprehensions allow applying expressions to multi-dimensional lists.

```python
ll = [[1000, 200, 30], [22, 33], [555, 333, 222, 111]]
```

| Form | Code | Result |
|---|---|---|
| for-loop, flat | `for x in ll: for y in x: res.append(y//10)` | `[100, 20, 3, 2, 3, 55, 33, 22, 11]` |
| comprehension, flat | `[y//10 for x in ll for y in x]` | `[100, 20, 3, 2, 3, 55, 33, 22, 11]` |
| comprehension, nested | `[[y//10 for y in x] for x in ll]` | `[[100, 20, 3], [2, 3], [55, 33, 22, 11]]` |

The two comprehensions differ only in where the brackets sit, and that decides whether the structure is flattened or kept.

For the flat form, read the `for` clauses **left to right in the same order you would write the nested loops**. `for x in ll for y in x` is the outer loop then the inner one. Writing them the other way round raises `NameError`, because `x` would not exist yet.

Docs: [nested list comprehensions](https://docs.python.org/3/tutorial/datastructures.html#nested-list-comprehensions)

## 5. Comprehension on tuple and dictionary

### On tuple

Despite the similarity between tuple and list in Python, there exists **no** tuple comprehension. Applying a comprehension on a tuple returns a **generator**:

```python
>>> t = (10,20,33,55,99)
>>> (i//10 for i in t)
<generator object <genexpr> at 0x7fb95b913850>
```

Generating a tuple with a comprehension requires an explicit typecast:

```python
x = tuple([i//10 for i in t])      # (1, 2, 3, 5, 9)
```

Or a tweak using the unpacking operator for variable assignment:

```python
x = *[i//10 for i in t],           # (1, 2, 3, 5, 9)
```

The trailing comma in that last line is doing all the work and is easy to lose. Without it the statement is a syntax error, not a list. The explicit `tuple(...)` is the version to write.

A generator is lazy and single-use: it produces values on demand and is exhausted once consumed. Generators come up properly in SW12.

### On dictionary

In contrast to tuples, Python supports **dictionary** comprehension. It requires the format of dictionary elements as expression results:

- colon separated key-value pairs: `key:value`
- encapsulated in curly brackets: `{ k1:v1, k2:v2, k3:v3, ... }`

That requires a separate `key` and `value` declaration. The basic syntax is:

```
{key:value for item in iterable}
```

Three alternatives:

```python
x = [1, 2, 3, 4, 5]

d1 = {i:i for i in x}                                  # {1:1, 2:2, 3:3, 4:4, 5:5}
d2 = {k:v for (k,v) in enumerate(x)}                   # {0:1, 1:2, 2:3, 3:4, 4:5}
d3 = {k:v for (k,v) in zip(['a','b','c','d','e'], x)}  # {'a':1, ..., 'e':5}
```

`enumerate` pairs each value with its index, `zip` pairs two sequences elementwise. Both yield tuples, which the `(k,v)` target unpacks.

Keys are unique, so a comprehension that produces a duplicate key silently keeps the **last** one. That is the one way a dict comprehension can come out shorter than its input.

> `{...}` with a single expression and no colon builds a **set** comprehension, not a dict: `{i for i in x}` is `{1, 2, 3, 4, 5}`. The colon is what distinguishes them.

---

## Code from the lecture

Three files from the lecture are in [`exercise/`](exercise/):

| File | What it is |
|---|---|
| [`deep_shallow_introductionary_example.py`](exercise/deep_shallow_introductionary_example.py) | the live-coding script for section 1, with `# -> ?` markers at each point where the output is the question |
| [`comp_lambda_i_solution.py`](exercise/comp_lambda_i_solution.py) | official solution to exercise 1 |
| [`comp_lambda_ii_solution.py`](exercise/comp_lambda_ii_solution.py) | official solution to exercise 2 |

The answers to the five `# -> ?` markers in the demo file, in order:

| Line | Answer |
|---|---|
| `print(y)` after `x = 3` | `2` |
| `print(b)` after `a[1] = 99` | `[1, 99]`, same object |
| `print(b)` after `a[2][0] = "z"` | `[1, 2, ['z', 2], 3]`, inner list shared |
| `print(b)` after `a[0] = "z"` | unchanged, outer list was copied |
| `print(df)` after `drop_b_column(df)` | column `b` is gone |

## Key terms

| Term | Meaning |
|---|---|
| Reference | what a variable holds; `id()` shows which object |
| Rebinding | `x = ...`, points the name at a different object |
| Mutation | `x[0] = ...`, changes the object every name sees |
| Shallow copy | `copy()`, new outer object, sub-objects still shared |
| Deep copy | `copy.deepcopy()`, recursively new objects at every level |
| Lambda | anonymous single-expression function, returns the expression |
| `key=` | per-element sort value, not a comparator |
| Closure | inner function keeping access to the enclosing scope's names |
| Decorator | `@f` above a def, shorthand for `name = f(name)` |
| Comprehension filter | `if` **after** the `for`, output can be shorter |
| Conditional expression | `if … else` **before** the `for`, output same length |
| Generator | lazy single-use iterator, what a `(...)` comprehension produces |

## Further reading

- [Lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions)
- [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions) and [nested](https://docs.python.org/3/tutorial/datastructures.html#nested-list-comprehensions)
- [`copy` module](https://docs.python.org/3/library/copy.html)
- [`property`](https://docs.python.org/3/library/functions.html#property)
- [PEP 8 on lambda assignment](https://peps.python.org/pep-0008/#programming-recommendations)
