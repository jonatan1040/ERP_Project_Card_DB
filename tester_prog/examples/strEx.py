s1 = '  Hello  World   From Pankaj \t\n\r\tHi There  '
print(s1)
print(s1.split())
print(s1.replace(" ", ""))
print("".join(s1.split()))

s2 = ' 1234   '
print(s2.strip() + 'Hi')

s3 = '1234   '
print(s3+ 'Hi')