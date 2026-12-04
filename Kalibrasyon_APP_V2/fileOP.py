
import os, json


UPDATEDFILE = "updatedData.json"


class FILE_Operation():
    def doesFileExists(self, filePathAndName):
        return os.path.exists(filePathAndName)
    
    def createFile(self, file, dumps):
        jsonFile = open(file, "w")
        jsonFile.write(dumps)
        jsonFile.close()
    
    def fileOP_read(self, file_extension):
        jfile = self.getExtension("/"+file_extension)
        return self.validateJSON(jfile)

    def fileOP_write(self, file_extension, data):
        jfile = self.getExtension("/"+file_extension)
        with open(jfile, "w") as jsonFile:
            json.dump(data, jsonFile)
            
    def validateJSON(self, jsonData):
        try:
            with open(jsonData, 'r') as jsonFile:
                data = json.load(jsonFile)
        except (ValueError, FileNotFoundError, OSError) as err:
            return False, err
        return True, data
    
    def getExtension(self, file_extension):
        file = os.path.dirname(__file__)
        jfile = file + file_extension
        return jfile
        