import requests

from Tests import commFunctions


class CreatJabilEcos:
    def __init__(self):
        # commFunctions.updateSnum()
        self.SN = "29200100000098"  # commFunctions.unitSerialnum

    def GetAllLinkDataAndPropertyFromSerialNumber(self):
        # print('''-------Service GetAllLinkDataAndPropertyFromSerialNumber--------------------------------
        # -''')
        # print(end='\n')
        Service1 = r'http://itmarm0app01/WSHiSky/HiSky.asmx/GetAllLinkDataAndPropertyFromSerialNumber'
        payload = {'SerialNumber': {self.SN}}
        # POST with parameters
        r = requests.post(Service1, data=payload)
        # URL, Response and Status
        res = r.url
        res2 = r.text
        # print('res is:' + res)
        # print('res2 is:' + res2)
        # print(end='\n')
        # print(f'{r.status_code}')
        try:
            if r.status_code == 200:
                return res2
        except Exception as e:
                print(f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")


if __name__ == "__main__":
    jabil_ecos = CreatJabilEcos()
    jabil_xml = jabil_ecos.GetAllLinkDataAndPropertyFromSerialNumber()
    print(jabil_xml)
