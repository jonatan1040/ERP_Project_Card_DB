import requests

from Tests import commFunctions


class GetJabilXML:
    def __init__(self):
        # commFunctions.updateSnum()
        self.SN = "29200100000100"  # commFunctions.unitSerialnum 29200100000098

    def get_data_from_serial_number(self):
        # print('''-------Service GetAllLinkDataAndPropertyFromSerialNumber--------------------------------
        # -''')
        # print(end='\n')
        Service1 = r'http://itmarm0app01/WSHiSky/HiSky.asmx/GetDataFromSerialNumber'
        payload = {'SerialNumber': {self.SN}}
        # POST with parameters
        r = requests.post(Service1, data=payload)
        # URL, Response and Status
        res = r.url
        res2 = r.text
        # print('res is:' + res)
        # print('res2 is:' + res2)
        # print(end='\n')
        print(f'r.status_code: {r.status_code}')
        print(f'r.content: {r.content}')
        try:
            if r.status_code == 200:
                return res2
        except Exception as e:
            print(
                f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")


if __name__ == "__main__":
    jabil_ecos = GetJabilXML()
    jabil_xml = jabil_ecos.get_data_from_serial_number()
    print(jabil_xml)
