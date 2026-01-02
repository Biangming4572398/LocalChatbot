import sys
import os
import openai
from langchain_core.chat_history import BaseChatMessageHistory
from database import *
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv, set_key
from Bots import SelectModel
from database import *
import random



def IO_input(description:str)->str|None:
    cmd=input(description)
    return_to_main(cmd)
    if cmd.strip().lower() == 'quit':
        sys.exit(0)
    if cmd.strip().lower() == 'exit':
        return main()
    if cmd.strip().lower() == 'changeModel':
        set_model_IO()
    return cmd

def set_EOS():
    cmd = IO_input('输入EOS')
    set_key('.env','EOS',cmd)
    load_dotenv(dotenv_path='.env',override=True)
    print('现在的EOS prompt是'+os.getenv('EOS'))
    return main()

def input_redirect(cmd:str)->str|None:
    if cmd=='change model':
        return set_model_IO()
    return main()

def valid_key_input(key)->bool:
    if (len(key)<34) or (len(key)>38):
        print('错误API_KEY格式， 请再次输入')
        return False
    return True

def return_to_main(cmd)->None:
    if cmd=='exit':
        return main()
    return None

def valid_name(name)->bool:
    is_present=is_present_model(name)
    if not is_present['ok']:
        print(is_present['message'])
        return False
    if not is_present["message"]:
        print('模型不存在')
        return False
    return True



#----I/O actions-----

def set_model_IO()->None:
    """
    When this function is called, meaning that the state is not saved, this function asks the user for a new pair.
    Then if the new pair given does not exist in the database, it creates a new pair and a chat session in the database.

    """
    if not get_all_key_model_pairs()['message']:
        print(get_all_key_model_pairs()['message'])
        print('已有模型展示:')
    else:
        print("暂无模型聊天存档")

    while True:
        name=IO_input('需要的模型名称: ')
        if valid_name(name):
            break

    while True:
        api=IO_input('请提供API_KEY: ')
        if valid_key_input(api):
            break
    set_key('.env', "API_KEY", api)
    mapped_name=map_alias(name)
    if not mapped_name['ok']:
        print(mapped_name['message'])
        return set_model_IO()
    if mapped_name['message'] is None:
        set_key('.env',"MODEL", mapped_name)
    else:
        set_key('.env',"MODEL", name)
    load_dotenv(dotenv_path='.env',override=True)

    if get_all_key_model_pairs()['ok'] == True and (os.environ['API_KEY'], os.environ['MODEL']) not in \
            get_all_key_model_pairs()['message']:
        session_num=allocate_session()
        init_chat_history(session_num)
    return main()

def delete_model_IO()->None:
    counter = 0
    while True:
        if counter == 6:
            use_existing_model='Y'
            print('输入次数过多默认为Y')
            break
        use_existing_model=input("是否加载已有模型 (Y/n)输入Y表达是，输入n表达否: ")
        if use_existing_model == 'n':
            break
        if use_existing_model == 'Y' or 'y':
            break
        counter += 1
    del counter

    print(get_all_sessions()['message'])
    print('已展示所有存档 \b')
    if use_existing_model in ['Y','y']:
        set_key('.env', 'API_KEY',input('选择API_KEY(从以上复制粘贴): '))
        set_key('.env', "MODEL",input('选择模型名称(从以上复制粘贴): '))
        load_dotenv(dotenv_path='.env',override=True)
    if use_existing_model == 'n':
        del_api = input('要删除的API_KEY: ')
        del_model= input('与其对应想删除的模型: ')
        ok=delete_a_chat(api_key=del_api, model_name=del_model)
        if not ok['ok']:
            print(ok['message'])
            print('删除失败请用使用已有存档，该问题会尽快解决')
        else:
            print('删除成功')
    return None

def load_chat_IO(info)->None:
    print('模型加载中')
    EOS_prompt=os.getenv('EOS')
    chosen_model=SelectModel(name=os.getenv("MODEL"))
    chat=chosen_model.model()
    session_num=info[6]
    init_chat_history(session_num=session_num)
    history=CustomChatHistory(session_num=session_num,api_key=os.getenv("API_KEY"), model_name=os.getenv('MODEL'))
    print('加载完成')
    display_history(session_num=session_num)
    print('----------------------------------------------------------------------')
    while True:
        query = input('prompt> ')
        if query == 'exit':
            print('存储数据中')
            set_key('.env','SAVED','Yes')
            load_dotenv(dotenv_path='.env',override=True)
            del chat
            del chosen_model
            del history
            break
        messages=[HumanMessage(content=query+EOS_prompt)]
        try:
            print("思考中")
            output=chat.invoke(input=messages)
            response = output.content
            print("AI: "+response)
            db_confirm=history.add_message_to_db(query=query, response=response)
            history.add_user_message(HumanMessage(content=query))
            history.add_ai_message(output)
        except openai.AuthenticationError:
            print('错误的API_KEY')
            return main(cmd='3')

def index()->str:
    print('当前模型：'+os.getenv('MODEL'))
    print('1，模型对话')
    print('2，删除已有对话')
    print('3，切换或者新增对话')
    print('4. 设置EOS（关于EOS是啥请看说明书）')
    cmd=IO_input('输入选项: ')
    if cmd in ['1','2','3','4']:
        return cmd
    return index()

def allocate_session():
    invalid_session = set(get_all_sessions()['message'])
    counter = 0
    session_num = 1
    while session_num in invalid_session:
        session_num = random.randint(1, 60)  # Store at max 60 conversations
        counter += 1
        if counter == 70:
            break
            return delete_model_IO()
    del counter
    return session_num

def display_history(session_num:int)->None:
    chat_history=read_a_chat_history(session_num)
    if not chat_history['ok']:
        print(chat_history['message'])
        return None
    for chat in chat_history['message']:
        print("问题： "+chat[0]['query'])
        print("回答： "+chat[0]['response'])
    return None

def main(cmd:str|None=None):
    if not cmd:
        cmd=index()
    if os.getenv("INIT_FLAG")=='Inactivate':
        init_model_collection()
        set_key('.env','INIT_FLAG','Activate')
        load_dotenv(dotenv_path='.env',override=True)
    if os.getenv("INIT_FLAG")=='Activate':
        if cmd == '1':
            if os.getenv('SAVED')!='Yes':
                set_model_IO()
            fetched_info = read_a_model(get_id(api=os.getenv('API_KEY'), model_name=os.getenv('MODEL'))['message'])
            ok, info = fetched_info['ok'], fetched_info['message']
            # (id, api_key, url, model_name, title, description, session_num)
            if not get_url(os.getenv('MODEL'))['ok']:
                print(get_url(os.getenv('MODEL'))['message'])
                print(os.getenv('MODEL'))
                return main()
            if is_alias(os.getenv('MODEL'))['message']:
                origin_name=map_alias(os.getenv('MODEL'))
                if not origin_name['ok']:
                    print(origin_name['message'])
                set_key('.env','MODEL',origin_name['message'])
                load_dotenv(dotenv_path='.env', override=True)
            set_key('.env', 'BASE_URL', get_url(os.getenv('MODEL'))['message'])
            load_dotenv(dotenv_path='.env', override=True)
            if ok is False:
                create_a_new_chat(api_key=os.getenv('API_KEY'), model_name=os.getenv('MODEL'),session_num=allocate_session(),url=os.getenv('BASE_URL'))
            load_chat_IO(info=info)
            return main()
        if cmd == '2':
            delete_model_IO()
            return main()
        if cmd == '3':
            set_model_IO()
        if cmd== '4':
            set_EOS()
    else:
        print('Environment variable is corrupted '+'若遇到这个问题请立即联系我')
    return main()


if __name__ == "__main__":
    main()