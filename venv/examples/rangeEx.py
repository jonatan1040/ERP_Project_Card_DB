mam = 3
mim = 24
gap = 4

rangeList = range(0,21)
lastNumber = rangeList[len(rangeList)-1:][0]
print(lastNumber)
print(f"rangeList[-1] is {rangeList[-1]}")

rangeList = range(mam, mim, gap)
for x in range(mam, mim, gap):
    print(x)
    lastNumber = rangeList[len(rangeList) - 1:][0]
    print(f"last is {lastNumber}")
    if x == mam or x == lastNumber:
        print("boom")