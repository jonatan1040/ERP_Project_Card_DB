import requests
import xmltodict


class GetJabilXML:
    def __init__(self, serial_number):
        self.r = None
        self.SN = serial_number  # 29200100000100

    def get_data_from_serial_number(self):
        service = r'http://itmarm0app01/WSHiSky/HiSky.asmx/GetDataFromSerialNumber'
        payload = {'SerialNumber': {self.SN}}
        # POST with parameters
        self.r = requests.post(service, data=payload)
        # URL, Response and Status
        res = self.r.text
        try:
            if self.r.status_code == 200:
                return res
        except Exception as e:
            print(
                f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")

    def get_terminal_name_from_jabil_xml(self):
        res = xmltodict.parse(self.r.text)
        res = res["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        res = dict(filter(lambda item: item[0].endswith('_PN'), res.items()))
        pn_values = []
        for k, v in res.items():
            pn_values.append(v)
        # print(pn_values[0])
        return pn_values[0]


if __name__ == "__main__":
    jabil_init = GetJabilXML('29300000000004')
    jabil_xml = jabil_init.get_data_from_serial_number()
    terminal_name = jabil_init.get_terminal_name_from_jabil_xml()
    print(jabil_xml)
    print(terminal_name)
