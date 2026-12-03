# SW12 · Exercise Collection

**Sheet:** `exercises.pdf` ("Exercise Collection") · **Theory:** [SW12 notes](sw12_exceptions_generators.md)
**Code:** [exercise/sw12_exercises.ipynb](exercise/sw12_exercises.ipynb)

> **This sheet is not about SW12.** It is headed "Exercise Collection — basic: control structures, functions, oop, short expressions" and "combined exercises, mixed", and nothing in it touches exceptions, iterators, generators or type annotations beyond one annotation request in exercise 2. It is whole-semester revision, so the material it exercises is in the earlier weeks:

| Exercise | Topic | Notes |
| --- | --- | --- |
| 1 | loops, match-case, for-else | [SW02](../sw02/control_structures.md), [SW03](../sw03/loops.md) |
| 2 | functions, defaults, annotations | [SW04](../sw04/sw04_strings_functions.md), [SW05](../sw05/sw05_functions_files.md) |
| 3 | classes, class vs instance variables, inheritance | [SW06](../sw06/sw06_oop_i.md), [SW07](../sw07/sw07_oop_ii.md) |
| 4, 5, 6 | comprehensions, lambda, files | [SW10](../sw10/sw10_short_expressions.md), [SW04](../sw04/sw04_strings_functions.md) |

All solutions below were run on Python 3.13. Solutions are collapsed, try the task first.

> **Exercise 6 needs `gpt_statement.txt`**, which is in [`exercise/`](exercise/) next to the notebook. All outputs shown for that exercise come from the real file.

---

## Exercise 1: loops, match-case and if-else only

Comprehensions are **NOT** part of this exercise.

```python
import random as rd
from operator import length_hint

nlh = rd.randrange(1,100)
rnd = rd.choices(range(1,100), k=nlh) + rd.choices(range(100,255), k=255-nlh) + [rd.randrange(256,300)]
rd.shuffle(rnd)
numbers = rnd.copy()

# advanced: repeat the exercises with numbers_ii
numbers_ii = [[rnd.pop() for _ in range(16)] for _ in range(16)]
```

> The list always has **256** elements: `nlh + (255 - nlh) + 1`. The single value from `randrange(256,300)` is the unique largest, since the other two blocks top out at 99 and 254. After `shuffle` it sits at a random position, so task 1's removal usually does **not** fire.
>
> `length_hint` is imported and never used. Ignore it.
>
> The advanced line `numbers_ii` **drains `rnd`**: it pops 256 elements, so `rnd` is empty afterwards and `numbers` is the only surviving copy. Build `numbers_ii` from `numbers.copy()` if you want both.

**Task 1:** Find the largest number in numbers with for loops. Remove it, if it is at the last position. Do the remove in the else clause of the for loop. Why?

**Task 2:** Replace all values < 100 with 0.

**Task 3:** Find the position of the largest number.

**Task 4:** Write all numbers ≠ 0 up to the position of the largest number into a new list.

**Task 5:** Using match-case, count the number of the remaining numbers in intervals [100−125], [126−150], [151−175], [176−200], > 200.

<details>
<summary>Solution</summary>

**Task 1.**

```python
largest = numbers[0]
for n in numbers:
    if n > largest:
        largest = n
else:
    if numbers[-1] == largest:
        numbers.pop()
```

**Why the else clause.** `for ... else` runs the else block only when the loop finished **without `break`**. Putting the removal there expresses "the scan is complete, the result is final, now act on it". If a `break` had cut the loop short, `largest` would be provisional and the else block is correctly skipped:

```python
scanned = []
for n in [5, 9, 2, 300]:
    scanned.append(n)
    if n == 9:
        break
else:
    scanned.append("else ran")
# ['5', '9'] - 'else ran' never appended
```

This is the one construct in Python where `else` attaches to a loop, and it reads wrongly to almost everyone the first time: it means *no break*, not *empty loop*.

**Task 2.**

```python
for i in range(len(numbers)):
    if numbers[i] < 100:
        numbers[i] = 0
```

Iterate over **indices**, not values. `for n in numbers: n = 0` rebinds the loop variable and changes nothing in the list, the same rebinding-versus-mutation point as [SW10 section 1](../sw10/sw10_short_expressions.md#1-deep-vs-shallow-copy).

**Task 3.**

```python
pos = 0
for i in range(len(numbers)):
    if numbers[i] > numbers[pos]:
        pos = i
```

Track the index, not the value, otherwise you need a second pass to find where it was.

**Task 4.**

```python
new_list = []
for i in range(pos):
    if numbers[i] != 0:
        new_list.append(numbers[i])
```

`range(pos)` stops before the largest, which matches "up to the position of".

**Task 5.**

```python
counts = {"100-125": 0, "126-150": 0, "151-175": 0, "176-200": 0, ">200": 0}

for n in new_list:
    match n:
        case n if 100 <= n <= 125: counts["100-125"] += 1
        case n if 126 <= n <= 150: counts["126-150"] += 1
        case n if 151 <= n <= 175: counts["151-175"] += 1
        case n if 176 <= n <= 200: counts["176-200"] += 1
        case n if n > 200:         counts[">200"] += 1
```

`match` on a number needs **guards** (`case n if ...`), because a bare `case 100` matches one literal value, not a range. A plain `case n:` with no guard would match everything, so it belongs last if you add it at all.

The counts always total `len(new_list)` with nothing left over, because task 2 zeroed everything under 100 and task 4 then dropped the zeros, so no surviving value can fall below the first interval.

</details>

## Exercise 2: functions

```python
import random as rd

def rnd_number(n=1, range=range(1,100), duplications=False):
    rnd_list = []
    if(duplications and n>len(range)):
        return "ERROR: too many elements requested."
    elif(duplications):
        rnd_list = rd.choices(range, k=n)
    else:
        rnd_list = rd.sample(range, k=n)
    return rnd_list
```

> **The guard is in the wrong branch.** `if duplications and n > len(range)` only fires when duplicates **are** allowed, which is exactly the case that can never run out of values: `rd.choices` samples with replacement and happily returns 200 items from a range of 99. The branch that genuinely fails is `rd.sample`, and it is unguarded:
>
> ```
> rnd_number(200, duplications=True)  -> "ERROR: too many elements requested."   (but it would have worked)
> rnd_number(200, duplications=False) -> ValueError: Sample larger than population or is negative
> ```
>
> The condition should be `if not duplications and n > len(range)`. Also, the parameter is named `range`, which shadows the builtin inside the function body.

**Task 1:** Write a function that returns a list of n random numbers in ascending or descending order. Call the given function `rnd_number()` to generate the list and return the sorted list.

**Task 2:** Write a function that accepts an arbitrary number of integer elements. The function calculates and returns the average of the difference of all subsequent elements. Annotate the types to all interface variables for more clarity.

**Task 3:** Create two lists containing 10 sub-lists of random numbers. Each of the two contains 10 sub-lists with n = 10, 11, 12, …, 19 elements. One list is sorted in ascending order and the other in descending order.

**Task 4:** Calculate the mean of the average element distance among all ascending and descending sorted lists. Use the function from Task 2. Are the two absolute averages similar?

<details>
<summary>Solution</summary>

**Task 1.**

```python
def sorted_rnd(n: int, descending: bool = False) -> list[int]:
    return sorted(rnd_number(n), reverse=descending)
```

**Task 2.**

```python
def avg_subsequent_diff(*values: int) -> float:
    if len(values) < 2:
        raise ValueError("need at least two values")
    diffs = [values[i+1] - values[i] for i in range(len(values) - 1)]
    return sum(diffs) / len(diffs)
```

"Arbitrary number of elements" is `*values`. Annotating a `*args` parameter annotates **each element**, so `*values: int` means "any number of ints", not "a tuple of ints".

There are `n - 1` differences for `n` values, so divide by `len(diffs)` and not by `len(values)`. Guard `n < 2` or you divide by zero.

**Tasks 3 and 4.**

```python
ascending  = [sorted(rnd_number(n)) for n in range(10, 20)]
descending = [sorted(rnd_number(n), reverse=True) for n in range(10, 20)]

mean_asc  = sum(avg_subsequent_diff(*l) for l in ascending)  / len(ascending)
mean_desc = sum(avg_subsequent_diff(*l) for l in descending) / len(descending)
```

One run gave `+6.9002` and `−6.8985`, so **yes, the absolute averages are similar**, and that is not a coincidence.

**Why they must be.** The average of consecutive differences **telescopes**:

> (x₂−x₁) + (x₃−x₂) + ⋯ + (xₙ−xₙ₋₁) = xₙ − x₁

so

> average difference = (last − first) / (n − 1)

Every intermediate value cancels. Only the endpoints matter, and the spacing in between is irrelevant:

| Values | Average difference | (last − first)/(n−1) |
| --- | --- | --- |
| `[1, 3, 6, 10]` | 3.0 | 3.0 |
| `[5, 5, 5]` | 0.0 | 0.0 |
| `[2, 100, 7, 50]` | 16.0 | 16.0 |

For a sorted list, `last − first` is the range of the sample. Sorting the **same** list the other way swaps the endpoints and negates the result exactly:

```python
avg_subsequent_diff(*s)        #  7.0
avg_subsequent_diff(*s[::-1])  # -7.0
```

The two means differ slightly here only because the ascending and descending lists are drawn independently. Sort the same ten samples both ways and the magnitudes match to the last digit.

</details>

## Exercise 3: classes

**Task 1:** Define a class Building with class variables `_counter`, `_id_container`, object variables `_building_id`, `_number_of_floors`, and object methods `_get_new_id`, `get_number_of_floors`.

**Task 2:** Each building must have its unique building id. In each object creation process, update first the class variable `_counter` by adding 1 to its current value (start with 0). Use the object method `_get_new_id()` to use the updated `_counter` variable as the `building_id`. In `_get_new_id()` add the `building_id` to the `_id_container` class variable.

**Task 3:** Define a subclass `OfficeBuilding` of the parent class `Building`. Add an additional object variable `_number_of_working_places`, use super to handle `_nr_of_floors`.

**Task 4:** Create one `Building` and one `OfficeBuilding` object with different floor numbers and print each id with the corresponding number of floors to the console.

**Task 5:** (to think about) What happens to the building ids if you rerun your program? How could you guarantee that uniqueness is maintained across multiple executions of your script?

<details>
<summary>Solution</summary>

**Tasks 1 to 3.**

```python
class Building:
    _counter = 0
    _id_container = []

    def __init__(self, number_of_floors):
        self._building_id = self._get_new_id()
        self._number_of_floors = number_of_floors

    def _get_new_id(self):
        Building._counter += 1
        Building._id_container.append(Building._counter)
        return Building._counter

    def get_number_of_floors(self):
        return self._number_of_floors

    def get_building_id(self):
        return self._building_id


class OfficeBuilding(Building):
    def __init__(self, number_of_floors, number_of_working_places):
        super().__init__(number_of_floors)
        self._number_of_working_places = number_of_working_places

    def get_number_of_working_places(self):
        return self._number_of_working_places
```

**Write `Building._counter`, not `self._counter`.** `self._counter += 1` reads the class variable, adds one, and then creates an *instance* variable shadowing it. Every object would get its own counter stuck at 1 and `Building._counter` would stay 0. This is the single most common bug in this exercise.

`super().__init__(number_of_floors)` is what the task means by "use super to handle `_nr_of_floors`": the parent already knows how to set the floors and claim an id, so the subclass does not repeat either.

**Task 4.**

```python
b = Building(4)
o = OfficeBuilding(12, 350)
print(f"Building       id={b.get_building_id()} floors={b.get_number_of_floors()}")
print(f"OfficeBuilding id={o.get_building_id()} floors={o.get_number_of_floors()}")
```

```
Building       id=1 floors=4
OfficeBuilding id=2 floors=12
```

The subclass shares the parent's class variables, so the counter runs 1, 2 across both types rather than restarting. That is what makes the ids unique across the whole hierarchy.

The task 2 hint about `_id_container` pays off here:

```python
if building_id in Building._id_container:
    raise ValueError(f"building_id {building_id} already taken")
```

which is the natural bridge to [this week's exception material](sw12_exceptions_generators.md#15-customize-and-raise-errors).

**Task 5.** Rerun the script and the ids start at 1 again. Class variables live in the **process**, not on disk, so `_counter` is reinitialised to 0 on every execution and the second run issues ids that the first run already used.

Three ways out, in increasing order of robustness:

1. **Persist the counter.** Write `_counter` to a file or database on exit and read it on startup. Simple, but it breaks if two instances of the script run at once.
2. **Let a database assign it.** An auto-increment primary key solves the concurrency problem too, since the uniqueness is enforced where the data actually lives.
3. **Stop using a counter.** `uuid.uuid4()` generates an id that is unique without any shared state at all, which is why it is the usual answer when ids are created in more than one place.

</details>

## Exercise 4: comprehensions and lambda

**Task 1:** Create a list containing the numbers from 11 to 26 using list comprehension and the range function. Use conditional list comprehension to create a second list `even_list` containing only the even numbers from your previous list.

**Task 2:** Define a lambda expression which returns True if a number is divisible by 3 and false if not. Use 'expr if expr else expr' syntax of the conditional statement. For this time, give the function a name `divisible_by_3`. Use the defined lambda function to create a new list based on your `even_list` from task 1, containing only numbers divisible by 3.

**Task 3:** Use lambda functions and dict comprehension to create a dictionary consisting of values: keys are numbers in `even_list`, values are whether 98729 is divisible by key (→ True) or not (→ False).

<details>
<summary>Solution</summary>

**Task 1.**

```python
mylist = [i for i in range(11, 27)]
even_list = [i for i in mylist if i % 2 == 0]
```

```
mylist    [11, 12, 13, ..., 26]
even_list [12, 14, 16, 18, 20, 22, 24, 26]
```

`range(11, 27)` — the stop value is exclusive, so 27 to include 26.

**Task 2.**

```python
divisible_by_3 = lambda x: True if x % 3 == 0 else False
div3 = [i for i in even_list if divisible_by_3(i)]
```

```
[12, 18, 24]
```

The task explicitly asks for the `expr if expr else expr` form, which is why the lambda is written that way. Note that `x % 3 == 0` is already a bool, so `lambda x: x % 3 == 0` is the same function written without the redundant conditional. Hand in the requested form, but know the shorter one.

Note also the two different uses of `if` in this task, covered in [SW10](../sw10/sw10_short_expressions.md#conditional): `if ... else` inside the lambda chooses a value, `if divisible_by_3(i)` after the `for` filters the list.

**Task 3.**

```python
divisible = {k: True if 98729 % k == 0 else False for k in even_list}
```

```
{12: False, 14: False, 16: False, 18: False, 20: False,
 22: False, 24: False, 26: False}
```

**Every value is False, and it cannot be otherwise.** 98729 is odd, every key in `even_list` is even, and an odd number is never divisible by an even one. The dict is uniformly False by construction, before you look at any arithmetic.

98729 is in fact **prime**, so the only divisors it has at all are 1 and itself. Worth saying in the hand-in, because an all-False result otherwise looks like a bug in your comprehension.

</details>

## Exercise 5: enumerate and dict comprehension

**Task 1:** Create a list `mylist` containing all whole numbers between 32 and 218, including the borders. Create an empty dictionary `mydict`. Iterate over `mylist` using a for loop together with `enumerate` and fill your dictionary according to the scheme: keys are positions of the numbers in list, values are the actual number at this position.

**Task 2:** Repeat task 1 using dict-comprehension syntax.

<details>
<summary>Solution</summary>

**Task 1.**

```python
mylist = [i for i in range(32, 219)]

mydict = {}
for pos, val in enumerate(mylist):
    mydict[pos] = val
```

**Task 2.**

```python
mydict = {pos: val for pos, val in enumerate(mylist)}
```

Both produce the same 187-entry dictionary, `{0: 32, 1: 33, ..., 186: 218}`.

"Including the borders" means `range(32, 219)`, since the stop value is exclusive. 218 − 32 + 1 = **187** entries, and an off-by-one here is the whole content of task 1.

`enumerate` yields `(index, value)` tuples, which the `pos, val` target unpacks. The index is the **list position**, not the value, so the keys run 0 to 186 and not 32 to 218.

</details>

## Exercise 6: comprehensions and files

**Additional material:** download the file `gpt_statement.txt` from ILIAS.

**Task 1:** Create a list with 100 random numbers between 1 and 100 (use package 'random'). Use dictionary comprehension to keep track of how many times (value) each present number (key) appears in the list.

**Task 2:** Read the file `gpt_statement.txt` using `with open`, loop over your file with `for line in file`. Use `line.strip` to remove trailing characters. Use comprehension to create a list 'lines' containing every line in the document as an element.

**Task 3:** Remove empty lines using a for loop by first counting occurrences (n) with `list.count(elem)` and then removing with `list.remove(elem)` n times.

**Task 4:** Repeat the task, but this time use list comprehension in the definition of 'lines' and to remove the empty lines.

**Task 5:** Use the comprehension syntax to calculate the number of occurrences of "ar" on each line. The line number can be used as a key.

<details>
<summary>Solution</summary>

> `gpt_statement.txt` holds four content lines separated by blank ones: two questions about Python with an answer after each. 527 bytes, 7 lines including a trailing newline.

**Task 1.**

```python
import random as rd

hundred = [rd.randint(1, 100) for _ in range(100)]
counts = {v: hundred.count(v) for v in hundred}
```

`rd.randint(1, 100)` is inclusive at **both** ends, unlike `range`.

The comprehension iterates the list, so it calls `count()` 100 times and recounts every duplicate. Duplicate keys collapse to one entry keeping the last value, and since the count is the same every time, the result is still correct — just quadratic. `collections.Counter(hundred)` does it in one pass.

**Task 2.**

```python
with open("gpt_statement.txt") as file:
    lines = [line.strip() for line in file]
```

```
7 lines, 3 of them empty
```

`with open(...)` closes the file even if an exception is raised inside the block, which is the same guarantee `finally` gives in [this week's notes](sw12_exceptions_generators.md#12-the-five-clauses).

Iterating a file object yields lines **lazily**, one at a time, rather than loading the whole file. That is a generator-like behaviour and the reason this pattern scales to files larger than RAM.

`strip()` with no argument removes whitespace from both ends, including the trailing `\n`. A blank line becomes `""`.

**Task 3.**

```python
n = lines.count("")
for _ in range(n):
    lines.remove("")
```

```
4 lines left
```

Count **first**, then remove that many times. The obvious alternative, looping over the list and removing as you go, is the classic bug: `remove` shifts everything left, so the loop skips the element after each removal. Counting up front sidesteps it.

**Task 4.**

```python
with open("gpt_statement.txt") as file:
    lines = [line.strip() for line in file]

lines = [line for line in lines if line != ""]
```

Produces an identical list to task 3, in one pass instead of n. `if line` would also work, since the empty string is falsy, but the explicit comparison says what is meant.

**Task 5.**

```python
occurrences = {i: line.count("ar") for i, line in enumerate(lines)}
```

```
{0: 0, 1: 3, 2: 1, 3: 3}
```

Where they are:

| Line | Hits | Words |
| --- | --- | --- |
| 0 | 0 | "Why is python the best programming language?" has none |
| 1 | 3 | pop**ar**... in "popular", "libr**ar**ies", "v**ar**ious" |
| 2 | 1 | "comp**ar**able" |
| 3 | 3 | "**ar**e", "comp**ar**ed", "popul**ar**ity" |

`str.count` counts **non-overlapping** occurrences and is **case sensitive**. Here that happens not to matter, since the file contains no capitalised "Ar", and `line.lower().count("ar")` gives the identical dictionary. On a line beginning "Arguments" it would differ, so say which you chose rather than relying on the input staying friendly.

</details>

---

## Notes for the exam

- `for ... else` runs the else block when the loop ended **without `break`**. It does not mean "if the loop was empty".
- To modify a list in place, loop over `range(len(xs))` and assign to `xs[i]`. Rebinding the loop variable changes nothing.
- `match` on numeric ranges needs guards, `case n if 100 <= n <= 125:`. A bare `case n:` matches everything.
- Default arguments are evaluated **once** at definition time, which is why `range=range(1,100)` in the sheet works but a mutable default would not.
- `*args: int` annotates each element, not the tuple.
- The average of consecutive differences telescopes to `(last − first) / (n − 1)`.
- Increment a class variable as `ClassName._counter`, never `self._counter`, or you silently create an instance variable.
- Class variables reset on every run of the script. Cross-run uniqueness needs persistence or `uuid`.
- `range(a, b)` excludes `b`; `random.randint(a, b)` includes both.
- `enumerate` yields `(index, value)`; the index is the position, not the value.
- Count before removing from a list, or removal shifts the elements under you.
- `str.count` is case sensitive and counts non-overlapping matches.
