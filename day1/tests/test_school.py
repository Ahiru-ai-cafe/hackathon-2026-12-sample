import html
import json
import re
import subprocess
import unittest
from urllib.parse import urlsplit

from test_day1 import Page, ROOT


class School(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT/'index.html').read_text()
        cls.page = Page(ROOT/'index.html')

    def test_rooms(self):
        ids = [f'heya-{n:02}' for n in range(1, 13)]
        panels = [room+'-'+key for room in ids for key in ('ume','take','matsu')]
        tags = self.page.tags
        self.assertEqual([a['id'] for _,a in tags if a.get('class') == 'room'], ids)
        self.assertEqual([a['aria-controls'] for t,a in tags if t == 'button' and a.get('class') == 'screen'], panels)
        self.assertEqual([a['id'] for _,a in tags if a.get('class') == 'lesson'], panels)
        self.assertEqual([a['data-done'] for _,a in tags if 'data-done' in a], [p[5:] for p in panels])
        for panel in panels:
            self.assertIn('href="ugokasu.html?heya='+panel[5:]+'"', self.source)
        subprocess.run(['node','--check'], input=self.source.split('<script>')[1].split('</script>')[0],
                       text=True, check=True)

    def test_copy_guide(self):
        self.assertEqual(sum(a.get('id') == 'code-copy' for _, a in self.page.tags), 1)
        lessons = self.source.split('<div class="lesson"')[1:]
        self.assertEqual(len(lessons), 36)
        for lesson in lessons:
            self.assertEqual(lesson.count('<div data-slot></div>'), 1)
            self.assertEqual(lesson.count('<button type="button" data-guide>'), 1)

    def test_text(self):
        # Both existing pages are checked against their sources in test_day1 and test_kobetsu.
        expected = Page(ROOT/'tejun.html').blocks
        expected.update(Page(ROOT/'kobetsu.html').blocks)
        del expected['komatta']
        for topic in json.loads((ROOT/'kobetsu/odai.json').read_text()):
            n = topic['no']
            expected['blank-'+n] = (ROOT/'hinagata-matsu.md').read_text()
            panel = self.source.split(f'id="heya-{n}-matsu"')[1].split('</article>')[0]
            lines = []
            for tag, text in re.findall(r'<(h4|li)>(.*?)</\1>', panel):
                if tag == 'h4':
                    heading = text
                else:
                    lines.append(html.unescape(heading+'：'+text))
            self.assertEqual(lines, (ROOT/f'kobetsu/matsu/{n}.txt').read_text().splitlines())
        self.assertEqual(expected, self.page.blocks)

    def test_files(self):
        groups = re.findall(r'このお部屋のファイル</summary>(.*?)</details>', self.source, re.S)
        self.assertEqual(len(groups),12)
        for group in groups:
            paths = re.findall('<code>(.*?)</code>', group)
            self.assertIn('ugokasu.html', paths)
            self.assertIn('prompts/code-denai.txt', paths)
            self.assertIn('prompts/code-tochu.txt', paths)
            for path in paths:
                self.assertTrue((ROOT/path).is_file(), path)

    def test_links(self):
        pages = {p.resolve():Page(p) for p in [ROOT/name for name in
                 ('index.html','tejun.html','kobetsu.html','ugokasu.html')] + list((ROOT/'mihon').rglob('*.html'))}
        ids = {}
        for path,page in pages.items():
            values = [a['id'] for _,a in page.tags if 'id' in a]
            ids[path] = set(values)
            self.assertEqual(len(values),len(ids[path]),path)
            if path.parent == ROOT:
                self.assertNotRegex(path.read_text(), r'@import|url\(\s*[^#]|innerHTML|fetch\(')
        for path,page in pages.items():
            for tag,a in page.tags:
                if path.parent == ROOT:
                    if 'src' in a:
                        self.assertEqual((tag, a['src']), ('img', 'images/chatgpt-copy.png'))
                        self.assertTrue((ROOT/a['src']).is_file())
                    self.assertNotEqual(tag,'link')
                if 'href' not in a:
                    continue
                url = urlsplit(a['href'])
                if url.scheme:
                    self.assertEqual(tag,'a')
                    continue
                dest = (path.parent/url.path).resolve() if url.path else path
                self.assertIn(dest,pages)
                if url.fragment:
                    self.assertIn(url.fragment,ids[dest],dest)
