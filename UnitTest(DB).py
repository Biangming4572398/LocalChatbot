import unittest

from database import *

api_key, model_name, url, title='sk-35464316f7b3494a857f88926ffadc1e', 'Qwen-max', 'https://dashscope.aliyuncs.com/compatible-mode/v1','标题'

class MyTestCase(unittest.TestCase):

    def test_create_a_new_chat(self):
        self.assertEqual(True,create_a_new_chat(api_key=api_key,model_name=model_name,url=url,session_num=1)['ok'])
        self.assertEqual(True,read_a_model(8)['ok'])
    def test_update_model_info(self):
        self.assertEqual(True,update_model_info(api_key, model_name, url)['ok'])

    def test_delete_a_chat(self):
        self.assertEqual(True, delete_a_chat(api_key)['ok'])
        self.assertEqual(True, delete_a_chat('asdfbiyqbvuihrvujqije')['ok'])
        self.assertEqual(False, read_a_model(1)['ok'])

    def test_create_a_chat(self):
        self.assertEqual(init_chat_history(1)['ok'], True)

    def test_create_a_chat_history(self):
        self.assertEqual(True, create_a_new_chat_history(session_num=1,content={'query':'test_query','response':'test_response'})['ok'])
        self.assertEqual('test_query', read_a_chat_history(1)['message'][0][0]['query'])

    def test_remove_a_chat_history(self):
        self.assertEqual(True, delete_a_chat_history(1)['ok'])
        self.assertEqual(False, read_a_chat_history(1)['ok'])

if __name__ == '__main__':
    unittest.main()
