import json
import logging
from logging.handlers import RotatingFileHandler
from utils import parsesize

class Logger(object):
    '''
        A logger class
            1. a singleton class
            2. read the config file .config_logger and update the members of the class
            3. logs the log to the log file
            4. rotates the log file when a file reaches the set max file size
            5. maintains the number of files as per the config
    '''

    __config_file__ = "config/.logger"
    __config__ = None
    __logger__ = None
    __log_levels__ = {
                        'warning' : logging.WARNING,
                        'info' : logging.INFO,
                        'debug' : logging.DEBUG,
                        'error' : logging.ERROR,
                        'critical' : logging.CRITICAL
                    }

    # singleton class
    def __new__(cls):
        if not hasattr(cls, 'instance'):
            cls.instance = super(Logger, cls).__new__(cls)
        return cls.instance
    
    # initialize the logger
    def __init__(self):
        if not self.__config__:
            self.readconfig()
        if not self.__logger__:
            self.initlogger()
    
    # read the config
    def readconfig(self):
        try:
            with open(self.__config_file__, 'r') as configlog:
                self.__config__ = json.load(configlog)
        except Exception as e:
            print(f"Error opening file {self.__config_file__}. {e}")
            exit()

    def initlogger(self):
        self.__logger__ = logging.getLogger('MyMovieMateLogger')
        # optional to avoid duplicate logging.
        self.__logger__.propagate = False 
        if self.__logger__ is None:
                print("Error failed to get logger")
                exit()        
        if not self.__logger__.hasHandlers():
            self.setlogginglevel()
            self.setloggerconfig()
            # initialize the stream handler if required
            # self.setstreamhandler()

    def __str__(self):
        return json.dumps(self.__config_logger__, indent=4)

    def getdir(self):
        return self.__config__.get('logs_dir', 'None')
    
    def getfilename(self):
        return self.__config__.get('logs_filename', 'None')
    
    def getloglevel(self):
        return self.__config__.get('logs_loglevel', 'None')
    
    def getmaxfilesize(self):
        return self.__config__.get('logs_maxfilesize', 'None')
    
    def getmaxfiles(self):
        return int(self.__config__.get('logs_maxfiles', 'None'))

    def warning(self, message):
        self.__logger__.warning(message)

    def info(self, message):
        self.__logger__.info(message)

    def debug(self, message):
        self.__logger__.debug(message)

    def error(self, message):
        self.__logger__.error(message)

    def critical(self, message):
        self.__logger__.critical(message)

    def setlogginglevel(self):
        self.__logger__.setLevel(self.__log_levels__[self.getloglevel()])

    def setstreamhandler(self):
        # stream handler
        sh = logging.StreamHandler()
        sh.setLevel(self.__log_levels__[self.getloglevel()])
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        sh.setFormatter(formatter)
        self.__logger__.addHandler(sh)
  
    def setloggerconfig(self):
        log_dir = self.getdir()
        log_file = self.getfilename()
        max_size = parsesize(self.getmaxfilesize())
        max_files = self.getmaxfiles()

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        if log_dir and log_file:
            log_path = f"{log_dir}/{log_file}"
            file_handler = RotatingFileHandler(log_path, maxBytes = max_size, backupCount = max_files)
            file_handler.setLevel(self.__log_levels__[self.getloglevel()])
            file_handler.setFormatter(formatter)
            self.__logger__.addHandler(file_handler)

