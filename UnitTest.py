import unittest
from Bots import *

class MyTestCase(unittest.TestCase):


    def test_set_key(self):
        set_api_key("key")
        self.assertEqual(os.getenv("API_KEY"), "key")  # add assertion here

    def test_set_model(self):
        set_model("model")
        self.assertEqual(os.getenv("MODEL"), "model")

    def test_set_name(self):
        set_url("bot")
        self.assertEqual(os.getenv("URL"), "bot")


    def tearDown(self):
        # Cleanup environment variables after each test
        keys = ["API_KEY", "MODEL", "URL", "INIT_FLAG"]
        for key in keys:
            if key in os.environ:
                del os.environ[key]

if __name__ == '__main__':
    unittest.main()
