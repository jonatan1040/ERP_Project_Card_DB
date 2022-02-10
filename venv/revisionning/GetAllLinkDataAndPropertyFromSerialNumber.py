import requests

print('''-------Service GetAllLinkDataAndPropertyFromSerialNumber--------------------------------
-''')
print(end='\n')
Service1 = r'http://itmarm0app01/WSHiSky/HiSky.asmx/GetAllLinkDataAndPropertyFromSerialNumber'
payload = {'SerialNumber':'22200000000001'}
# POST with parameters
r = requests.post(Service1, data=payload)
# URL, Response and Status
res = r.url
res2 = r.text
print('res is:' + res)
print(end='\n')
print('res2 is:' + res2)
