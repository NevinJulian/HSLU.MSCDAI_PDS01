# SW11 · Hackathon

**Date:** 2026-11-26, onsite
**Slides:** `sw11.hackathon.pdf` (dated 26 Nov 2026) · **Task sheet:** `task_description.pdf` (23 Nov 2026)

Topics: vector operations, then the group hackathon on a 1-million-row e-commerce transaction log.

## Contents

1. [Vector operations](#1-vector-operations)
2. [The hackathon](#2-the-hackathon)
3. [The dataset](#3-the-dataset)
4. [Before you start](#4-before-you-start)

---

## 1. Vector operations

Data processing frequently requires operations on subsets or even the full dataset. **Conditional loops** (for-while in combination with if-else) do the job indeed, but may use large amounts of resources.

> In this case, so-called **vectorized** operations **can** significantly speed up the operations: "run an operation across a **whole** Series, Index, or even DataFrame at once."

### 1.1 The experiment

Compute the product of the variables `a` and `b` of a data frame with 1M observations:

```python
x = pd.DataFrame({'a': list(range(0,1000000)), 'b': list(range(0,3000000,3))})
```

Three ways to do it:

```python
# For-loop
t1 = time()
x['prod'] = 0
for i in range(len(x)):
    x['prod'][i] = x['a'][i] * x['b'][i]
print(f'elapsed time for: {time()-t1}')
```

```python
# Apply
def multiply(r):
    return r['a'] * r['b']

t1 = time()
x['prod'] = x.apply(multiply, axis=1)
print(f'elapsed time fun: {time()-t1}')
```

```python
# Vectorized
t1 = time()
x['prod'] = x['a'] * x['b']
print(f'elapsed time vec: {time()-t1}')
```

Elapsed time on the slides: **71.47 s** / **4.31 s** / **0.0081 s**.

> In the vectorized method, Python loops over elements in machine code without returning to the interpreter. That is the whole explanation: the loop still happens, it just happens below the interpreter rather than in it.

### 1.2 The slide's for-loop does not run on pandas 3.0

This matters, because the repository is on **pandas 3.0.5**.

```python
x['prod'][i] = x['a'][i] * x['b'][i]
```

is **chained assignment**: `x['prod']` produces a Series, and the assignment then writes into that temporary. Under Copy-on-Write, the default since pandas 3.0, the write lands on the temporary and is discarded. Running it gives

```
ChainedAssignmentError
```

and the `prod` column stays **all zeros**. The loop runs, takes its minute, and produces nothing. On older pandas the Series was a view, so it worked, which is why the slide's numbers look reasonable.

The fix is a single indexer that pandas can see as one operation:

```python
x.loc[i, 'prod'] = x.loc[i, 'a'] * x.loc[i, 'b']
```

Re-run on pandas 3.0.5, 1,000,000 rows, with the loop corrected:

| Method | Time | vs vectorized | Peak memory |
| --- | --- | --- | --- |
| Vectorized | **0.0028 s** | 1× | 7,820 KiB |
| `apply(axis=1)` | **8.83 s** | ~3,150× slower | 156,197 KiB |
| For-loop (`.iloc`, corrected) | **153.46 s** | ~54,800× slower | 7,939 KiB |
| For-loop exactly as on slide 5 | — | — | writes nothing at all |

All three correct versions produce identical results, checked elementwise.

> The 7,939 KiB for my corrected loop is mostly two `to_numpy()` copies I made to avoid re-indexing inside the loop, not something inherent to looping. The number to take from the table is the **time**.

### 1.3 Constraints

Vectorized methods are particularly more efficient for **numerical** operations. With **strings**, vector operations may even slow down the interpreter.

> **Vectorization increases memory usage.**

Slide 6 reports 125.8 KiB for the for-loop, 167,903 KiB for apply and 7,817.4 KiB for vectorized. My apply and vectorized figures land within a few percent of those. The for-loop figure does not, and that is the same story as above: a loop that performs no writes allocates nothing.

The real trade-off stands either way. Vectorizing materialises whole intermediate arrays, so an operation that would have streamed row by row now needs the full column in memory at once. On a 1M-row frame that is cheap. On a frame that already fills most of RAM it is how you get a `MemoryError` out of code that used to be merely slow.

> Thus, measure performance with packages like `time` and `tracemalloc`. Rule 4 of the hackathon asks for exactly this.

### 1.4 NumPy examples

```python
import numpy as np

np.array([1,2,3,4,5]) + 10                                    # add a number
np.array([1,2,3,4,5]) + np.array([9,8,7,6,5])                 # element-wise addition
np.array([1,2,3,4,5]) * 10                                    # element-wise multiplication
np.array([1,2,3,4,5]) >= 3                                    # logical operations
np.dot(np.array([[1,2],[3,4]]), np.array([[9,8],[7,6]]))      # matrix operations
np.vectorize(lambda x: x**2 + 2*x + 1)(np.array([1,2,3]))     # custom functions
```

The logical form returns a **boolean array**, which is what makes `df[df.quantity >= 3]` work: the mask is computed vectorised and then used to select.

> `np.vectorize` is the odd one out. It is a convenience wrapper that loops in Python under the hood, so it buys readability, **not speed**. The docs say so outright. If a custom function is the bottleneck, rewrite it in terms of array arithmetic rather than wrapping it.

## 2. The hackathon

From slide 9:

1. Form groups of 4 to 5 students.
2. Download detailed task description and the required dataset from ILIAS.
3. **Solve the tasks 1 to 3 in the group without the use of GenAI.** Elaborate separately and bring best solutions together.
4. Measure time (and memory) usage for individual solutions.
5. If all tasks are solved, improve your solution with GenAI.

> Point 3 is a constraint on how the three tasks get solved, and point 5 is the release valve. That is why there is no solutions file in this folder, only the empty prep notebook. Once the group has a working solution, point 5 explicitly invites a second pass.

### The three tasks

**Task 1: Regional Category Performance.** Create a summary table showing total revenue and average order value per `region` and `category`. Calculate the percentage contribution of each region-category pair to total global revenue.

**Task 2: The "Churn" Predictor.** For each user, calculate the average time gap between transactions. Identify users who have a decreasing trend in transaction frequency (i.e., the time gap between their last 3 transactions is shorter than the gap between their first 3). Return the top 10 users with the most significant improvement.

**Task 3: Off-Day Statistics.** Extend the dataset with two columns, **Weekday** and **Holiday**. Transform `timestamp` into a datetime object and classify each day as "Weekend" or "Workday". Identify which workday in each canton of `region` is a holiday, using the PyPI package **holidays**. Compare for each canton the statistical distribution of number of transactions for holidays with weekend days. Are customers more active on holidays?

## 3. The dataset

"Global E-Commerce Transaction Log", 1 million observations. Every claim in the task sheet checks out against the generated file:

| Column | Type | Verified |
| --- | --- | --- |
| `transaction_id` | int | 1 to 1,000,000, all unique |
| `timestamp` | datetime | 2025-01-01 00:00:11 to 2026-10-30 23:59:20, 667 days, file sorted ascending |
| `user_id` | string | 50,000 unique, `U000001` style |
| `product_id` | string | 10,000 unique, `P00001` style |
| `category` | string | 10, `Cat_A` to `Cat_J` |
| `quantity` | int | 1 to **9** |
| `unit_price` | float | 10.00 to 500.00, mean 255.07 |
| `discount_code` | string, nullable | 20 codes, applied to ~20% of rows |
| `region` | string | Lucerne, Zurich, Valais |
| `payment_method` | string | Credit Card, Debit Card, PayPal, Crypto |

Loaded naively the frame occupies **388 MB** of RAM, which is worth knowing before anyone writes a per-row loop over it.

> `quantity` tops out at **9**, not 10. `np.random.randint(1, 10, n)` excludes its upper bound. Nothing in the task depends on it, but do not write "1 to 10" in the report.

### Generating it

The dataset is **not in the repository**: at 74 MB it is roughly 900 times larger than the biggest file currently committed, and git stores every revision of it forever. [`exercise/data_gen.py`](exercise/data_gen.py) is committed instead, and `ecommerce_data.csv` is in `.gitignore`.

```bash
cd sw11/exercise
python data_gen.py
```

`np.random.seed(42)` is set at the top, so every group member who runs this gets a byte-identical file and your numbers will agree.

## 4. Before you start

Four things that will cost time if you meet them cold.

### 4.1 `discount_code` is 80% NaN after loading, and not for the reason you think

The generator writes the **literal string `'NA'`** for rows without a discount:

```python
np.where(np.random.random(n_rows) < 0.2, np.random.choice(discount_codes, n_rows), 'NA')
```

`'NA'` is in pandas' default list of missing-value markers, so `pd.read_csv` converts all 799,721 of them to `NaN`. The column then reads as "80% missing data" when it actually means "80% of orders had no discount", which is a completely different thing and changes how you justify handling it in the report.

If you want the distinction back:

```python
pd.read_csv("ecommerce_data.csv", keep_default_na=False)
```

Either choice is defensible. Making it silently is not.

### 4.2 Chained assignment is a silent no-op

Covered in [1.2](#12-the-slides-for-loop-does-not-run-on-pandas-30). Any `df['x'][i] = ...` or `df[mask]['x'] = ...` in your solution writes nothing on pandas 3.0 and raises only a warning. Use `.loc` / `.iloc` with a single indexer.

### 4.3 The canton codes for task 3

All three regions exist as subdivisions in `holidays` 0.110:

| Region | Code | Holidays in 2025 |
| --- | --- | --- |
| Lucerne | `LU` | 13 |
| Zurich | `ZH` | 9 |
| Valais | `VS` | 9 |

```python
import holidays
h = holidays.country_holidays("CH", subdiv="LU", years=[2025, 2026])
```

Lucerne having noticeably more than the other two is real, not a bug: it keeps Berchtoldstag, Fronleichnam, Mariä Himmelfahrt, Allerheiligen and Mariä Empfängnis, which Zurich does not.

Mind the word **workday** in the task. Some holidays land on a weekend — Allerheiligen 2025 falls on a Saturday in both LU and VS — and those are not workdays, so they do not belong in the workday-holiday set.

### 4.4 The timestamps are uniform by construction

From `data_gen.py`:

```python
data['timestamp'] = pd.to_datetime(start_date.timestamp() + np.random.randint(0, total_seconds, n_rows), unit='s')
```

Every transaction gets a uniformly random instant in the 667-day window, independent of everything else in the row. There is no weekday effect, no holiday effect and no seasonality built into this data, because nothing in the generator puts one there.

So for task 3, expect the honest answer to be **no measurable difference**, with whatever gap you see being sampling noise on roughly 1,500 transactions per day. That is a finding, not a failure, and the write-up is stronger for saying so and pointing at the generator than for reporting a 2% difference as if it meant something. The task is still worth doing properly: building the Weekday and Holiday columns and comparing the distributions is the skill being assessed.

---

## Key terms

| Term | Meaning |
| --- | --- |
| Vectorized operation | one operation applied across a whole Series or DataFrame, looping in machine code |
| `apply(axis=1)` | row-wise Python callback, convenient and roughly 3,000× slower than vectorised here |
| Copy-on-Write | pandas 3.0 default, makes chained assignment a no-op |
| Chained assignment | `df['x'][i] = v`, two indexing steps, writes to a temporary |
| `tracemalloc` | standard-library peak-allocation tracker, what rule 4 wants for memory |
| `np.vectorize` | readability wrapper that still loops in Python, not a speed-up |
| Average order value | revenue divided by number of orders, needed per region-category pair in task 1 |

## Further reading

- [pandas: Copy-on-Write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html)
- [pandas: enhancing performance](https://pandas.pydata.org/docs/user_guide/enhancingperf.html)
- [`tracemalloc`](https://docs.python.org/3/library/tracemalloc.html)
- [`holidays` on PyPI](https://pypi.org/project/holidays/)
- [NumPy: why `np.vectorize` is not for performance](https://numpy.org/doc/stable/reference/generated/numpy.vectorize.html)
