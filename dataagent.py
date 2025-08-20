import json
import pandas as pd
import numpy as np
import os.path
import sys
import asyncio

from logger import Logger

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class Embeddings(object):
    '''
    A class to manage(load/save) embeddings if exists
    '''
    __embeddings__ = None
    __embeddings_path = "embeddings/corpus_embeddings.npy"
    m3logger = None

    def __init__(self):
        self.__embeddings__ = []
        self.m3logger = Logger()

    def batchencode(self, model, text, batch_size=32):
        self.m3logger.info(f"text length {len(text)}")
        for i in range(0, len(text), batch_size):
            batch = text[i:i+batch_size]
            try:
                encoded_text = model.encode(batch)
            except Exception as e:
                self.m3logger.error(f"error encoding batch text. {e}")
            # self.__embeddings__.append(encoded_text)
            self.m3logger.info(f"batch text {batch} encoded text {encoded_text}")
            # self.m3logger.info(f"batch text {batch}")
        return np.vstack(self.__embeddings__)
    
    def load(self, model, df):
        try:
            corpus = np.load(self.__embeddings_path)
            return corpus
        except Exception as e:
            self.m3logger.error(f"error loading corpus embeddings. {e}")
            self.m3logger.info("trying to generate corpus embeddings...")
            # try batch encoding to save time
            # corpus = self.batchencode(model, text)
            
            # try 2 pool
            # pool = model.start_multi_process_pool()
            # corpus = model.encode_multi_process(text, pool)
            # model.stop_multi_process_pool()

            nlp_df = df['title'] + ' ' + \
                                df['gender_type'].fillna('') + ' ' + \
                                df['description'].fillna('') + ' ' + \
                                df['channel_streaming'].fillna('')

            # corpus = model.encode(nlp_df.tolist()) # , convert_to_tensor=Tru
            pool = model.start_multi_process_pool()
            corpus = model.encode_multi_process(nlp_df.tolist(), pool)
            model.stop_multi_process_pool(pool)

            if corpus.size == 0: # corpus is numpy array
                self.m3logger.error("failed to generate corpus embeddings")
                return None
            else:
                self.m3logger.info(f"saving corpus embedding at {self.getembeddingfilepath()}")
                self.save(corpus)
                return corpus

    def getembeddingfilepath(self):
        return self.__embeddings_path
    
    def save(self, corpus_embeddings, embeddingfile="embeddings/corpus_embeddings.npy"):
        try:
            np.save(embeddingfile, corpus_embeddings)
            self.m3logger.info(f"successfully saved corpus embedding at {embeddingfile}")
        except Exception as e:
            self.m3logger.error(f"failed to save embeddings at {embeddingfile}")


class NLPOffline(object):
    '''
    A class to manage user queries offline
    '''
    m3logger = None
    __model_name__ = None
    __model__ = None
    __corpus_embeddings__ = None
    
    def __init__(self):
        if self.m3logger is None: 
            self.m3logger = Logger()
        if self.__model_name__ is None:
            self.__model_name__ = 'all-MiniLM-L6-v2'
        if self.__model__ is None:
            self.__model__ = SentenceTransformer(self.__model_name__)
            if not self.__model__:
                self.m3logger.error(f"failed to init model {self.getmodelname()}")
                sys.exit()
        self.m3logger.info(f"model {self.getmodelname()} initialized successfully")
    
    def generateembeddings(self, df):
        emb = Embeddings()
        if emb:
            self.__corpus_embeddings__ = emb.load(self.getmodel(), df)

    def getmodelname(self):
        return self.__model_name__

    def getmodel(self):
        return self.__model__
    
    def getcorpusembedding(self):
        if self.__corpus_embeddings__ is None:
            return None
        else:
            return self.__corpus_embeddings__

    # before calling search, generate embedding should be called to save time
    def search(self, df, query, top_n=5):
        # features
        '''
        doing all the steps at once takes more time.
        
        nlp_df = df['title'] + ' ' + \
                    df['gender_type'].fillna('') + ' ' + \
                    df['description'].fillna('') + ' ' + \
                    df['channel_streaming'].fillna('')

        corpus_embeddings = self.getmodel().encode(nlp_df.tolist()) # , convert_to_tensor=True
        query_embedding = self.getmodel().encode(query) # , convert_to_tensor=True
        scores = cosine_similarity([query_embedding], corpus_embeddings)[0]
        top_indices = scores.argsort()[-top_n:][::-1]
        return df.iloc[top_indices]['title', 'channel_streaming', 'gender_type', 'description' ]
        '''
        # using already available corpus embeddings to save time
        query_embedding = self.getmodel().encode(query) # , convert_to_tensor=True
        self.m3logger.info(f"query embedding {query_embedding}")
        scores = cosine_similarity([query_embedding], self.getcorpusembedding())[0]
        self.m3logger.info(f"scores {scores}")
        top_indices = scores.argsort()[-top_n:][::-1]
        self.m3logger.info(f"scores {top_indices}")
        self.m3logger.info(f"{df.iloc[top_indices]}")
        return df.iloc[top_indices] # ['title', 'channel_streaming', 'gender_type', 'description' ]

        # batch encoding
        '''
        query_embedding = self.getmodel().encode(query, convert_to_tensor=True)
        self.m3logger.info(f"query embedding {query_embedding}")

        scores = cosine_similarity([query_embedding], self.getcorpusembedding())[0]
        self.m3logger.info(f"scores {scores}")
        top_indices = scores.argsort()[-top_n:][::-1]
        self.m3logger.info(f"top indices {top_indices}")
        return df.iloc[top_indices]['title', 'channel_streaming', 'gender_type', 'description' ]
        '''

class DataSource(object):
        '''
        A class to manage data source
        '''
        __config_file__ = None
        __config__ = None
        m3logger = None

        # class initialization
        def __init__(self):
            if self.__config_file__ is None:
                self.__config_file__ = "config/.datasource"
            if self.m3logger is None:
                self.m3logger = Logger()
            if self.__config__ is None:
                self.readconfig()

        # get the config file
        def getconfigfile(self):
            return self.__config_file__

        # get config
        def getconfig(self):
            return self.__config__
         
        # read config
        def readconfig(self):
            try:
                with open(self.getconfigfile(), 'r') as configdatasource:
                    self.__config__ = json.load(configdatasource)
                if self.__config__:
                    self.m3logger.info(f"data source config: {self.getconfig()}")
            except Exception as e:
                self.m3logger.error(f"Error opening file {self.getconfigfile()}. {e}")
                sys.exit()

        def getpath(self):
            rel_path = self.__config__.get('relative_path', None)
            self.m3logger.info(f"data source relative_path : {rel_path}")
            return rel_path



class DataAgent(object):
    '''
    A class to manage data from different sources
    '''
    __name__ = None
    __path__ = None
    __df__ = None
    __nlp__ = None
    m3logger = None

    def __init__(self, name="M3DataAgent"):
        self.__name__ = name
        self.m3logger = Logger()

        if self.__path__ is None:
            ds = DataSource()
            self.__path__ = ds.getpath()
            self.m3logger.info(f"data source path: {self.__path__}")

        if self.__df__ is None:         
            if os.path.isfile(self.getpath()):
                try:
                    self.__df__ = pd.read_csv(self.getpath())
                    if not self.__df__.empty:
                        self.m3logger.info(f"data source {self.getpath()} read successfully. data frame info {self.__df__.info()}")
                except Exception as e:
                    self.m3logger.error(f"exception {e} occured while reading data source {self.getpath()}")
            else:
                self.m3logger.error(f"data source: {self.getpath()} not found")

    def __str__(self):
        agentinfo = f"name: {self.getname()}, path: {self.getpath()}"
        return agentinfo
    
    def getname(self):
        return self.__name__

    def getpath(self):
        return self.__path__
    
    def getcolumns(self):
        return self.__df__.columns
    
    def getdataframe(self):
        return self.__df__

    def prepdata(self):
        if not self.__nlp__:
            self.__nlp__ = NLPOffline()
            try:
                self.__nlp__.generateembeddings(self.getdataframe())
                return True
            except Exception as e:
                self.m3logger.error(f"exception occured while generating embeddings. {e}")
                return False

    def getsuggestion(self, query):
        return self.__nlp__.search(self.getdataframe(), query)


