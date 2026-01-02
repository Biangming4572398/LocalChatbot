import os
import sqlite3
import json
from typing import Sequence, Callable, Any, Coroutine
import orjson
from dotenv import load_dotenv, set_key
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

# The naming of chat history are consistent with chat_{session_num}_history
load_dotenv(dotenv_path='.env',override=True)
# CRUD for the table contains all different chats
error_redirect="有疑问请联系我本人，github: Biangming4572397, 有本人联系方式的麻烦直接把此报错的整个屏幕截图发给我，谢谢配合"

# data type extension for sqlite
sqlite3.register_converter('JSON', orjson.loads)
def adapt_json(data):
    return orjson.dumps(data).decode('utf-8')
sqlite3.register_adapter(dict, adapt_json)
sqlite3.register_adapter(list, adapt_json)
# Initialization
def init_model_collection():
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS model_collection(\
        ordinal_id INTEGER PRIMARY KEY AUTOINCREMENT,\
        api_key TEXT NOT NULL,\
        url TEXT NOT NULL,\
        model_name TEXT NOT NULL,\
        title TEXT,\
        description TEXT,\
        session_num INTEGER NOT NULL, \
        UNIQUE(api_key, model_name),\
        UNIQUE(session_num)\
        );""")
        conn.commit()
        return {"message": "Model Collection Created","ok":True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError, Table creation failed "+error_redirect,"ok":False}
    except sqlite3.ProgrammingError:
        return {"message": "ProgrammingError, Table creation failed "+error_redirect,"ok":False}
    except sqlite3.IntegrityError:
        return {"message": "Redundant api_key and model \n 现在的API_KEY已经用于这个模型","ok":False}
    except sqlite3.DataError:
        return {"message": "Check inputted data type "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def init_chat_history(session_num):
    """This function behaves like the transition function that create a chat history of a model via its session number"""
    conn=sqlite3.connect("history.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""CREATE TABLE IF NOT EXISTS chat_{session_num}_history(\
        ordinal_id INTEGER PRIMARY KEY AUTOINCREMENT,\
        content JSON NOT NULL)\
        ;""")
        conn.commit()
        return {'message': 'History created', 'ok': True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Table creation failed "+error_redirect,"ok":False}
    except sqlite3.ProgrammingError:
        return {"message": "ProgrammingError Table creation failed "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def init_url_table():
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""CREATE TABLE IF NOT EXISTS alias_table (
            model_alias TEXT PRIMARY KEY,\
            model_name TEXT NOT NULL);""")
        cur.execute(f"""CREATE TABLE IF NOT EXISTS url_table (
        model_name TEXT PRIMARY KEY,\
        url TEXT NOT NULL,\
        FOREIGN KEY (model_name) references alias_table(model_name));""")
        conn.commit()
        return {'message': 'History created', 'ok': True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Table creation failed " + error_redirect, "ok": False}
    except sqlite3.ProgrammingError:
        return {"message": "ProgrammingError Table creation failed " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {
        "message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

#-----------------------------Create-------------------------------------------------

def create_a_new_chat(api_key, url, model_name, session_num, title=None)->dict:
    conn = sqlite3.connect("local_storage.db")
    cur = conn.cursor()
    try:
        cur.execute("""INSERT INTO model_collection (api_key, url, model_name, title,session_num) VALUES (?,?,?,?,?)""",(api_key, url, model_name, title,session_num))
        conn.commit()
        return {'message': 'New row created','ok':True}
    except sqlite3.OperationalError:
        conn.rollback()
        return {"message": "New chat creation failed "+error_redirect,"ok":False}
    except sqlite3.ProgrammingError:
        conn.rollback()
        return {'message': "dev problem check [create_a_new_chat()]","ok":False}
    except sqlite3.IntegrityError:
        conn.rollback()
        return {'message': "Redundant api_key and model \n 现在的API_KEY已经用于这个模型 "+error_redirect,"ok":False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def create_a_new_chat_history(session_num:int, content:dict)->dict:
    conn=sqlite3.connect("history.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""INSERT INTO chat_{session_num}_history (content) VALUES(?)""",(json.dumps(content),))
        conn.commit()
        return {"message": "New row created", "ok": True}
    except sqlite3.OperationalError:
        conn.rollback()
        return {"message": "OperationalError " + error_redirect, "ok": False}
    except sqlite3.ProgrammingError:
        conn.rollback()
        return {'message': "ProgrammingError " + error_redirect, "ok": False}
    except sqlite3.IntegrityError:
        conn.rollback()
        return {'message': "Redundant api_key and model \n 现在的API_KEY已经用于这个模型 " + error_redirect,
                "ok": False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def create_model_url_pairings(url:str,model_name:str)->dict|None:
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""INSERT OR REPLACE INTO url_table (model_name, url) VALUES(?,?)""",(model_name,url))
        conn.commit()
    except sqlite3.OperationalError:
        conn.rollback()
        return {"message": "OperationalError Model Collection Created " + error_redirect, "ok": False}
    except sqlite3.ProgrammingError:
        conn.rollback()
        return {'message': "ProgrammingError Model Collection Created " + error_redirect, "ok": False}
    except sqlite3.IntegrityError:
        conn.rollback()
        return {'message': "Redundant api_key and model \n 现在的API_KEY已经用于这个模型 " + error_redirect,
                "ok": False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def create_alias(alias:str, model_name:str)->dict:
    """Works both for update and creation"""
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""INSERT OR REPLACE INTO alias_table (model_alias, model_name) VALUES(?,?)""",(alias,model_name))
        conn.commit()
        return {"message": "New alias created", "ok": True}
    except sqlite3.OperationalError:
        conn.rollback()
        return {"message": "OperationalError Model Collection Created " + error_redirect, "ok": False}
    except sqlite3.ProgrammingError:
        conn.rollback()
        return {'message': "ProgrammingError Model Collection Created " + error_redirect, "ok": False}
    except sqlite3.IntegrityError:
        conn.rollback()
        return {'message': "Redundant api_key and model \n 现在的API_KEY已经用于这个模型 " + error_redirect,
                "ok": False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

#-------------------------Read/Retrieve---------------------------------------
def read_a_model(target_id:int):
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        result=cur.execute("""\
        SELECT * FROM model_collection\
        WHERE ordinal_id=?;""",(target_id,)).fetchone()
        if result is None:
            return {"message": "Retrival Empty "+error_redirect,"ok":False}
        return {"message":result,"ok":True}
    except sqlite3.OperationalError:
        return {"message": "Retrival Failed "+error_redirect,"ok":False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def read_a_chat_history(session_num:int)->dict:
    conn=sqlite3.connect("history.db",detect_types=sqlite3.PARSE_DECLTYPES)
    cur=conn.cursor()
    try:
        result=cur.execute(f"""SELECT content FROM chat_{session_num}_history""").fetchall()
        return {"message":result,"ok":True}
    except sqlite3.OperationalError:
        return {"message": "History Not Found check if the session id provided is correct "+error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message": "Session number is too large, Check inputted data length "+error_redirect,"ok":False}
    except sqlite3.IntegrityError:
        return {'message': "Failed at satisfying constraints " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def get_session_num(api_key, model_name):
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        result=cur.execute(f"""SELECT session_num FROM model_collection WHERE api_key=? AND model_name=?;"""\
                           ,(api_key,model_name)).fetchone()
        if result is None:
            return {"message":None,"ok":True}
        return {"message":result[0],"ok":True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Fetch Failed at get_session_num() "+error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message": "DataError Fetch Failed at get_session_num() "+error_redirect,"ok":False}
    finally:
        conn.close()

def get_id(api:str,model_name:str)->dict:
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        result=cur.execute("""\
        SELECT ordinal_id FROM model_collection\
        WHERE api_key=? AND model_name=?;""",(api,model_name)).fetchone()
        if result is None:
            return {"message": "Retrival Empty "+error_redirect,"ok":False}
        return {"message":result[0],"ok":True}
    except sqlite3.OperationalError:
        return {"message": "Retrival Failed "+error_redirect,"ok":False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "Check inputted data type "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def get_url(model_name:str)->dict:
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        result=cur.execute("""SELECT url FROM url_table WHERE model_name=?;""",(model_name,)).fetchone()
        if result is None:
            return {"message":None,"ok":True}
        return {"message":result[0],"ok":True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Retrival Failed "+error_redirect,"ok":False}
    except sqlite3.DataError:
        conn.rollback()
        return {'message': "DataError Check inputted data type "+error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message": "InternalError SQLite is running into issues. 遇到这个问题说明不是程序本身出问题了若无法解决请把遇见问题的操作流程发给我"}
    finally:
        conn.close()

def get_all_key_model_pairs():
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        result=cur.execute("""SELECT api_key, model_name FROM model_collection;""").fetchall()
        return {'message':result,"ok":True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Fetch Failed " + error_redirect,"ok": False}
    finally:
        conn.close()

def get_all_sessions():
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        result=cur.execute("""SELECT session_num FROM model_collection;""").fetchall()
        return {'message':[e[0] for e in result],"ok":True}
    except sqlite3.OperationalError:
        return {"message": "OperationalError Fetch Failed " + error_redirect,"ok": False}
    finally:
        conn.close()

def is_alias(name:str)->dict:
    conn = sqlite3.connect("url_table.db")
    cur = conn.cursor()
    try:
        alias = cur.execute("""SELECT model_alias
                               FROM alias_table;""").fetchall()
        return {"message": name in [e[0] for e in alias], "ok": True}
    except sqlite3.OperationalError as e:
        return {"message": e + error_redirect, "ok": False}
    except sqlite3.DataError:
        return {"message": "DataError " + error_redirect, "ok": False}
    except sqlite3.InternalError:
        return {"message": "InternalError " + error_redirect, "ok": False}
    finally:
        conn.close()

def is_present_model(name:str):
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        collection=cur.execute("""SELECT model_name FROM url_table;""").fetchall()
        alias=cur.execute("""SELECT model_alias FROM alias_table;""").fetchall()
        return {"message":(name in [e[0] for e in collection]) or (name in [e[0] for e in alias]),"ok":True}
    except sqlite3.OperationalError as e:
        return {"message":e + error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message":"DataError "+ error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message":"InternalError "+error_redirect,"ok":False}
    finally:
        conn.close()
#----------------------Update------------------------------------------------
def update_model_info(api_key, old_name, new_name):
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        cur.execute("""\
        UPDATE model_collection\
        SET model_name=?\
        WHERE api_key=? AND model_name=?;""",(new_name,api_key,old_name))
        return {"message": "Model Updated "+error_redirect,"ok": True}
    except sqlite3.OperationalError:
        conn.rollback()
        return {"message": "Model Collection Not Found "+error_redirect,"ok":False}
    except sqlite3.DataError:
        conn.rollback()
        return {"message": "API_KEY or the Model name is too long, Check inputted data "+error_redirect,"ok":False}
    finally:
        conn.close()


#----------------------Delete-----------------------------------------------

def delete_a_chat(api_key, model_name):
    conn=sqlite3.connect("local_storage.db")
    cur=conn.cursor()
    try:
        cur.execute("""\
        DELETE FROM model_collection\
        WHERE api_key=? AND model_name=?;""", (api_key,model_name))
        conn.commit()
        return {"message":"Deletion Succeed","ok":True}
    except sqlite3.OperationalError:
        return {"message": "Deleting Object which does not exist "+error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message": "input session number is too large make sure it must be integer ","ok":False}
    finally:
        conn.close()

def delete_a_chat_history(session_num:int)->dict:
    conn=sqlite3.connect("history.db")
    cur=conn.cursor()
    try:
        cur.execute(f"""DROP TABLE IF EXISTS chat_{session_num}_history;""")
        conn.commit()
        return {"message":"Deletion Succeed","ok":True}
    except sqlite3.OperationalError:
        return {"message": "Deleting Object which does not exist "+error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message": "input session number is too large make sure it must be integer ","ok":False}
    finally:
        conn.close()





#-------------------chat storage-------------------

def map_alias(alias:str):
    conn=sqlite3.connect("url_table.db")
    cur=conn.cursor()
    try:
        mapping=cur.execute("""\
                            SELECT model_name FROM alias_table\
                            WHERE model_alias=?\
                            """,(alias,)).fetchone()
        if not mapping:
            return {"message":None,"ok":True}
        return {"message":mapping[0],"ok":True}
    except sqlite3.OperationalError as e:
        return {"message":e + error_redirect,"ok":False}
    except sqlite3.DataError:
        return {"message":"DataError "+ error_redirect,"ok":False}
    except sqlite3.InternalError:
        return {"message":"InternalError "+error_redirect,"ok":False}
    finally:
        conn.close()

class CustomChatHistory(BaseChatMessageHistory):
    def __init__(self, api_key:str, model_name:str,session_num:int=None):
        super().__init__()
        self.api = api_key
        self.model_name = model_name
        self.session=session_num
        self._messages_store=[]

    def load_chat_history(self)->dict:
        conn=sqlite3.connect("local_storage.db")
        conn_history=sqlite3.connect("history.db",detect_types=sqlite3.PARSE_DECLTYPES)
        cur_history=conn_history.cursor()
        cur=conn.cursor()
        try:
            session_num=cur.execute("""SELECT session_num FROM model_collection\
                               WHERE api_key=? AND model_name=?""", (self.api,self.model_name)).fetchone()[0]
            self.session=session_num
            result=cur_history.execute(f"""SELECT content FROM chat_{session_num}_history""").fetchall()
            if not result:
                return {"message": "History Not Found ","ok":False}
            return {"message":result,"ok":True}
        except sqlite3.DataError:
            return {"message": "Check inputted data type "+error_redirect,"ok":False}
        except sqlite3.IntegrityError:
            return {"message": "Failed at satisfying constraints " + error_redirect,"ok":False}
        finally:
            conn.close()

    def load_messages_from_db(self)->list[BaseMessage]:
        chat_history=self.load_chat_history()
        messages=[]
        for message in chat_history:
            messages.append(HumanMessage(message["query"]))
            messages.append(AIMessage(message["response"]))
        return messages

    @property
    def messages(self)->list[BaseMessage]:
        return self._messages_store

    def add_messages(self, messages:list[BaseMessage]):
        self._messages_store.extend(messages)

    def store_chat_history(self, content:dict)->None:
        """Suppose to be adding messages in bulk to the database"""
        messages=self.messages
        self.add_messages(messages)
        pass

    def add_message_to_db(self, query, response)->dict:
        content={"query":query,"response":response}
        state=create_a_new_chat_history(session_num=self.session, content=content)
        if not state["ok"]:
            return {"message":state["message"],"ok":False}
        return {"message":"Saved","ok":True}

    def clear(self)->None:
        super().clear()


