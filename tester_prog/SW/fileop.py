import os
import math


class DownloadFileOp:
    def __init__(self, filename: str, read_count: int):
        self.file = None
        self.filename = filename
        self.read_count = read_count
        self.file_size = 0

    def open_file(self):
        self.file = open(self.filename, "rb")

    def close_file(self):
        self.file.close()

    def get_file_size(self):
        if self.file_size == 0:
            st = os.stat(self.filename)
            self.file_size = st.st_size
        return self.file_size

    def read_data(self):
        return self.file.read(self.read_count)


# if __name__ == '__main__':
#     downloadFile = DownloadFileOp('c:/temp/KU0.8.zip', 1000)
#     downloadFile.get_file_size()
#     print(f'File {downloadFile.filename} size is {downloadFile.file_size}')
#     num_of_pkt = downloadFile.file_size / downloadFile.read_count
#     frac, whole = math.modf(num_of_pkt)
#     if frac > 0:
#         total_num_of_pkt = int(whole + 1)
#     else:
#         total_num_of_pkt = int(whole)
#
#     print(f'Total pkt num {int(total_num_of_pkt)}')
#     print(f'Pkt size {downloadFile.read_count}')
#     if frac > 0:
#         print(f'Last pkt size {round(frac * downloadFile.read_count)}')
#
#     downloadFile.open_file()
#
#     for i in range(1, total_num_of_pkt + 1):
#         read_bytes = downloadFile.read_data()
#         print(f'Read {i} got {len(read_bytes)}')
#
#     downloadFile.close_file()
