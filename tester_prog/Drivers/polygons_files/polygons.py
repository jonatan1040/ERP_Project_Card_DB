import pathlib
import gridfs
from Tests.commFunctions import get_file_debugger
import pdb


class Polygons:
    def __init__(self):
        from Tests.commFunctions import get_params_file, get_base_dir,get_db_col
        self.base_dir = get_base_dir()
        self.tester_params = get_params_file()
        self.file_names = ["polygons.json","polygons.md5"]
        self.upload_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["polygons_upload"])
        self.download_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["polygons_download"])
        self.collection_prefix = '16_16_polygons'
        self.db_col = get_db_col()
        self.db_names = self.db_col.get_db_list()
        try:
            self.mydb = self.db_col.change_to_another_db(self.collection_prefix)
        except Exception as e:
            print("Error in mongo connection:", e)
            get_file_debugger().debug("Error in mongo connection:", e)

    def upload_files_to_mongo(self):
        if not self.upload_file_path_object.exists():
            self.upload_file_path_object.mkdir(parents=True, exist_ok=True)

        """Upload specified files from the directory to MongoDB using GridFS."""
        fs = gridfs.GridFS(self.mydb, collection=self.collection_prefix)

        uploaded_file_ids = []

        for file_name in self.file_names:
            file_path = self.upload_file_path_object / file_name
            if file_path.is_file():
                with file_path.open('rb') as file:
                    file_id = fs.put(file, filename=file_name)
                    uploaded_file_ids.append(file_id)
                    print(f"Uploaded {file_name} to MongoDB with file ID: {file_id}")
            else:
                print(f"File {file_name} does not exist in the directory {self.upload_file_path_object}")
        return uploaded_file_ids

    def download_files_from_mongo(self):
        """Download specified files from MongoDB to the directory using GridFS."""
        # Ensure the directory exists
        if not self.download_file_path_object.exists():
            self.download_file_path_object.mkdir(parents=True, exist_ok=True)

        fs = gridfs.GridFS(self.mydb, collection=self.collection_prefix)

        for file_name in self.file_names:
            try:
                file_data = fs.find_one({'filename': file_name})
                if file_data:
                    file_path = pathlib.Path(self.download_file_path_object) / file_name
                    with file_path.open('wb') as file:
                        file.write(file_data.read())
                        print(f"Downloaded {file_name} from MongoDB to {file_path}")
                else:
                    print(f"File {file_name} not found in MongoDB")
            except Exception as e:
                print(f"An error occurred while downloading {file_name}: {e}")

