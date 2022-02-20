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
from revisionning.GetAllLinkDataAndPropertyFromSerialNumber import CreatJabilEcos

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


class UploadVersionJsonToMongo:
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

    def upload_terminal_version_file_to_mongo(self, final_dict):
        if final_dict['name'] == "racheli_dict":
            try:
                self.collection.update_one(
                    {'name': final_dict['name']},
                    {"$set": final_dict},
                    upsert=True
                )
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)
        elif final_dict['name'] == "jabil_dict":
            try:
                self.collection.update_one(
                    {'name': final_dict['name']},
                    {"$set": final_dict},
                    upsert=True
                )
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)


class XmlToDataframe:
    def __init__(self, xml):
        self.xml = xml
        # self.sample_dictianary = sample_dictianary
        # commFunctions.updateSnum()
        self.sample_dictianary = {
            'name': 'jabil_dict',
            'date': datetime.now(),
            'Serial_Number': "29200100000098", #commFunctions.unitSerialnum
            'Part Number': 'None',
            'Rev': 'None',
            'children': [
                {
                    'Part Number': 'None', #json1['1']['Part Number'],
                    'Rev': 'None',
                    'children': [
                        {
                            'Part Number': 'None', #json2['0']['Part No'],
                            'Rev': 'None',
                            'children': [],
                        },
                    ],
                },
                {
                    'Part Number': 'None', #json1['2']['Part Number'],
                    'Rev': 'None',
                    'children': [
                        {
                            'Part Number': 'None', #json3['0']['Part No'],
                            'Rev': 'None',
                            'children': [],
                        },
                        {
                            'Part Number': 'None', #json3['1']['Part No'],
                            'Rev': 'None',
                            'children': [],
                        },
                    ],
                },
                {
                    'Part Number': 'None', #json1['3']['Part Number'],
                    'Rev': 'None',
                    'children': [],
                },
                {
                    'Part Number': 'None', #json1['4']['Part Number'],
                    'Rev': 'None',
                    'children': [],
                },
            ],
        }

    def create_jabil_dict(self):
        # open the file
        # fileptr = open(self.xml, "r")

        # read xml content from the file
        # xml_content = fileptr.read()

        # change xml format to ordered dict
        my_ordered_dict = xmltodict.parse(self.xml)
        # my_ordered_dict = self.xml

        for key, value in my_ordered_dict.items():
            for k, v in value.items():
                if k == "diffgr:diffgram":
                    for k1, v1 in v.items():
                        if k1 == "DocumentElement":
                            for k2, v2 in v1.items():
                                if k2 == "AllLinkData":
                                    i = 0
                                    PN = ''
                                    grandchilde = ''
                                    for v3 in v2:
                                        v3 = dict(v3)
                                        if v3.get('PartNumber') is not None:
                                            if v3['@msdata:rowOrder'] == '0' and \
                                                    self.sample_dictianary['Part Number'] in v3['PartNumber']:
                                                self.sample_dictianary['Rev'] = v3['Revision']
                                            else:
                                                for v4 in self.sample_dictianary['children']:
                                                    if v4['Part Number'] in v3['AssemblyNumber']:
                                                        self.sample_dictianary['children'][i]['Rev'] = v3[
                                                            'AssemblyRevision']
                                                        i += 1
                                        elif v3.get('PartNumber') is None:  # all grandchields from xml
                                            if ('_PN') in v3['Property']:
                                                for v5 in self.sample_dictianary['children']:
                                                    if v5['children']:
                                                        for rec in v5['children']:
                                                            if rec['Part Number'] in v3['Value']:
                                                                PN = v3['Value']
                                                                r = v3['Property'].split('_')
                                                                d = ''
                                                                for j in r[:-1]:
                                                                    d = d + j + '_'
                                                                d = d + 'REV'
                                                                grandchilde = d
                                            elif v3['Property'] == grandchilde:
                                                for v5 in self.sample_dictianary['children']:
                                                    if v5['children']:
                                                        for rec in v5['children']:
                                                            if rec['Part Number'] == PN:
                                                                rec['Rev'] = v3['Value']
                                                grandchilde = ''

        jabil_dict = self.sample_dictianary
        jabil_dict['name'] = 'jabil_dict'
        return jabil_dict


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

    jabil_ecos = CreatJabilEcos()
    jabilXML = jabil_ecos.GetAllLinkDataAndPropertyFromSerialNumber()

    print(f"this is jabilXML: {jabilXML}")
    try:
        d = XmlToDataframe(jabilXML)
        jabil_dict = d.create_jabil_dict()

        # pp.pprint(f"racheli_dict after change:{jabil_dict}")

        db = UploadVersionJsonToMongo()  # connect to mpongodb

        # db.upload_terminal_version_file_to_mongo(racheli_dict)  # update_one to mongo
        db.upload_terminal_version_file_to_mongo(jabil_dict)
    except Exception as e:
        print(f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")
