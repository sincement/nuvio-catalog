import tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
from sync import build

class TestCatalog(unittest.TestCase):
    def test_build(self):
        rows = [{'content_id':f'tmdb:{i}', 'content_type':'movie','name':f'Title {i}','added_at':i,'addon_base_url':'https://private.example/token','poster':'https://private.example/token'} for i in range(205)]
        rows += [rows[0], {'content_id':'tt12345','content_type':'series','name':'Series'}, {'content_id':'private:token','content_type':'movie','name':'Private'}]
        with tempfile.TemporaryDirectory() as d:
            with patch.dict('os.environ', {'CATALOG_SORT':'recent'}):
                build(rows,d,repository='example/catalog')
            p=Path(d)
            read=lambda f:json.loads((p/f).read_text())
            self.assertEqual(len(read('manifest.json')['catalogs']),6)
            first=read('catalog/movie/library.json')['metas']
            self.assertEqual(len(first),100)
            self.assertEqual(first[0]['id'],'tmdb:204')
            self.assertEqual(len(read('catalog/movie/library/skip=200.json')['metas']),5)
            self.assertEqual(read('catalog/movie/library/skip=300.json')['metas'],[])
            self.assertNotIn('private.example',str(first))
            self.assertEqual(len(read('catalog/series/library.json')['metas']),1)

    def test_poster_sources(self):
        from sync import meta
        row = {'content_id':'tt12345','content_type':'movie','name':'Example'}
        self.assertEqual(meta(row)['poster'], 'https://images.metahub.space/poster/medium/tt12345/img')
        self.assertEqual(meta(dict(row, poster='https://private.example/secret'))['poster'], meta(row)['poster'])
        self.assertEqual(meta(dict(row, poster='https://m.media-amazon.com/images/M/example.jpg'))['poster'], 'https://m.media-amazon.com/images/M/example.jpg')
        self.assertNotIn('poster', meta(dict(row, content_id='tmdb:123', poster='https://image.tmdb.org/t/p/w500/a.jpg?key=secret')))

    def test_default_alphabetical_and_recent_independent(self):
        rows = [
            {'content_id':'tt1','content_type':'movie','name':'Zebra','added_at':3},
            {'content_id':'tt2','content_type':'movie','name':'apple','added_at':1},
            {'content_id':'tt3','content_type':'series','name':'Zoo','added_at':3},
            {'content_id':'tt4','content_type':'series','name':'A Show','added_at':1}
        ]
        with tempfile.TemporaryDirectory() as d, patch.dict('os.environ', {'CATALOG_SORT':''}):
            build(rows,d,repository='example/catalog')
            for kind, first, newest in [('movie','tt2','tt1'),('series','tt4','tt3')]:
                read=lambda name: json.loads((Path(d)/f'catalog/{kind}/{name}.json').read_text())['metas']
                self.assertEqual(read('library')[0]['id'],first)
                self.assertEqual(read('recent')[0]['id'],newest)
            self.assertIn('Copy manifest URL',(Path(d)/'index.html').read_text())

    def test_leading_articles(self):
        from sync import title_key
        titles = ['The Godfather', 'Zebra', 'An Education', 'A Beautiful Day', 'The Accountant', 'Theatre', 'Alien', 'A']
        self.assertEqual(sorted(titles, key=title_key), ['A', 'The Accountant', 'Alien', 'A Beautiful Day', 'An Education', 'The Godfather', 'Theatre', 'Zebra'])

    def test_official_and_template_homepages(self):
        for repo, official in [('chreid1973/nuvio-library-catalog', True), ('another-user/nuvio-library-catalog', False)]:
            with self.subTest(repo=repo), tempfile.TemporaryDirectory() as d:
                build([], d, repository=repo)
                p = Path(d)
                self.assertEqual((p/'index.html').read_text(), (p/('about.html' if official else 'install.html')).read_text())
                self.assertIn('Copy manifest URL', (p/'install.html').read_text())
                self.assertIn('Self-Hosted Install', (p/'about.html').read_text())
                self.assertEqual(len(json.loads((p/'manifest.json').read_text())['catalogs']), 6)
