import math

x = 100
print(math.log(x,10))
print(math.sqrt(x))

print(type(float('30.0')) == str)

def is_float(text):
    # check for nan/infinity etc.
    if text.isalpha():
        return False
    try:
        float(text)
        return True
    except ValueError:
        return False

print(is_float('30.6'))
print(is_float('erez'))
print(is_float('zen'))
print(is_float('10000.6'))


