import logging
import pdb
import pprint
from datetime import datetime
import xmltodict
import pymongo
import TesterGUI.init_gui as im
from Tests.commFunctions import get_params_file, get_eco_part_number, get_eco_rev, set_ecos_results, mongo_db, \
    get_file_debugger, get_serial_number, get_tester_db_name, get_id_for_db_doc, get_db_collection_names, \
    set_16x16_ecos_results
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML


pp = pprint.PrettyPrinter(indent=1)


class MongoEcos16x16():
    def __init__(self):
        self.col_name = None
        self.mydb = ''
        self.manufacturerXML = ''
        # self.tester_params = get_params_file()
        self.collection_names = get_db_collection_names()
        self.g = mongo_db(self.collection_names[35],self.collection_names[34])

    def get_hisky_eco_from_db(self,part_number,rev):
        self.col_name = "hisky_ecos"
        self.db_col = self.g.change_to_another_db_and_col(self.collection_names[35],self.col_name)
        return self.db_col.find_one({"Part_Number":part_number,"Rev":rev, "Enabled": True})

    def get_manufacturer_eco_from_db(self):
        self.col_name = "ecos"
        self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(),self.col_name)
        return self.db_col.find({'Serial_Number': get_serial_number()}).sort("_id", pymongo.DESCENDING).limit(1)

    def save_ecos_to_db(self, final_dict):
        self.col_name = "ecos"
        # if final_dict['Name'] == "hisky_eco":
        #     try:
        #         # self.col_name = "hisky_ecos"
        #         self.db_col = self.g.change_to_another_db_and_col(self.collection_names[35], self.col_name)
        #         self.db_col.insert_one(final_dict)
        #     except Exception as e:
        #         print("Error could not upload the dict with hw&sw versions to mongo because:", e)
        #         get_file_debugger().debug("Error could not upload the dict with hw&sw versions to mongo because:", e)
        # elif final_dict['Name'] == "manufacturer_eco":
        try:
            # self.col_name = "manufacturer_ecos"
            self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
            self.db_col.insert_one(final_dict)

            # add test results to general_tester_data
            myquery = {"_id": get_id_for_db_doc()}
            self.collection_names = get_db_collection_names()
            self.col_name = self.collection_names[14]
            self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
            newvalues = {"$set": {'ecos_test_result': {'ecos_result': final_dict}}}
            self.db_col.update_one(myquery, newvalues)
        except Exception as e:
            print("Error could not upload the dict to mongo because:", e)
            get_file_debugger().debug("Error could not upload the dict to mongo because:", e)


class CreateManufacturerEcos():
    def __init__(self):
        self.db = MongoEcos16x16()  # connect to mongodb
        # self.manufacturer_ecos_as_xml = GetJabilXML(get_serial_number())
        # self.manufacturerXML = self.manufacturer_ecos_as_xml.get_data_from_serial_number()

        # self.tester_params = get_params_file()
        # self.for_jabil_log_file = self.tester_params["for_jabil_log_file"]
        print(f"manufacturer data and hisky eco version retrieved successfully")
        get_file_debugger().debug(f"manufacturer data and hisky eco version retrieved successfully")
        im.logger.log(logging.INFO, f"manufacturer data and hisky eco version retrieved successfully")
        self.collection_names = get_db_collection_names()
        self.eco_terminal_rev = ''
        self.eco_terminal_part_number = ''
        self.init_time = datetime.now()
        self.end_time = 0
        self.test_duration = 0
        self.hisky_eco = None

    def get_hisky_eco_from_db_2(self):
        return self.db.get_manufacturer_eco_from_db()

    def parse_date(self,date_str):
        for fmt in ("%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None  # If date parsing fails

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def create_manufacturer_eco_and_compare_with_hisky(self,rma_status):
        print("check manufacturer and hisky ecos match")
        get_file_debugger().debug("check manufacturer and hisky ecos match")
        im.logger.log(logging.INFO, "check manufacturer and hisky ecos match")
        self.hisky_eco = None

        mycol = self.db.g.change_to_another_db_and_col('assembly', 'general_data')
        doc = mycol.find({'Device_serial_number': str(get_serial_number())}).sort("Date", -1).limit(1)
        doc1 = {}
        for x in doc:
            doc1 = x
        doc = doc1
        # pdb.set_trace()
        col_type = doc["Catalog_number"]

        mycol = self.db.g.change_to_another_db_and_col('assembly', col_type)
        # manufacturer_data = mycol.find({"$or": [{"Device_serial_num": str(get_serial_number())},{"Device_serial_number": str(get_serial_number())}]}).sort("date", pymongo.DESCENDING).limit(1)
        # manufacturer_data = mycol.find({"Device_serial_number": str(get_serial_number())}).sort("Date", pymongo.DESCENDING).limit(1)
        manufacturer_data = list(mycol.find({"Device_serial_number": str(get_serial_number())}))
        sorted_data = sorted(manufacturer_data, key=lambda x: self.parse_date(x['Date']), reverse=True)
        manufacturer_data = sorted_data
        manufacturer_data2 = manufacturer_data[0]
        # for doc in manufacturer_data:
        #     manufacturer_data2 = doc
        # pdb.set_trace()
        if manufacturer_data2 is not None:
            manufacturer_data = dict(manufacturer_data2)
        # need to check this part for 16x16 so i will get the latest doc
        # manufacturer_data = dict(manufacturer_data2)

        print(f"manufacturer data:{manufacturer_data}")
        get_file_debugger().debug(f"manufacturer data:{manufacturer_data}")

        self.hisky_eco = self.db.get_hisky_eco_from_db(manufacturer_data["Device_catalog_number"],manufacturer_data["Device_revision"])
        if self.hisky_eco is not None:
            self.manufacturer_ecos_from_hisky_copy = self.hisky_eco.copy()
            print(f"self.manufacturer_ecos_from_hisky_copy:{self.manufacturer_ecos_from_hisky_copy}")
            get_file_debugger().debug(f"self.manufacturer_ecos_from_hisky_copy:{self.manufacturer_ecos_from_hisky_copy}")

            # for creating the ecos manufacturer Part_Number values needs to be the same as hisky Part_Number!!!
            from Tests.commFunctions import get_manufacturer_name
            self.manufacturer_ecos_from_hisky_copy['Name'] = f'{get_manufacturer_name()}_eco'
            self.manufacturer_ecos_from_hisky_copy['_id'] = get_id_for_db_doc()
            self.manufacturer_ecos_from_hisky_copy['Date'] = datetime.now()
            self.manufacturer_ecos_from_hisky_copy['start_date'] = self.init_time
            self.manufacturer_ecos_from_hisky_copy['rma_status'] = rma_status
            # pdb.set_trace()

            def transform_document(doc):
                # Initialize the result dictionary
                result = {}
                import re
                # Regular expression to match key patterns
                pattern = re.compile(r'^(?P<type>\w+)_(?P<attribute>catalog_number|serial_number|revision)$')

                for key, value in doc.items():
                    if key == "_id" or key == "Date":
                        continue

                    match = pattern.match(key)
                    if match:
                        device_type = match.group('type').capitalize()
                        attribute = match.group('attribute')

                        if device_type not in result:
                            result[device_type] = {}

                        result[device_type][attribute] = value

                return result

            manufacturer_data = transform_document(manufacturer_data)
            # print(f"grouped_data: {grouped_data}")
            # pdb.set_trace()

            # manufacturer eco xml to 3 lists SN/PN/REV
            sns = []
            pns = []
            revs = []
            for device, attributes in manufacturer_data.items():
                pns.append(attributes.get('catalog_number'))
                sns.append(attributes.get('serial_number'))
                revs.append(attributes.get('revision'))
            pn_matches = []
            pn_no_matches = []
            rev_no_match = []
            changed = {}
            eco_results_for_manufacturer = []
            print(f'sns:{sns}')
            print(f'pns:{pns}')
            print(f'revs:{revs}')
            # pdb.set_trace()
            # d is hisky eco copy
            # check hisky part number is exist in manufacturer xml if not exist it will added to pn_no_matches list (but will not be changed in manufacturer eco doc!!)
            # if hisky rev is not equal to manufacturer xml rev it will be saved to manufacturer eco doc and added to rev_no_match list (as long the PN was the same)
            # SN will always saved to manufacturer doc (as long the PN was the same)
            def check_match(d):
                Children = d.get('Children')
                Part_Number = d.get('Part_Number')
                Rev = d.get('Rev')
                Serial_Number = d.get('Serial_Number')
                print(f'sns:{sns}')
                get_file_debugger().debug(f'sns:{sns}')
                print(f'pns:{pns}')
                get_file_debugger().debug(f'pns:{pns}')
                print(f'revs:{revs}')
                get_file_debugger().debug(f'revs:{revs}')
                print(f'pn_matches:{pn_matches}')
                get_file_debugger().debug(f'pn_matches:{pn_matches}')
                print(f'pn_no_matches:{pn_no_matches}')
                get_file_debugger().debug(f'pn_no_matches:{pn_no_matches}')
                print(f'rev_no_match:{rev_no_match}')
                get_file_debugger().debug(f'rev_no_match:{rev_no_match}')
                print(f'changed:{changed}')
                get_file_debugger().debug(f'changed:{changed}')
                print(f'eco_results_for_manufacturer:{eco_results_for_manufacturer}')
                get_file_debugger().debug(f'eco_results_for_manufacturer:{eco_results_for_manufacturer}')
                print(f'Children:{Children}')
                get_file_debugger().debug(f'Children:{Children}')
                print(f'Part_Number:{Part_Number}')
                get_file_debugger().debug(f'Part_Number:{Part_Number}')
                print(f'Rev:{Rev}')
                get_file_debugger().debug(f'Rev:{Rev}')
                print(f'Serial_Number:{Serial_Number}')
                get_file_debugger().debug(f'Serial_Number:{Serial_Number}')
                try:
                    pn_index = pns.index(Part_Number)
                    pn_matches.append(Part_Number)
                    print(f'pn_index:{pn_index}')
                    get_file_debugger().debug(f'pn_index:{pn_index}')
                    if len(pn_no_matches) != 0:
                        print(f'pn_no_matches:{pn_no_matches}')
                        get_file_debugger().debug(f'pn_no_matches:{pn_no_matches}')
                        print(f'pn_no_matches[pn_index]:{pn_no_matches}')
                        get_file_debugger().debug(f'pn_no_matches[pn_index]:{pn_no_matches}')
                        t= {'MST_PN': f'd{pn_no_matches[pn_index]}',
                            'MST_REV': f'd{revs[pn_index]}',
                            'MST_CHECK': "dFAIL"}
                    else:
                        print(f'pn_matches:{pn_matches}')
                        get_file_debugger().debug(f'pn_matches:{pn_matches}')
                        t= {'MST_PN': f'd{pn_matches[pn_index]}',
                            'MST_REV': f'd{revs[pn_index]}',
                            'MST_CHECK': "dPASS"}
                    eco_results_for_manufacturer.append(t)
                    rev_from_to = None
                    sn_from_to = None
                    if revs[pn_index] != Rev:
                        rev_from_to = f"{d['Part_Number']} => {pns[pn_index],d['Rev']} => {revs[pn_index]}"
                        d['Rev'] = revs[pn_index]
                        rev_no_match.append(rev_from_to)
                        eco_results_for_manufacturer[-1]['MST_REV'] = f'd{revs[pn_index]}'
                        eco_results_for_manufacturer[-1]['MST_CHECK'] = 'dFAIL'
                    if sns[pn_index] != Serial_Number:
                        sn_from_to = f"{d['Serial_Number']} => {sns[pn_index]}"
                        d['Serial_Number'] = sns[pn_index]
                    if rev_from_to or sn_from_to:
                        changed[Part_Number] = {'sn': sn_from_to, 'rev': rev_from_to}
                except ValueError:
                    print(f'pn_no_matches before: {pn_no_matches}')
                    get_file_debugger().debug(f'pn_no_matches before: {pn_no_matches}')
                    pn_no_matches.append(Part_Number)
                    print(f'pn_no_matches after: {pn_no_matches}')
                    get_file_debugger().debug(f'pn_no_matches after: {pn_no_matches}')

                if Children and len(Children):
                    for child in Children:
                        check_match(child)

            check_match(self.manufacturer_ecos_from_hisky_copy)

            print(f"eco_results_for_manufacturer: {eco_results_for_manufacturer}")
            get_file_debugger().debug(f"eco_results_for_manufacturer: {eco_results_for_manufacturer}")
            set_16x16_ecos_results(self.manufacturer_ecos_from_hisky_copy)
            print(f"self.manufacturer_ecos_from_hisky_copy:{self.manufacturer_ecos_from_hisky_copy}")
            get_file_debugger().debug(f"self.manufacturer_ecos_from_hisky_copy:{self.manufacturer_ecos_from_hisky_copy}")

            self.create_test_duration()
            self.manufacturer_ecos_from_hisky_copy['duration'] = self.test_duration
            self.manufacturer_ecos_from_hisky_copy['end_date'] = self.end_time

            if not pn_no_matches and not rev_no_match:
                self.manufacturer_ecos_from_hisky_copy.update({'Status': 'Pass'})
                self.db.save_ecos_to_db(self.manufacturer_ecos_from_hisky_copy)
                print("manufacturer and hisky eco - match! saving to DB")
                get_file_debugger().debug("manufacturer and hisky eco - match! saving to DB")
                im.logger.log(logging.INFO, "manufacturer and hisky eco - match! saving to DB")

            else:
                self.manufacturer_ecos_from_hisky_copy.update({'Status': 'Fail'})
                self.db.save_ecos_to_db(self.manufacturer_ecos_from_hisky_copy)
                print("manufacturer and hisky eco - not match! saving to DB")
                get_file_debugger().debug("manufacturer and hisky eco - not match! saving to DB")
                im.logger.log(logging.INFO, "manufacturer and hisky eco - not match! saving to DB")
                print(f"FAIL - manufacturer xml is not matching hisky eco. the mismatch is in: "
                      f"part number {pn_no_matches} or revision{rev_no_match}")
                get_file_debugger().debug(f"FAIL - manufacturer xml is not matching hisky eco. the mismatch is in: "
                      f"part number {pn_no_matches} or revision{rev_no_match}")
                im.logger.log(logging.INFO, f"FAIL - manufacturer xml is not matching hisky eco. the mismatch is in: "
                                            f"part number {pn_no_matches} or revision{rev_no_match}")
            return [pn_no_matches, rev_no_match]
        else:
            return self.hisky_eco