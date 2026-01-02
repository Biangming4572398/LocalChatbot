import os
from dotenv import load_dotenv, set_key
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv(dotenv_path='.env',override=True)
def set_api_key(api_key):
    set_key('.env', 'API_KEY', api_key)
    load_dotenv(dotenv_path='.env',override=True)
    return 0

def set_model(model):
    set_key('.env', 'MODEL', model)
    load_dotenv(dotenv_path='.env', override=True)
    return 0

def set_url(url):
    set_key('.env', 'URL', url)
    load_dotenv(dotenv_path='.env', override=True)
    return 0

def RAM_inspection():
    pass


class SelectModel:
    def __init__(self,name, chinese:bool =False, use_openai: bool=True):
        self.name = name
        self.chinese = chinese
        self.use_openai = use_openai

    def model(self):
        if not os.getenv("API_KEY"):
            print('API_KEY is not given')
            return 1

        if self.use_openai:
            return ChatOpenAI(
            model=self.name,
            api_key=os.getenv("API_KEY"),
            base_url=os.getenv("BASE_URL"),
            )

        return None