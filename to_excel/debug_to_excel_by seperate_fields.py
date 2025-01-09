import pandas as pd
from pymongo import MongoClient
from datetime import datetime
import os

from aws.get_mongodb_cradentials_from_aws import GetMongoCredentialsFromAws

aws_mongo_crad = GetMongoCredentialsFromAws()
mongo_uri, mongo_password = aws_mongo_crad.get_mongo_credentials()

client = MongoClient(mongo_uri)
tester = 8   # int of tester number
db_name = f"tester{tester}-IT-jabil"
db = client[db_name]
collection = db["general_tester_data"]


def get_last_ones(number_including_last):
    """"
    this function checks for the number of items in the collection (number of tests) then with a user input of a
     number of tests from the last returns a list of the last ids, to be used in another function.
     :param number_including_last = int
     example: number in collection (647) number_including_last (=3) output = [645,646,647]
    """
    ids_in_collection = collection.count_documents({})
    ids_list = []
    for i in range(ids_in_collection - number_including_last + 1, ids_in_collection + 1):
        ids_list.append(i)
    return ids_list


# ids_list = get_last_ones(15)
# print(ids_list)


def from_date_to_id(start_date, end_date):
    """"
    this function receives a start date and an end date and returns a list of ids that occured between these two dates
    (including the end date). to then be used in another function.
    :param start_date, end_date = string of day/month/year ("7/7/2023", "12/7/2023")
    """
    start_day, start_month, start_year = start_date.split("/")
    start_day = int(start_day)
    start_month = int(start_month)
    start_year = int(start_year)
    end_day, end_month, end_year = end_date.split("/")
    end_day = int(end_day)
    end_month = int(end_month)
    end_year = int(end_year)
    data = []
    result = collection.find()
    for document in result:
        data.append(document)
    ids_list = []
    for i, test in enumerate(data):
        test_date = test['Test_Date_start']
        test_id = test['_id']
        datetime_obj = datetime.strptime(test_date, "%Y-%m-%d %H:%M:%S.%f")
        day = datetime_obj.day
        month = datetime_obj.month
        year = datetime_obj.year
        if start_year <= year <= end_year and start_month <= month <= end_month and start_day <= day <= end_day:
            ids_list.append(test_id)
    return ids_list


ids_list = from_date_to_id("20/11/2023", "23/11/2023")
print(ids_list)


def calc_duration(start, end):
    """"
    function that receives a datetime format of date+time as a start and end, strips the format and calculates the
    minutes between the times. returns an int of the duration in minutes.
    :param start, end = general datetime string ('2023-05-10 15:21:59.712029')
    """
    start_datetime = datetime.strptime(start, '%Y-%m-%d %H:%M:%S.%f')
    end_datetime = datetime.strptime(end, '%Y-%m-%d %H:%M:%S.%f')
    time_diff = end_datetime - start_datetime
    minutes = time_diff.total_seconds() // 60
    seconds = time_diff.total_seconds() % 60
    duration = f"{int(minutes):02}:{int(seconds):02}"
    return duration


def transfer_sn_to_ids(sn):
    """"
    function that receives a serial number and returns a list of ids (or id) of its runs. to be used later in another
    function.
    :param sn = int (29500000000942)
    """
    data = []
    ids = []
    serial_number_query = eval("{'SN':'%d'}" % sn)
    result = collection.find(serial_number_query)
    for document in result:
        data.append(document)
    for i, test in enumerate(data):
        id = test['_id']
        ids.append(id)
    return ids


# print(transfer_sn_to_ids(29200100000086))


def group_values_into_lists(lst):
    result = []
    for i in range(0, len(lst), 4):
        result.append(lst[i:i + 4])
    return result


def all(sn_or_ids_list):
    all_data = []  # all data for excel
    first_num = sn_or_ids_list[0]  # first value of user-input list
    num_chars = len(str(first_num))  # checks the len of the first value
    if num_chars == 14:  # if the length is 14 it's a serial numbers so the given list is serial numbers
        print("received serial numbers")
        ids_of_test_lists = []  # empty list for id values of serial numbers
        for sn in sn_or_ids_list:  # goes over all the gicen serial numbers
            id_of_test = transfer_sn_to_ids(sn)  # changes from given serial numbers to ids for the rest of code
            ids_of_test_lists.append(id_of_test)
            ids_of_test = [value for sublist in ids_of_test_lists for value in sublist]  # new list that removes the
            # fact there were lists inside lists
    else:  # if length isnt 14 digits so its a list of ids and dont need to be converted
        print("received ids")
        ids_of_test = sn_or_ids_list
    print(ids_of_test)
    for id_of in ids_of_test:  # for every id in the given ids list (whether was ids from user or converted from
        # serial numbers)
        id_query = eval("{'_id':%d}" % id_of)  # mongodb query of searching by _id
        data = []  # empty list for data pulled from mongodb.find
        result = collection.find(id_query)  # query search output
        for document in result:
            data.append(document)  # appends inside data
        lists = []  # empty lists for all requested data
        for i, test in enumerate(data):  # for every id
            _id = test['_id']
            sn = test['SN']  # if received ids so must search for serial number
            status = test['Final_test_result']
            start_date = test['Test_Date_start']
            end_date = test['Test_Date_end']
            try:  # wrapped in try except because if theres no end date it wont be able to calculate duration
                duration = calc_duration(start_date, end_date)
            except ValueError:
                duration = 0  # if there was no end time should use 0
                pass
            try:  # tries to gather serial numbers of children. wrapped in try because of changes in syntaxes
                for child in test['ecos_test_result']['ecos_result']['Children']:
                    if child['Part_Number'] == 'ELC000125-V2':
                        rx_serial_number = child['Serial_Number']
                    if child['Part_Number'] == 'ELC000127-V2':
                        tx_serial_number = child['Serial_Number']
                    if child['Part_Number'] == 'ELC000138-V03' or child['Part_Number'] == 'ELC000138-V01':  # supports
                        # both V3 and V1
                        digital_serial_number = child['Serial_Number']
                    if child['Part_Number'] == 'ELC134-V1':
                        power_serial_number = child['Serial_Number']
            except KeyError:
                rx_serial_number, tx_serial_number, digital_serial_number, power_serial_number = "x", "x", "x", "x"
                pass
            # try:
            #     tcxo_pout = test['tcxo_test_result']['tcxo_result']['pout']
            # except KeyError:
            #     pass
            try:  # tries to get p1db results. is wrapped in try because of tests ending before (like eirp) so there
                # wont be values
                p1db_selected_tpc = test['p1db_test_result']['p1db_results']['p1db_selected_tpc']
                p1db_sat = test['p1db_test_result']['p1db_results']['p1db_sat']
                p1db_pout_in_wp = test['p1db_test_result']['p1db_results']['p1db_pout_in_wp']
                p1db_rftemp = test['p1db_test_result']['p1db_results']['p1db_Rftemp'][0]
            except KeyError:
                p1db_selected_tpc,p1db_sat, p1db_pout_in_wp, p1db_rftemp = "x", "x", "x", "x"  # if test didnt reach that far for results it
                # stays as "x" and not empty/zeroes
                pass

            try:  # tries to get p1db results. is wrapped in try because of tests ending before (like eirp) so there
                gps_duration = test['gps_test_result']['duration']
            except KeyError:
                gps_duration = "x"
                # stays as "x" and not empty/zeroes
                pass

            try:  # try for downlink data pull in case test failed between p1db and downlink
                downlink_ebno = test['downlink_results']['EbNo'][0]
                downlink_avg_enbo = test['downlink_results']['avg_EbNo'][0]
                downlink_freq_offset = test['downlink_results']['Freq_Offset'][0]
                downlink_sync = test['downlink_results']['sync'][0]
                downlink_hw_att = test['downlink_results']['HW_att'][0]
                downlink_hw_att_calculated = test['downlink_results']['HW_att_calculated'][0]
            except KeyError:
                downlink_ebno, downlink_avg_enbo, downlink_freq_offset, downlink_sync, downlink_hw_att, \
                    downlink_hw_att_calculated = "x", "x", "x", "x", "x", "x"  # "x"s if no results to pull
                pass
            try:  # another try because if test failed downlink
                uplink_ebno = test['uplink results']['EbNo'][0]
                uplink_avg_enbo = test['uplink results']['avg_EbNo'][0]
                uplink_freq_offset = test['uplink results']['Freq_Offset'][0]
                uplink_sync = test['uplink results']['sync'][0]
                uplink_dig_att = test['uplink results']['dig_Att'][0]
                uplink_dig_att_calculated = test['uplink results']['dig_att_calculated'][0]
            except (KeyError, IndexError):  # saw index error so added it to regular keyerror
                uplink_ebno, uplink_avg_enbo, uplink_freq_offset, uplink_sync, uplink_dig_att, \
                    uplink_dig_att_calculated = "x", "x", "x", "x", "x", "x"
                pass
            if i >= len(lists):  # if there was more than one id given
                lists.append([])
            lists[i].append(sn)  # appends all the results in given order to every list of every id pull
            lists[i].append(_id)
            lists[i].append(status)
            lists[i].append(start_date)
            lists[i].append(end_date)
            lists[i].append(duration)
            # lists[i].append(tcxo_pout)
            lists[i].append(p1db_selected_tpc)
            lists[i].append(p1db_sat)
            lists[i].append(p1db_pout_in_wp)
            lists[i].append(p1db_rftemp)
            lists[i].append(gps_duration)
            lists[i].append(downlink_ebno)
            lists[i].append(downlink_avg_enbo)
            lists[i].append(downlink_freq_offset)
            lists[i].append(downlink_sync)
            lists[i].append(downlink_hw_att)
            lists[i].append(downlink_hw_att_calculated)
            lists[i].append(uplink_ebno)
            lists[i].append(uplink_avg_enbo)
            lists[i].append(uplink_freq_offset)
            lists[i].append(uplink_sync)
            lists[i].append(uplink_dig_att)
            lists[i].append(uplink_dig_att_calculated)
        for i, lst in enumerate(lists):  # optional print but saves all the lists of data to all_data
            print(lst)
            all_data.append(lst)
    header = ['SN', 'ID', 'Status', 'Start Date', 'End Date', 'Duration', 'P1dB TPC', 'P1dB SAT', 'P1dB WP', 'RF TEMP', 'GPS DURATION', 'Downlink Ebno', 'Downlink Avg EbNo', 'Downlink Freq Offset','Downlink Sync', 'Downlink HW Att',
              'Downlink HW Att Calculated', 'Uplink Ebno', 'Uplink Avg EbNo', 'Uplink Freq Offset', 'Uplink Sync', 'Uplink Dig Att', 'Uplink Dig Att Calculated']  # excel header (first row),
    # default with bold and underline in excel
    df = pd.DataFrame(all_data, columns=header)  # append to pandas dataframe the header and data
    filename = os.path.join(os.path.expanduser("~"), 'Desktop', f'tester{tester}_IT_leia.xlsx')  # the path is whichever user
    # Desktop and file name stated here
    df.to_excel(filename, index=False)  # exports to excel
    print("saved to excel")


all(ids_list)

# all([1087])

# all([29500000000937, 29500000000938, 29500000000939, 29500000000940, 29500000000942, 29500000000970, 29500000000943,
#      29500000000967, 29500000000969, 29500000000971, 29500000000972, 29500000000978, 29500000000979, 29500000001094])

# all([29500000002347, 29500000002216, 29500000002186, 29500000002407, 29500000002213, 29500000002203, 29500000002537,
#      29500000002574, 29500000001949, 29500000001909, 29500000002117, 29500000001963, 29500000002520, 29500000002051,
#      29500000002081, 29500000002180, 29500000002564, 29500000002388, 29500000002229, 29500000002235, 29500000002331,
#      29500000002579, 29500000002408, 29500000002424, 29500000002615, 29500000002369, 29500000002271, 29500000002095])

# all([29200100000086])

client.close()  # closes mongoclient connection
