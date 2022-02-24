import copy
import json
import logging
import pprint
import re
from datetime import datetime
import xmltodict
import numpy as np
import pandas as pd
import pymongo
from Tests import commFunctions
import TesterGUI.init_gui as im
from revisionning.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML

pp = pprint.PrettyPrinter(indent=1)


class CreateDataExcel:
    def __init__(self, source_path, output_path):
        self.source_path = source_path
        self.output_path = output_path
        self.xlsx_file = pd.ExcelFile(self.source_path)
        self.data_sheet = pd.read_excel(self.xlsx_file)  # open Excel file
        self.data_sheet1 = None
        self.col_length = None

    def get_data_frame_from_excel(self):
        self.col_length = len(self.data_sheet.columns)  # check by col length which Excel format we opened
        if self.col_length == 5:  # excel format 1
            terminal_version = self.data_sheet.loc[0, ["Part Number", "Rev"]]
            self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0:2])
            part_number = terminal_version.iloc[0]
            rev = terminal_version.iloc[1]
            d = {'Part Number': [part_number], 'Description': [np.nan], 'Unnamed: 2': [np.nan], 'Unnamed: 3': [np.nan],
                 'Rev': [rev]}
            added_series = pd.DataFrame(data=d)
            col_names = self.data_sheet.iloc[0].copy()
            d1 = {'Part Number': [col_names.iloc[0]], 'Description': [col_names.iloc[1]],
                  'Unnamed: 2': [col_names.iloc[2]], 'Unnamed: 3': [col_names.iloc[3]],
                  'Rev': [col_names.iloc[4]]}
            added_series1 = pd.DataFrame(data=d1)
            self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0])
            self.data_sheet = pd.concat([added_series1, added_series, self.data_sheet], ignore_index=True)
        if self.col_length == 11:  # excel format 2
            self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0:14])
        for k, v in self.data_sheet.items():  # set the cols names according to the cols row
            if v.iloc[0] == "REV":  # if Excel has col REV instead Rev we change it to have unity between files
                v.iloc[0] = "Rev"
            self.data_sheet = self.data_sheet.rename(
                columns={k: v.iloc[0]})

            # section for getting all rows that have value in their Rev col
        self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0])
        self.data_sheet1 = self.data_sheet.reset_index(drop=True)
        if self.col_length == 5:  # excel format 1
            data_sheet2 = pd.DataFrame({'Part Number': [self.data_sheet.loc[1, ["Part Number", "Rev"]].iloc[0]],
                                        'Rev': [self.data_sheet.loc[1, ["Part Number", "Rev"]].iloc[1]]})
            self.data_sheet1 = self.data_sheet1.loc[self.data_sheet1["Rev"].notna(), ["Part Number", "Rev"]]
            self.data_sheet1 = self.data_sheet1.reset_index(drop=True)
            for k, v in self.data_sheet1.items():
                if k == 'Rev':
                    for k1, v1 in v.items():
                        if type(v1) == str:
                            test_obj = re.match('(?!^\d+$|Rev|\d.0+$)^.+$', v1)
                            if test_obj:
                                data_sheet2 = pd.concat([data_sheet2, self.data_sheet1.loc[[k1]]],
                                                        ignore_index=True)
            self.data_sheet1 = data_sheet2
        if self.col_length == 11:  # excel format 2
            self.data_sheet1 = self.data_sheet1.loc[self.data_sheet1["Rev"].notna(), ["Part No", "Rev"]]
        self.data_sheet1 = self.data_sheet1.reset_index(drop=True)
        return self.data_sheet1

    def create_excel_from_data_frame(self):
        # section for creating excel with a book and sheet
        startrow = 2
        writer = pd.ExcelWriter(self.output_path, engine='xlsxwriter')
        workbook = writer.book
        worksheet = workbook.add_worksheet('hardware Versions')
        writer.sheets['hardware Versions'] = worksheet

        # set the cols name in the new excel
        worksheet.write_string(0, 1, "Part Number")
        worksheet.write_string(0, 2, "Rev")

        # set the terminal rev in the first row of the new excel
        if self.col_length == 5:
            worksheet.write_string(startrow - 1, 0, str(startrow - 2))
            worksheet.write_string(startrow - 1, 1, self.data_sheet1.iloc[[0], [0]].to_string(header=None, index=False))
            worksheet.write_string(startrow - 1, 2, self.data_sheet1.iloc[[0], [1]].to_string(header=None, index=False))
        if self.col_length == 11:
            startrow = 1

        for k, v in self.data_sheet1.items():  # looping each col in the sheet
            if k == 'Rev':
                for k1, v1 in v.items():  # looping each row in a col
                    if type(v1) == str:
                        test_obj = re.match('(?!^\d+$|Rev|\d.0+$)^.+$', v1)
                        startcol = 0
                        if test_obj:
                            d = self.data_sheet1.iloc[[k1], [0]].to_string(header=None, index=False)
                            d1 = self.data_sheet1.iloc[[k1], [1]].to_string(header=None, index=False)
                            worksheet.write_string(startrow, startcol, str(startrow - 1))
                            startcol += 1
                            worksheet.write_string(startrow, startcol, d)
                            startcol += 1
                            worksheet.write_string(startrow, startcol, d1)
                            startrow += 1
        writer.save()

    def data_frame_to_json(self):
        json_result = self.data_sheet1.to_json(orient="index")
        dict_json = json.loads(json_result)
        return dict_json


class MongoEcos:
    def __init__(self):
        # self.final_dict = final__dict
        try:
            self.MONGO_DB_PASSWORD = "MG841752!"
            self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/testDB'
            self.myclient = pymongo.MongoClient(self.con_str)
            self.mydb = self.myclient.testDB
            self.col_name = "Ecos_versions"
            self.collection = self.mydb[self.col_name]

        except Exception as e:
            print("Error in mongo connection is:", e)

    def hisky_eco_json(self):
        return self.collection.find_one(
            {"Name": 'hisky_eco'},  # self.terminal_type self.stORdy = stORdy
        )

    def jabil_eco_json(self, sn):
        return self.collection.find_one(
            {"Name": 'jabil_eco','Serial_Number': sn},  # self.terminal_type self.stORdy = stORdy
        )

    def upload_terminal_version_file_to_mongo(self, final_dict):
        if final_dict['Name'] == "hisky_eco":
            try:
                self.collection.update_one(
                    {'Name': final_dict['Name']},
                    {"$set": final_dict},
                    upsert=True
                )
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)
        elif final_dict['Name'] == "jabil_eco":
            try:
                self.collection.update_one(
                    {'Name': final_dict['Name'],'Serial_Number': final_dict['Serial_Number']},
                    {"$set": final_dict},
                    upsert=True
                )
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)


class XmlToDataframe:
    def __init__(self):
        # self.xml = xml
        # self.hi_sky_eco = hi_sky_eco
        self.db = MongoEcos()  # connect to mongodb
        self.hisky_eco = self.db.hisky_eco_json()
        self.jabil_ecos = GetJabilXML()
        self.jabilXML = self.jabil_ecos.get_data_from_serial_number()

    def create_jabil_dict(self):
        # open the file
        # fileptr = open(self.xml, "r")
        # fileptr = open('Dummy.xml', "r")

        # read xml content from the file
        # xml_content = fileptr.read()

        # change xml format to ordered dict
        my_ordered_dict = xmltodict.parse(self.jabilXML)
        # my_ordered_dict = self.xml
        my_ordered_dict = my_ordered_dict["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        # print(my_ordered_dict)

        HSK_DKU8_IDV2_SN = ''
        HSK_DKU8a_IDV2_PN = ''
        HSK_DKU8_IDV2_REV = ''
        ELC000125_SN = ''
        ELC000125_PN = ''
        ELC000125_REV = ''
        CPLD_RX_SN = ''
        CPLD_RX_PN = ''
        CPLD_RX_REV = ''
        ELC000127_SN = ''
        ELC000127_PN = ''
        ELC000127_REV = ''
        CPLD_TX_SN = ''
        CPLD_TX_PN = ''
        CPLD_TX_REV = ''
        PIC_SN = ''
        PIC_PN = ''
        PIC_REV = ''
        ELC000138_SN = ''
        ELC000138_PN = ''
        ELC000138_REV = ''
        ST_SN = ''
        ST_PN = ''
        ST_REV = ''
        FLASH_SN = ''
        FLASH_PN = ''
        FLASH_REV = ''
        ELC134_SN = ''
        ELC134_PN = ''
        ELC134_REV = ''

        for key, value in my_ordered_dict.items():
            if key != '@diffgr:id' and key != '@msdata:rowOrder' and key != '@diffgr:hasChanges':
                if key == 'HSK_DKU8_IDV2_SN':
                    HSK_DKU8_IDV2_SN = value
                elif key == 'HSK_DKU8_IDV2_PN':
                    HSK_DKU8_IDV2_PN = value
                elif key == 'HSK_DKU8_IDV2_REV':
                    HSK_DKU8_IDV2_REV = value
                elif key == 'ELC000125_SN':
                    ELC000125_SN = value
                elif key == 'ELC000125_PN':
                    ELC000125_PN = value
                elif key == 'ELC000125_REV':
                    ELC000125_REV = value
                elif key == 'CPLD_RX_SN':
                    CPLD_RX_SN = value
                elif key == 'CPLD_RX_PN':
                    CPLD_RX_PN = value
                elif key == 'CPLD_RX_REV':
                    CPLD_RX_REV = value
                elif key == 'ELC000127_SN':
                    ELC000127_SN = value
                elif key == 'ELC000127_PN':
                    ELC000127_PN = value
                elif key == 'ELC000127_REV':
                    ELC000127_REV = value
                elif key == 'CPLD_TX_SN':
                    CPLD_TX_SN = value
                elif key == 'CPLD_TX_PN':
                    CPLD_TX_PN = value
                elif key == 'CPLD_TX_REV':
                    CPLD_TX_REV = value
                elif key == 'PIC_SN':
                    PIC_SN = value
                elif key == 'PIC_PN':
                    PIC_PN = value
                elif key == 'PIC_REV':
                    PIC_REV = value
                elif key == 'ELC000138_SN':
                    ELC000138_SN = value
                elif key == 'ELC000138_PN':
                    ELC000138_PN = value
                elif key == 'ELC000138_REV':
                    ELC000138_REV = value
                elif key == 'ST_SN':
                    ST_SN = value
                elif key == 'ST_PN':
                    ST_PN = value
                elif key == 'ST_REV':
                    ST_REV = value
                elif key == 'FLASH_SN':
                    FLASH_SN = value
                elif key == 'FLASH_PN':
                    FLASH_PN = value
                elif key == 'FLASH_REV':
                    FLASH_REV = value
                elif key == 'ELC134_SN':
                    ELC134_SN = value
                elif key == 'ELC134_PN':
                    ELC134_PN = value
                elif key == 'ELC134_REV':
                    ELC134_REV = value
                # print(key, value)

        # print(f"test {HSK_DKU8_IDV2_PN}")
        jabil_eco = {
            'Name': 'jabil_eco',
            'Date': datetime.now(),
            'Serial_Number': HSK_DKU8_IDV2_SN,
            'Part_Number': HSK_DKU8_IDV2_PN,
            'Rev': HSK_DKU8_IDV2_REV,
            'Children': [
                {
                    'Serial_Number': ELC000125_SN,
                    'Part_Number': ELC000125_PN,
                    'Rev': ELC000125_REV,
                    'Children': [
                        {
                            'Serial_Number': CPLD_RX_SN,
                            'Part_Number': CPLD_RX_PN,
                            'Rev': CPLD_RX_REV,
                            'Children': [],
                        },
                    ],
                },
                {
                    'Serial_Number': ELC000127_SN,
                    'Part_Number': ELC000127_PN,
                    'Rev': ELC000127_REV,
                    'Children': [
                        {
                            'Serial_Number': CPLD_TX_SN,
                            'Part_Number': CPLD_TX_PN,
                            'Rev': CPLD_TX_REV,
                            'Children': [],
                        },
                        {
                            'Serial_Number': PIC_SN,
                            'Part_Number': PIC_PN,
                            'Rev': PIC_REV,
                            'Children': [],
                        },
                    ],
                },
                {
                    'Serial_Number': ELC000138_SN,
                    'Part_Number': ELC000138_PN,
                    'Rev': ELC000138_REV,
                    'Children': [
                        {
                            'Serial_Number': ST_SN,
                            'Part_Number': ST_PN,
                            'Rev': ST_REV,
                            'Children': [],
                        },
                        {
                            'Serial_Number': FLASH_SN,
                            'Part_Number': FLASH_PN,
                            'Rev': FLASH_REV,
                            'Children': [],
                        },
                    ],
                },
                {
                    'Serial_Number': ELC134_SN,
                    'Part_Number': ELC134_PN,
                    'Rev': ELC134_REV,
                    'Children': [],
                },
            ],
        }

        self.db.upload_terminal_version_file_to_mongo(jabil_eco)
        # print(jabil_eco)


    def compare_ecos(self):
        jabil_eco = self.db.jabil_eco_json('29200100000100')
        # if jabil_eco['Part_Number'] == self.hisky_eco['Part_Number']:
        #     print("True")
        # else:
        #     print('False')
        # jabil_eco_json = json.dumps(jabil_eco, sort_keys=True, default=str)
        # hisky_eco_json = json.dumps(self.hisky_eco, sort_keys=True, default=str)
        # print(jabil_eco_json == hisky_eco_json)
        # pp.pprint(hisky_eco)
        # pp.pprint(jabil_eco)


if __name__ == "__main__":
    # CreateDataInits = CreateDataExcel('./rev_from_rachli/hsk_dku8_idv2_-3.xlsx',
    #                                   './rachli_revisions/terminal_versions.xlsx')  # path to source file,path to output file
    # data_frame_from_excel = CreateDataInits.get_data_frame_from_excel()
    # CreateDataInits.create_excel_from_data_frame()
    # json1 = CreateDataInits.data_frame_to_json()
    #
    # CreateDataInits1 = CreateDataExcel('./rev_from_rachli/elc000125-v2_rev_-2.xlsx',
    #                                    './rachli_revisions/terminal_versions2.xlsx')
    # data_frame_from_excel1 = CreateDataInits1.get_data_frame_from_excel()
    # CreateDataInits1.create_excel_from_data_frame()
    # json2 = CreateDataInits1.data_frame_to_json()
    #
    # CreateDataInits2 = CreateDataExcel('./rev_from_rachli/elc000127-v2_rev_-1.xlsx',
    #                                    './rachli_revisions/terminal_versions3.xlsx')
    # data_frame_from_excel2 = CreateDataInits2.get_data_frame_from_excel()
    # CreateDataInits2.create_excel_from_data_frame()
    # json3 = CreateDataInits2.data_frame_to_json()
    #
    # racheli_dict = {
    #     'name': 'racheli_dict',
    #     'Part Number': json1['0']['Part Number'],
    #     'Rev': json1['0']['Rev'],
    #     'children': [
    #         {
    #             'Part Number': json1['1']['Part Number'],
    #             'Rev': json1['1']['Rev'],
    #             'children': [
    #                 {
    #                     'Part Number': json2['0']['Part No'],
    #                     'Rev': json2['0']['Rev'],
    #                     'children': [],
    #                 },
    #             ],
    #         },
    #         {
    #             'Part Number': json1['2']['Part Number'],
    #             'Rev': json1['2']['Rev'],
    #             'children': [
    #                 {
    #                     'Part Number': json3['0']['Part No'],
    #                     'Rev': json3['0']['Rev'],
    #                     'children': [],
    #                 },
    #                 {
    #                     'Part Number': json3['1']['Part No'],
    #                     'Rev': json3['1']['Rev'],
    #                     'children': [],
    #                 },
    #             ],
    #         },
    #         {
    #             'Part Number': json1['3']['Part Number'],
    #             'Rev': json1['3']['Rev'],
    #             'children': [],
    #         },
    #         {
    #             'Part Number': json1['4']['Part Number'],
    #             'Rev': json1['4']['Rev'],
    #             'children': [],
    #         },
    #     ],
    # }

    # pp.pprint(f"racheli_dict:{racheli_dict}")

    # commFunctions.updateSnum()
    # commFunctions.unitSerialnum
    # db = MongoEcos()  # connect to mongodb
    # hisky_eco = db.hisky_eco_json()

    # jabil_ecos = GetJabilXML()
    # jabilXML = jabil_ecos.GetAllLinkDataAndPropertyFromSerialNumber()

    # print(f"this is jabilXML: {jabilXML}")

    d = XmlToDataframe()
    d.create_jabil_dict()
    d.compare_ecos()
    # pp.pprint(f"racheli_dict after change:{jabil_dict}")

    # db.upload_terminal_version_file_to_mongo(racheli_dict)  # update_one to mongo
    # db.upload_terminal_version_file_to_mongo(jabil_dict)
