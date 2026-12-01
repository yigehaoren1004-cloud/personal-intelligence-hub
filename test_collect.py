import unittest
from collect import merge, parse, canonical
class Tests(unittest.TestCase):
    def test_idempotent(self):
        a={'url':'https://example.org/a?utm_source=x','title':'A','date':'2026-11-01','en':'Practice'}
        b={'url':'https://example.org/a','title':'A updated','date':'2026-11-01'}
        result=merge([a],[b,b]);self.assertEqual(len(result),1);self.assertEqual(result[0]['en'],'Practice');self.assertEqual(merge(result,[b]),result)
    def test_rss(self):
        s={'name':'Test','category':'AI科技','kind':'feed'}
        data=b'<rss><channel><item><title>Example</title><link>https://example.org/1</link><pubDate>Mon, 30 Nov 2026 10:00:00 GMT</pubDate></item></channel></rss>'
        self.assertEqual(parse(s,data)[0]['date'],'2026-11-30')
    def test_atom(self):
        s={'name':'Test','category':'AI科技','kind':'feed'}
        data=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Example</title><link href="https://example.org/1"/><updated>2026-11-30T10:00:00Z</updated></entry></feed>'
        self.assertEqual(len(parse(s,data)),1)
    def test_ofac(self):
        s={'name':'OFAC','category':'贸易合规','kind':'ofac','url':'https://ofac.treasury.gov/recent-actions'}
        rows = parse(s, b'<a href="/recent-actions/20261123">Iran-related Designations</a>')
        self.assertEqual(rows[0]['date'], '2026-11-23')
        curated = dict(rows[0], priority='关注', en='Review the latest designations.')
        items = merge([curated], rows)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['priority'], '关注')
        self.assertEqual(items[0]['en'], curated['en'])
    def test_fr(self):
        s={'name':'FR','category':'贸易合规','kind':'federal_register'}
        self.assertEqual(len(parse(s,b'{"results":[{"title":"Test","html_url":"https://example.org/x","publication_date":"2026-11-30"}]}')),1)
if __name__=='__main__':unittest.main()
