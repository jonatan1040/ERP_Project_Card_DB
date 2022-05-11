import os


class DownloadFileOp:
    def __init__(self, filename: str, segment_size: int):
        self.file = None
        self.filename = filename
        self.segment_size = segment_size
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

    def get_filename(self):
        return self.filename

    def read_data(self):
        return self.file.read(self.segment_size)

    def get_segment_size(self):
        return self.segment_size
