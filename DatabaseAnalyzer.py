import matplotlib.pyplot as plt
import sqlite3
import pandas as pd
import os
import textwrap

class FileFolder:
    def __init__(self, path):
        self.path = path
        self.files = os.listdir(path)

    def getFiles(self):
        return ("The files in the folder are: " + str(self.files))

    def selectFile(self, filename):
        filepath = self.path + '\\'+ filename
        
        file = open(filepath, "r", encoding='utf-8', errors="replace") #Set errors to "replace" incase of encoding issues in the file
        return file

#This class is a structural design pattern called Adapter, it takes in sql, db, and csv files and converts them into DataFrames, and also checks the file types 
class DataFrameAdapter:
    def __init__(self,file):
        self.file = file

    def createDataFrame(self):
        if self.file.name.endswith(".sqlite") or self.file.name.endswith(".db"):
            con = sqlite3.connect(self.file.name)
            try:
                cur = con.cursor()
                cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cur.fetchall()
                if not tables:
                    raise ValueError
                print("Available tables:")
                print(tables)
                while True:
                    try:
                        table = input("Please select a table from the SQL database: ")
                        table_names = [t[0] for t in tables]
                        if table not in table_names:
                            raise KeyError
                        sql_query = f"SELECT * FROM {table}"
                        df = pd.read_sql(sql_query, con)
                        df = df.replace({r'\x00': ''}, regex=True) #This deals with the possibility that there are null values, which will prevent an error from raising
                        return df
                    except KeyError: #I decide to handle this exception locally because it will allow it to continue this function without having to reprompt for a new file name
                        print("Table not found in the database")
            
            finally:
                con.close()
        elif self.file.name.endswith(".csv"):
            df = pd.read_csv(self.file.name, low_memory = False)
            return df
        else:
            raise TypeError

        
#Singleton Class
class Graphing:
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def graphLine(df):
        print(df.columns)
        x = input("Enter x column: ")
        y = input("Enter y column: ")
        df[y] = pd.to_numeric(df[y], errors='coerce') #Sets Y to a numeric, and also any non numbers will be replaced with NaN
        df = df.dropna(subset=[x, y]) #This then drops all the NaN data to help clean and keep the useful data  
        df.plot(kind='line', x = x, y = y)
        plt.show()

    def graphScatter(df):
        print(df.columns)
        x = input("Enter x column: ")
        y = input("Enter y column: ")
        df[y] = pd.to_numeric(df[y], errors='coerce') #Sets Y to a numeric, and also any non numbers will be replaced with NaN
        df = df.dropna(subset=[x, y]) #This then drops all the NaN data to help clean and keep the useful data  
        df.plot(kind='scatter', x = x, y = y)
        plt.show()

#Singleton Class
class Analysis:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def dataDescription(df):
        return df.describe()

    def dataCorrelation(df):
        num_df = df.select_dtypes(include='number') #Only selects the columns with numeric values
        return num_df.corr()

#Facade Design, this uses all the interfaces and combines it into one general User Interface
if __name__ == "__main__":
    print("Welcome to the Database system,")
    pathPrompt = """
        Please enter the director of the folder with your data files: 
    """
    filePrompt = """
        Please enter the file name from the list of files: 
    """
    BasePrompt = """
        What would you like to do with the above table!
            1. Graph Line Plot
            2. Graph Scatter Plot
            3. Get Data Description
            4. Get Data Correlation
            5. Select New File
            6. Exit
        Enter your choice: 
    """
    while True:
        try:
            pathInput = input(textwrap.dedent(pathPrompt))
            files = FileFolder(pathInput)
            print(files.getFiles())
            break
        except FileNotFoundError:
            print("Folder was not found")
    while True:
        try: 
            fileInput = input(textwrap.dedent(filePrompt))
            selectedFile = files.selectFile(fileInput)
            dataFrameAdapter = DataFrameAdapter(selectedFile)
            df = dataFrameAdapter.createDataFrame()
            break
        except ValueError:
            print("No tables in the database")
        except FileNotFoundError:
            print("File was not found")
        except TypeError:
            print("File is not a .sqlite, .csv, or .db")

    while True:
        inp = input(textwrap.dedent(BasePrompt))
        if inp == "1":
            Graphing.graphLine(df)
        elif inp == "2":
            Graphing.graphScatter(df)
        elif inp == "3":
            print(Analysis.dataDescription(df))
        elif inp == "4":
            print(Analysis.dataCorrelation(df))
        elif inp == "5":
            print(files.getFiles())
            while True:
                try: 
                    fileInput = input(textwrap.dedent(filePrompt))
                    selectedFile = files.selectFile(fileInput)
                    dataFrameAdapter = DataFrameAdapter(selectedFile)
                    df = dataFrameAdapter.createDataFrame()
                    break
                except ValueError:
                    print("No tables in the database")
                except FileNotFoundError:
                    print("File was not found")
                except TypeError:
                    print("File is not a .sqlite, .csv, or .db")
        elif inp == "6":
            print("Closing program")
            break

        
            

    
