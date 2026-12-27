import json
import tempfile
import threading
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from api import retrieve,safety_flag,make_server
class Retrieval(unittest.TestCase):
    def test_holdout(self):
        cases=[("relay","wireless internet disconnected","IT-01"),("relay","print job stuck","IT-02"),("relay","locked account sign in","IT-03"),("relay","high memory slow computer","IT-04"),("relay","mailbox send receive","IT-05"),("relay","external monitor no signal","IT-06"),("motorlens","rough idle p0300","AUTO-P0300"),("motorlens","P0455 emissions","AUTO-P0455"),("motorlens","P0128 temperature","AUTO-P0128"),("motorlens","weak crank starter","AUTO-04"),("motorlens","soft brake pedal","AUTO-05"),("motorlens","engine overheating steam","AUTO-06")]
        for domain,q,expected in cases:
            with self.subTest(q=q): self.assertEqual(retrieve(domain,q)["results"][0]["id"],expected)
    def test_abstain(self): self.assertTrue(retrieve("relay","astronomy telescope")["abstained"])
    def test_safety(self): self.assertTrue(safety_flag("flashing warning light"));self.assertFalse(safety_flag("radio volume"))
    def test_exact_priority(self): self.assertEqual(retrieve("motorlens","p0455 rough idle shaking misfires")["results"][0]["id"],"AUTO-P0455")
class HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.token="test-only-"+"x"*32
        cls.server=make_server("127.0.0.1",0,cls.token,cls.tmp.name+"/db.sqlite")
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base="http://127.0.0.1:"+str(cls.server.server_port)
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()
    def call(self,path,body=None,auth=True):
        headers={"Content-Type":"application/json"}
        if auth: headers["Authorization"]="Bearer "+self.token
        req=Request(self.base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
        try:
            with urlopen(req,timeout=3) as r: return r.status,json.load(r)
        except HTTPError as e: return e.code,json.load(e)
    def test_health(self): self.assertEqual(self.call("/health",auth=False)[0],200)
    def test_auth(self): self.assertEqual(self.call("/tickets",auth=False)[0],401)
    def test_missing_auth_post(self): self.assertEqual(self.call("/retrieve",{"domain":"relay","query":"printer"},False)[0],401)
    def test_retrieval_api(self):
        status,r=self.call("/retrieve",{"domain":"motorlens","query":"P0300 flashing"})
        self.assertEqual(status,200);self.assertTrue(r["safety_review"]);self.assertEqual(r["results"][0]["id"],"AUTO-P0300");self.assertTrue(r["model_contract"]["requires_human_review"])
    def test_invalid_domain(self): self.assertEqual(self.call("/retrieve",{"domain":"not-a-domain","query":"test"})[0],400)
    def test_invalid_query(self): self.assertEqual(self.call("/retrieve",{"domain":"relay","query":"a"*501})[0],400)
    def test_large(self): self.assertEqual(self.call("/retrieve",{"domain":"relay","query":"a"*5000})[0],413)
    def test_ticket(self):
        status,r=self.call("/tickets",{"domain":"relay","category":"IT-02"})
        self.assertEqual(status,201);self.assertIn(r,self.call("/tickets")[1]["tickets"])
        self.assertNotIn("query",r)
    def test_injection_category(self): self.assertEqual(self.call("/tickets",{"domain":"relay","category":"IT-02'); DROP TABLE tickets;--"})[0],400)
    def test_not_found(self): self.assertEqual(self.call("/private")[0],404)
if __name__=="__main__": unittest.main()
