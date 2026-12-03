# SW12 · Exceptions and Generators

**Date:** 2026-12-03, online
**Slides:** `sw12.exceptions.pdf` (dated 3 Dec 2026) · **Exercises:** [SW12 exercise sheet](sw12_exercises.md)

Topics: try-except, assert, iterators and generators, type annotations.

> **The exercise sheet does not belong to this week's topics.** It is headed "Exercise Collection" and covers control structures, functions, OOP and short expressions, with nothing on exceptions or generators. It is revision material for the whole semester, presumably aimed at SW13. See [the exercises file](sw12_exercises.md) for the breakdown.

## Contents

1. [Try-except](#1-try-except)
2. [Assert](#2-assert)
3. [Iterators and generators](#3-iterators-and-generators)
4. [Type annotations](#4-type-annotations)

---

## 1. Try-except

### 1.1 Concept

Under certain conditions, the interpreter is unable to execute particular expressions. When the interpreter struggles executing certain instructions, it returns feedback in the form of an ERROR and **breaks the program execution immediately**.

Such errors may result from:

- Programming mistakes
- Connection issues
- Inappropriate type matching
- Out of bound list access
- Missing files or references

```python
li = [1,2,3,4,5]     # li with 5 items
num = li[len(li)]    # li[5]
# IndexError: list index out of range
print(f'Hello number {num}.')
```

In order to make the application more robust, Python supports the concept of try-except (catch). Try-except allows to react on **raised** errors.

> The slide's Bill Gates quote renders with the letter "i" missing throughout. It reads "Measuring programming progress by lines of code is like measuring aircraft building progress by weight."

### 1.2 The five clauses

The try-except clause comprises blocks with **strict** order:

| Clause | Role |
| --- | --- |
| `try:` | initiates the risky code section |
| `except:` | handling of exception (optional if finally block available) |
| `else:` | interpreted when no error was raised |
| `finally:` | always interpreted at the end of the clause (optional if except block available) |

Without `except`, the application remains unstable: only the `except` block is able to react on raised errors.

**The order is enforced by the parser.** Writing `finally` before `except` is a `SyntaxError`, not a runtime problem, so you find out immediately.

### 1.3 Simple example

The following method separately handles two specific errors (`ValueError` and `ZeroDivisionError`) and all other errors raised for irregular input:

```python
try:
    num = input('Enter a number: ')
    frac = 1/int(num)
except ValueError as e:
    print('no number given:', e)
except ZeroDivisionError:
    print('can not divide by 0')
except:
    print('any other error happend')
else:
    print(f'the fraction is: {frac}')
finally:
    print('leaving try-except clause')
```

Each input takes exactly one path, and `finally` runs on all of them:

| Input | Output |
| --- | --- |
| `4` | `the fraction is: 0.25` then `leaving try-except clause` |
| `0` | `can not divide by 0` then `leaving try-except clause` |
| `abc` | `no number given: invalid literal for int() with base 10: 'abc'` then `leaving try-except clause` |

Two things worth fixing in your head:

- **`else` is not "the error case".** It is the *no error* case. Reading it as the opposite of `try` is the common mistake. It exists so that code which must not be protected by the `try` can still run only when the risky part succeeded.
- **A bare `except:` catches everything**, including `KeyboardInterrupt` and `SystemExit`, because those inherit from `BaseException` rather than `Exception`. That means Ctrl-C gets swallowed. Prefer `except Exception:` unless you genuinely mean everything.

### 1.4 Error tree

Catching and handling multiple error types in the same way can be achieved in two different ways.

By **explicit** combination in a tuple:

```python
except (ValueError, ZeroDivisionError) as e:
    print('error is:', e)
```

By **implicit** combination by error group:

```python
except Exception as e:
    print('error is:', e)
```

The hierarchy of the exception depends on the class inheritance:

```
ValueError        -> Exception -> BaseException -> object
ZeroDivisionError -> ArithmeticError -> Exception -> BaseException -> object
```

Both forms catch both errors here, but they are not interchangeable. The tuple catches exactly those two and lets anything else propagate. `except Exception` catches every ordinary error, including ones you did not anticipate and probably cannot handle meaningfully.

Because matching walks the inheritance chain, **order matters**: a broad clause placed before a narrow one makes the narrow one unreachable. `except Exception` first means the `ValueError` branch below it never runs.

Docs: [exception hierarchy](https://docs.python.org/3/library/exceptions.html#exception-hierarchy)

### 1.5 Customize and raise errors

Errors can also be customized and raised by the programmer. Customizing errors implies declaring a new **class** that:

- **inherits** from `Exception` or any built-in Error/Warning type
- does **not** inherit from class `BaseException`
- (optionally) customized error message by instance variable `error`

```python
class CustError(Exception):
    def __init__(self, message):
        super().__init__(message)

        # customize error code...
        self.errors = "custom error"
```

> The slide writes "inherits from `Exceptions`". The class is `Exception`, singular.

An error can be raised at any position in the script using the keyword **`raise`**, optionally with a customized message:

```python
if input('enter number: ') == '0':
    raise CustError('customized error message')
```

The rule about `BaseException` is not stylistic. `KeyboardInterrupt`, `SystemExit` and `GeneratorExit` sit directly under `BaseException` precisely so that `except Exception` does not swallow them. Inheriting your own error from `BaseException` would make it equally hard to catch, which is the opposite of what you want.

## 2. Assert

> "it's easier to ask forgiveness than permission" — Grace Murray Hopper

docs.python.org: "Assert statements are a convenient way to insert **debugging** assertions into a program."

```python
x = 21
assert isinstance(x, int), 'Value should be of type int'
```

- `asserts` can be useful for sanity checks in development, testing, and debugging phase
- `asserts` can get **optimized away** in production code
- Use proper exception handling instead

```python
try:
    div = x/27*5+1
except (AttributeError, TypeError):
    raise AssertionError('Value should be of type int')
```

**"Optimized away" is literal.** Running with `python -O` strips every `assert` from the bytecode:

```
$ python3 -c "assert False, 'this should raise'"
AssertionError: this should raise

$ python3 -O -c "assert False, 'this should raise'"
$                      # no output, the statement is gone
```

So an `assert` must never be the thing enforcing a real invariant: never use it to validate user input, check permissions or guard against bad data arriving from outside your program. Those checks have to survive `-O`, which means `if ...: raise`.

Docs: [assert](https://docs.python.org/3/reference/simple_stmts.html#assert)

## 3. Iterators and generators

### 3.1 Terms

| Concept | Definition | Defining properties | Small example |
| --- | --- | --- | --- |
| **Iterable** | An object that can provide an iterator. | Implements `__iter__()`. Does **not** need `__next__()`. | `ls = [1,2,3]` |
| **Iterator** | An object that produces values one at a time. | Implements `__iter__()` **and** `__next__()`. Remembers its current state. | `it = iter(ls)` |
| **Generator function** | A function that produces a generator object when called. | Defined using `yield`. Execution is **suspended** and **resumed**. | `def gen(): yield 1` |
| **Generator** | A special kind of iterator created by calling a generator function or using a generator expression. | Implements `__iter__()` **and** `__next__()`. Maintains execution state automatically. | `g = gen()` |

The practical difference, in one experiment:

```python
ls = [1, 2, 3]
it = iter(ls)

[x for x in ls], [x for x in ls]   # [1, 2, 3] [1, 2, 3]  a list reiterates
[x for x in it], [x for x in it]   # [1, 2, 3] []         an iterator is single-use
```

An **iterable** can hand out a fresh iterator every time it is looped. An **iterator** is consumed. `iter(it) is it` returns `True`, which is how an iterator satisfies both roles at once, and also why the second pass is empty rather than an error.

### 3.2 Iterator

Arranging objects in a container like a list or tuple enables accessing each element sequentially by iterating over the sequence. Such functionality requires an **iterator object** that refers to each element sequentially.

- A container providing **iterable** support must define the method `container.__iter__()`
- The `__iter__()` method returns an **iterator** object

An **iterator** is an object that implements `__iter__()` and `__next__()`. The iterator:

- knows the current position and a reference to the next item when called
- raises the `StopIteration` exception if there is no next item

What a `for` loop is doing underneath:

```python
it = iter(li)
while True:
    try:
        i = next(it)
    except StopIteration:
        break
    ...
```

The `for` statement catches `StopIteration` for you. That is the whole trick, and it is why exceptions and iterators are taught in the same lecture.

> **The code on slide 14 is a diagram, not runnable code.** `itr = iterator(li)` raises `NameError`, the builtin is `iter()`. And the loop
>
> ```python
> for i in li:
>     i = itr.__next__()
>     i += 1
> ```
>
> advances *two* iterators at once, the loop's own and `itr`, while `i += 10` is discarded on every pass. Read it as an illustration of what the for loop does internally, not as something to type in.

Docs: [iterator.\_\_next\_\_](https://docs.python.org/3/library/stdtypes.html#iterator.__next__)

### 3.3 Concept of generator

For a similar behavior, programmers can create a **generator function**. Generator functions return a **generator** (iterator) that:

- returns the **next value** of a series when its next function is called
- memorizes the last position and internal values when returned a value
- returns values with the keyword `yield` instead of `return`

```python
g_fun = generator_function()
v1 = next(g_fun)     # v1 = 10
v1 = next(g_fun)     # v1 = 20
```

### 3.4 Syntax

The generator function is like a regular function, yet uses one or more `yield` expressions for return values (instead `return`). A generator function:

- can have parameters
- returns a **generator iterator** when called
- can have multiple yields
- breaks at each yield
- raises a `StopIteration` error when exhausted
- can be stopped using the iterator's `close()` method

```python
def my_gen():
    i = 0
    while i < 5:
        yield i
        i += 1

g = my_gen()
```

Similar to list comprehensions, generator functions can be declared as **generator expressions**, with the same properties but without the keyword yield, declared like list comprehensions yet with round brackets:

```python
g = (i for i in range(5))
```

Two details worth knowing:

- **`my_gen` is a function, `my_gen()` is a generator.** Calling it runs none of the body. The first `next()` does.
- **A single `yield` anywhere makes the whole function a generator**, even if it is unreachable:

  ```python
  def looks_normal():
      return 1
      yield            # never executed, but it is what decides the type
  list(looks_normal()) # []
  ```

### 3.5 Typical use cases

Generator functions are typically used for large **deterministic** sequences without keeping the whole sequence in memory. The elements are calculated (produced) one by one on **demand**. This is called "lazy evaluation" and makes generators incredibly **efficient**.

This is very helpful for:

- Non-incremental iteration over large lists
- Ring-buffer element indexing
- Labeling records without complex internal value memory
- Looking for a particular element in a large sequence (early stopping)

```python
>>> k = range(1000000)
>>> any(x<0 for x in k)
False
```

Both halves of the claim check out:

```
sys.getsizeof([i for i in range(100000)])   800,984 bytes
sys.getsizeof((i for i in range(100000)))       192 bytes
```

and early stopping is real, not theoretical. Feeding `any(x > 2 for x in ...)` a counting generator over a million items consumes exactly **4** of them before returning `True`.

The 192 bytes is the generator object itself and does not grow with the sequence, because nothing is stored. The trade-off is the one from [SW10](../sw10/sw10_short_expressions.md#5-comprehension-on-tuple-and-dictionary): single use, no `len()`, no indexing, and no second pass.

## 4. Type annotations

> "The Python runtime does not enforce function and variable type annotations. They can be used by third party tools such as type checkers, IDEs, linters, etc."

In particular, we only define the **type** (any Python class) of **references** separated by **colon** (`:`) and **arrows** (`->`). This includes:

| | Form | Example |
| --- | --- | --- |
| Variables | `x: type = value` | `x: int = 3` |
| Function parameters | `def fnc(a: type, b: type)` | `def fnc(a: int, b: str)` |
| Function returns | `def fnc() -> type:` | `def fnc() -> None:` |

Despite reference type declaration, Python still **allows** type conflicting value assignments. Type annotation is very helpful for programmers working on complex scripts.

"Does not enforce" means exactly nothing happens at runtime:

```python
def fnc(a: int, b: str) -> None:
    return a

fnc("not an int", 42)      # returns 'not an int', no error
fnc.__annotations__        # {'a': int, 'b': str, 'return': None}
```

The annotations are stored and readable, and that is all the interpreter does with them. The value comes from `mypy`, your IDE and whoever reads the signature next. Exercise 2 task 2 of the sheet asks for annotations on a function's interface, which is the one place in the collection they appear.

Cheatsheet: [mypy](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html) · Docs: [typing](https://docs.python.org/3/library/typing.html#typing-support-for-type-hints)

---

## Key terms

| Term | Meaning |
| --- | --- |
| `try` / `except` / `else` / `finally` | risky section / handler / ran when **no** error / always ran, in that strict order |
| Bare `except:` | catches `BaseException` too, swallowing Ctrl-C |
| `raise` | throws an exception from anywhere in the script |
| Exception hierarchy | matching walks the MRO, so broad clauses must come after narrow ones |
| `BaseException` | parent of `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`; do not inherit from it |
| `assert` | debugging check, removed entirely by `python -O` |
| Iterable | has `__iter__()`, can be looped repeatedly |
| Iterator | has `__iter__()` and `__next__()`, single use, `iter(it) is it` |
| `StopIteration` | raised when exhausted, caught silently by `for` |
| Generator function | contains `yield`; calling it runs nothing and returns a generator |
| Generator expression | `(expr for x in xs)`, round brackets, lazy |
| Lazy evaluation | values produced on demand, constant memory, early stopping possible |
| Type annotation | stored in `__annotations__`, never enforced at runtime |

## Further reading

- [Errors and exceptions](https://docs.python.org/3/tutorial/errors.html)
- [Exception hierarchy](https://docs.python.org/3/library/exceptions.html#exception-hierarchy)
- [`assert`](https://docs.python.org/3/reference/simple_stmts.html#assert)
- [Iterator types](https://docs.python.org/3/library/stdtypes.html#iterator-types)
- [Generators in the tutorial](https://docs.python.org/3/tutorial/classes.html#generators)
- [typing](https://docs.python.org/3/library/typing.html#typing-support-for-type-hints) and the [mypy cheatsheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html)
