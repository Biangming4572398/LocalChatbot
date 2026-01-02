import unittest
from main import *
from database import *
class MyTestCase(unittest.TestCase):
    def test_valid_name(self):
        self.assertEqual(False, valid_name('asdkjfhbvafuhasdf'))
        self.assertEqual(True, valid_name('qwen-plus'))
        self.assertEqual(True, valid_name('doubao-seed-1-6-251015'))
    def test_valid_key(self):
        self.assertEqual(True, valid_key_input('f700f6d0-ddfd-4c43-a40a-f710cfbb852b'))
        self.assertEqual(True, valid_key_input('sk-35464316f7b3494a857f88926ffadc1e'))
        self.assertEqual(False,valid_key_input('测试长度'))
        self.assertEqual(False,valid_key_input('wertyuioplkjhgasdf,zcxbviuqcubyuqfcbyqbryqcbihfiuqehfcbfciuq'))

    def test_load_history(self):
        test_object=CustomChatHistory(api_key='sk-35464316f7b3494a857f88926ffadc1e',model_name='qwen-plus')
        print(test_object.load_chat_history()['message'])
        self.assertEqual(True, test_object.load_chat_history()['ok'])


if __name__ == '__main__':
    unittest.main()
