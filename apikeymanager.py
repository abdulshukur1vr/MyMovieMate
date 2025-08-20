
import json
from logger import Logger

class APIKeyManager(object):
    '''
    A singleton class to manage the API keys
    '''
    
    # default key configuration file
    __key_file_name = "config/.key"
    # dictionary to hold the key details
    __key_json__ = None 
    # m3logger
    m3logger = None

    # singleton
    def __new__(cls):
        if not hasattr(cls, 'instance'):
            cls.instance = super(APIKeyManager, cls).__new__(cls)
        return cls.instance

    def __init__(self):
        if self.m3logger is None:
            self.m3logger = Logger()

        if self.__key_json__ is None:
            try:
                with open(self.__key_file_name, 'r') as keyfile:
                    self.__key_json__ = json.load(keyfile)
            except Exception as e:
                self.m3logger.error(f"Error opening key file. {e}")

    def __str__(self):
        return json.dumps(self.__key_json__, indent=4)
        
    def getkeysource(self):
        return self.__key_json__.get('source', 'None')
    
    def getkey(self):
        return self.__key_json__.get('key', 'None')

    def getkeytype(self):
        return self.__key_json__.get('type', 'None')    
    
    def getkeymaxapicalls(self):
        return self.__key_json__.get('max_api_calls', 'None')
    
    