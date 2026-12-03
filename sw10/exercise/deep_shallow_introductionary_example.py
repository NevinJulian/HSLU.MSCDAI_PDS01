# Object id's
x = 2
y = x
print(id(x))
print(id(y))

a = [1,2]
b = a

print(id(a))
print(id(b))

# Copies and References
x = 2
y = x
x = 3
print(y) # -> ? 

a = [1,2]
print(a)
print(id(a))
b = a
a[1] = 99
print(a)
print(id(a))
print(a)
print(b) # -> ? 

# Deep vs. Shallow copies
a = [1, 2, [1,2], 3]
b = a.copy()

print(id(a))
print(id(b))

a[2][0] = "z"
print(a)
print(b)  # -> ?

a[0] = "z"

# deep
import copy
a = [1, 2, [1,2], 3]
b = copy.deepcopy(a)

print(id(a))
print(id(b))

a[0] = "z"
print(a)
print(b)

a[2][1] = "z"
print(a)
print(b)


# DataFrame Example
import pandas as pd

df = pd.DataFrame({"a": [1,2,3], "b": ["x","y","z"]})

def drop_b_column(mydf):
    cdf = mydf
    cdf.drop("b", axis=1, inplace=True)
    print(cdf)

drop_b_column(df)

print(df)  # -> ?
