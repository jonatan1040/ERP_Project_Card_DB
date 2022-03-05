import MySQLdb as mysql
import TesterGUI.GuiDBConfig as guiConf

class MySql():
    GUIDB = 'GuiDB'

    def __init__(self):
        self.conn = mysql.connect(**guiConf.dbConfig)
        print(self.conn)

        self.cursor = self.conn.cursor()

    def create_db(self):
        try:
            self.cursor.execute("CREATE DATABASE {} DEFAULT CHARACTER SET 'utf8'".format(GUIDB))

        except mysql.Error as err:
            print("Failed to create DB: {}".format(err))

    def show_tables(self):
        try:
            self.cursor.execute("SHOW TABLES FROM guidb")
            print(self.cursor.fetchall())

        except mysql.Error as err:
            print("Failed to create DB: {}".format(err))

    def select_db(self):
        # select DB
        self.cursor.execute("USE guidb")

    def show_columns(self):
        self.cursor.execute("SHOW COLUMNS FROM quotations")
        print(cursor.fetchall())

    def create_Table(self):
        # create Table inside DB
        self.cursor.execute("CREATE TABLE Books ("
                       "Book_ID INT NOT NULL AUTO_INCREMENT, "
                       "Book_Title VARCHAR(25) NOT NULL, "
                       "Book_Page INT NOT NULL, "
                       "PRIMARY KEY(Book_ID)"
                       " ) ENGINE = InnoDB ")

        # create second Table inside DB
        self.cursor.execute("CREATE TABLE Quotations ("
                       "Quote_ID INT, "
                       "Quotation VARCHAR(250), "
                       "Books_Book_ID INT, "
                       "FOREIGN KEY(Books_Book_ID) "
                       "    REFERENCES Books(Book_ID) "
                       "    ON DELETE CASCADE "
                       ") ENGINE = InnoDB ")

    def close_con(self):
        self.conn.close()


if __name__ == "__main__":
    mysql = MySql()
    mysql.show_tables()
    mysql.close_con()



