from apikeymanager import APIKeyManager
from logger import Logger
from dataagent import DataAgent

import signal
import asyncio
import sys

# for online mode, omdb API key validation
def key_validation():
    # MyMovieMate Logger singleton instance
    m3logger = Logger()

    # APIKeyManager singleton instance
    km = APIKeyManager()

    if km is None:
        m3logger.error("Key is missing. Closing the application")
        exit()
    else:
        m3logger.info(f"key manager details: {km}")

class UserAgent(object):
    '''
    A class to manage user requests
    '''
    __queries__ = None
    __query__ = None

    def __init__(self):
        self.__queries__ = []
        self.interrupthandler()
        self.m3logger = Logger()
        print("#######################################################################################")
        print("# M3: Hello MyMovieMate!                                                              #")
        print("# M3: I can suggest movies or tv shows from Disney, Hulu, Netlix and Prime            #")
        print("# M3: Ask me, I will try my best to suggest                                           #")
        print("# Note: If you would like to exit from this application, just press ctl+c key any time#")
        print("#######################################################################################")

    # handling user interrupts
    def signalhandler(self, signum, frame):
        print(f"M3: user interrupt (signum:{signum} signame:{signal.Signals(signum).name}) received")
        print(f"M3: exiting the program. Bye...")
        self.m3logger.info(f"user interrupt (signum:{signum} signame:{signal.Signals(signum).name}) received. exiting the program.")        
        global keeprunning
        keeprunning = False
        sys.exit()
    
    def interrupthandler(self):
        signal.signal(signal.SIGINT, self.signalhandler)

    # let the user select the device
    def getquery(self):
        # await the right input
        while (True):
            userquery = input("M3: (Query) -> ")
            if len(userquery):
                self.__query__ = userquery
                self.__queries__.append(userquery)
                return self.__query__
            else:
                print("invalid input. try again")
    
    def publish(self, suggestions):
        print("M3: here are my suggestions for you.")
        print(f"{suggestions}")
        print("M3: if you have additional question bring it on. If you would like to exit just press ctl+c key")


# a flag that guards the main thread
keeprunning = True
fds = None

async def prepareembeddings():
    m3logger = Logger()
    
    # Initialize data agent
    # four(hulu, netflix, prime, ) data souce agent
    global fds
    fds = DataAgent(name="fds")
    if fds:
        if fds.prepdata() is True:
            m3logger.info(f"Embeddings prepared successfully")
            return True
        else:
            m3logger.error(f"failed to prepre embeddings")
            return False

# run main thread asynchronously
async def main():
    # validate the key for omdb api calls
    # key_validation()
    
    value = await prepareembeddings()

    # MyMovieMate Logger singleton instance
    m3logger = Logger()
    
    # init user agent
    useragent = UserAgent()

    while True:
        # get the query from user
        query = useragent.getquery()
        m3logger.info(f"user Query: {query}")
    
        global fds
        suggestions = fds.getsuggestion(query)
        
        useragent.publish(suggestions)
    
    # keep the main thread running
    global keeprunning
    while keeprunning:
        await asyncio.sleep(10)

# Driver code
if __name__ == "__main__":
    # asyncio.run(prepareembeddings())
    asyncio.run(main())
