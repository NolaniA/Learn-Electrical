import unittest, tempfile, pathlib, sqlite3
import app
class CourseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.old=app.DB;app.DB=pathlib.Path(self.temp.name)/'test.sqlite3';self.con=app.connect()
    def tearDown(self):
        self.con.close();app.DB=self.old;self.temp.cleanup()
    def test_content(self):
        self.assertEqual(len(app.LESSONS),42);self.assertEqual(sum(len(l['questions']) for l in app.LESSONS.values()),84)
        for l in app.public_course()['lessons']:
            for q in l['questions']:self.assertNotIn('answer',q)
    def test_wrong_answer_and_unlock(self):
        with self.assertRaises(ValueError):app.process(self.con,'/api/answer',{'id':'L02','index':0,'value':10})
        r=app.process(self.con,'/api/answer',{'id':'L01','index':0,'value':1});self.assertFalse(r['correct']);self.assertEqual(r['state']['L01']['step'],0)
        r=app.process(self.con,'/api/answer',{'id':'L01','index':0,'value':0});self.assertTrue(r['correct'])
        with self.assertRaises(ValueError):app.process(self.con,'/api/answer',{'id':'L01','index':0,'value':0})
        app.process(self.con,'/api/answer',{'id':'L01','index':1,'value':0})
        with self.assertRaises(ValueError):app.process(self.con,'/api/finish',{'id':'L01','notes':'abc','checks':[True]*3})
        app.process(self.con,'/api/finish',{'id':'L01','notes':'Simulation result 0 mA','checks':[True]*3});self.con.commit()
        with app.connect() as c:
            self.assertTrue(app.state(c)['L01']['done']);self.assertTrue(app.unlocked(c,'L02'));self.assertEqual(app.state(c)['L01']['attempts'],3)
    def test_complete_all(self):
        for lid,l in app.LESSONS.items():
            for i,q in enumerate(l['questions']):
                self.assertTrue(app.process(self.con,'/api/answer',{'id':lid,'index':i,'value':q['answer']})['correct'])
            app.process(self.con,'/api/finish',{'id':lid,'notes':'simulated evidence','checks':[True]*3})
        self.assertEqual(sum(s['done'] for s in app.state(self.con).values()),42)
if __name__=='__main__':unittest.main()
