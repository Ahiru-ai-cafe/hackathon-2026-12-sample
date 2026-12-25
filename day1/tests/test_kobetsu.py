import html
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class Individual(unittest.TestCase):
    def test_build(self):
        before = read('kobetsu.html')
        subprocess.run([sys.executable, 'build.py'], cwd=ROOT, check=True)
        self.assertEqual(before, read('kobetsu.html'))
        self.assertIn('href="kobetsu.html"', read('tejun.html'))

    def test_sources(self):
        page = read('kobetsu.html')
        blocks = {key: html.unescape(body) for key, body in
                  re.findall(r'<pre [^>]*id="([^"]+)"[^>]*>(.*?)</pre>', page, re.S)}
        topics = json.loads(read('kobetsu/odai.json'))
        self.assertEqual(len(topics), 11)
        for t in topics:
            n = t['no']
            path = f"kobetsu/take/{n}-{t['slug']}.md"
            url = 'https://github.com/Ahiru-ai-cafe/hackathon-2026-12-sample/blob/main/day1/' + path
            self.assertEqual(blocks['ume-'+n], read(f'kobetsu/ume/{n}.txt'))
            self.assertEqual(blocks['take-'+n], read(path))
            self.assertIn('「'+t['word']+'」', read(path).split('## 合言葉')[-1])
            self.assertEqual(blocks['url-'+n], read('prompts/take-url.txt').replace('{{SHIJISHO_URL}}', url))
            self.assertNotIn(t['word'], blocks['url-'+n])
            section = page.split(f'id="odai-{n}">')[1].split('</section>')[0]
            heading = ''
            lines = []
            for tag, text in re.findall(r'<(h4|li)>(.*?)</\1>', section.split('<h3>松')[1]):
                if tag == 'h4':
                    heading = text
                else:
                    lines.append(html.unescape(heading+'：'+text))
            self.assertEqual(lines, read(f'kobetsu/matsu/{n}.txt').splitlines())
            sample = 'mihon/kobetsu/'+t['sample']
            self.assertIn(f'href="{sample}"', section)
            self.assertTrue((ROOT/sample).is_file())
        self.assertEqual(blocks['hinagata-matsu'], read('hinagata-matsu.md'))
        self.assertEqual(blocks['komatta'], read('prompts/komatta.txt'))

    def test_markup(self):
        for path in ['kobetsu.html','mihon/kobetsu/11-renshu.html','mihon/kobetsu/12-hikkoshi.html']:
            page = read(path)
            ids = re.findall(r' id="([^"]+)"', page)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertNotRegex(page, r'innerHTML|Claude|アヒル|[\U0001f300-\U0001faff]|border-(top|left)|src=|@import|fetch\(|toISOString')
            for key in re.findall(r'data-copy="([^"]+)"', page):
                self.assertIn(key, ids)

    def test_apps(self):
        subprocess.run(['node','tests/kobetsu.js'], cwd=ROOT, check=True)
