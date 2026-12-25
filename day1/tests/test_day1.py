from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'tejun.html'
URL = 'https://github.com/Ahiru-ai-cafe/hackathon-2026-12-sample/blob/main/day1/shijisho-take.md'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.blocks = {}
        self.current = None
        self.feed(path.read_text(encoding='utf8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == 'pre':
            self.current = attrs['id']
            self.blocks[self.current] = ''

    def handle_endtag(self, tag):
        if tag == 'pre':
            self.current = None

    def handle_data(self, data):
        if self.current:
            self.blocks[self.current] += data


class Day1(unittest.TestCase):
    def test_build(self):
        before = INDEX.read_bytes()
        subprocess.run([sys.executable, ROOT / 'build.py'], check=True)
        self.assertEqual(before, INDEX.read_bytes())

    def test_text(self):
        files = [*(ROOT/'prompts').glob('*.txt'), *ROOT.glob('*-matsu.md'), ROOT/'shijisho-take.md']
        page = Page(INDEX)
        self.assertEqual(page.blocks, {p.stem: p.read_text(encoding='utf8').replace(
            '{{SHIJISHO_URL}}', URL) for p in files})
        self.assertCountEqual(page.blocks, [a['data-copy'] for _, a in page.tags if 'data-copy' in a])

    def test_prompt_wording(self):
        for pattern in ('prompts/**/*.txt', 'kobetsu/**/*.txt', '**/*.md'):
            for path in ROOT.glob(pattern):
                self.assertNotIn('HTMLファイルの全文', path.read_text(), path)

    def test_pages(self):
        for path in [INDEX, *(ROOT/'mihon'/f'{k}.html' for k in ('ume','take','matsu'))]:
            source = path.read_text(encoding='utf8')
            self.assertNotRegex(source, r'(?i){{|innerHTML|Claude|🦆|fetch\s*\(|XMLHttpRequest')
            tags = Page(path).tags
            ids = [a['id'] for _, a in tags if 'id' in a]
            self.assertEqual(len(ids), len(set(ids)))
            for tag, attrs in tags:
                if tag == 'script':
                    self.assertNotIn('src', attrs)
                if tag == 'link':
                    self.assertEqual(path, INDEX)
                    self.assertEqual(attrs['href'], '/images/cafe-illustration-icon.png')
                if tag == 'a':
                    href = attrs['href']
                    if href.startswith('#'):
                        self.assertIn(href[1:], ids)
                    elif href == URL:
                        self.assertEqual(path, INDEX)
                    else:
                        self.assertTrue((path.parent/href).is_file(), href)

    def run_js(self, key, checks):
        if not shutil.which('node'):
            self.skipTest('node がありません')
        source = (ROOT/'mihon'/f'{key}.html').read_text(encoding='utf8')
        script = re.search('<script>(.*?)</script>', source, re.S)[1]
        mock = """
const assert = require('node:assert/strict')
const elements = {}
function element(){
  return {value:'', children:[], add(){}, setAttribute(){},
    append(...items){this.children.push(...items)}, replaceChildren(){this.children=[]}}
}
const document = {getElementById:id=>elements[id] ||= element(),
  querySelectorAll:()=>[element(),element(),element()], createElement:element}
function Option(){}
let confirm = ()=>true
let stored = '{'
const localStorage = {getItem:()=>stored,setItem:(k,v)=>stored=v}
"""
        subprocess.run(['node','-e',mock + script + '\n' + checks], check=True)

    def test_take(self):
        self.run_js('take', """
assert.equal(people.length,0)
addPerson('  ')
assert.equal(people.length,0)
for(const name of ['参加者A','参加者B','参加者C']) addPerson(name)
assert(people.every(p=>p.status==='未回答'))
fields.forEach((f,i)=>f.value=['会','土曜','広場'][i])
people[0].status='出席'
people[1].status='欠席'
update()
assert.equal(message.value,'会\\n日時：土曜\\n場所：広場\\n未回答 1人\\n出席 1人\\n欠席 1人')
assert(!message.value.includes('参加者'))
save()
people=[]
fields[0].value=''
restore()
assert.equal(fields[0].value,'会')
assert.equal(people[1].status,'欠席')
confirm=()=>false
removePerson(0)
assert.equal(people.length,3)
confirm=()=>true
removePerson(0)
assert.equal(people.length,2)
assert(get('total').textContent.includes('出席 0人'))
stored='{"people":[null]}'
people=[]
restore()
assert.equal(people.length,0)
""")

    def test_matsu(self):
        self.run_js('matsu', """
for(const name of ['A','B','C']) addPerson(name)
people.forEach(p=>p.lunch=true)
people[0].status=people[1].status='出席'
update()
assert.equal(get('total').textContent,'出席 2人　お弁当 2個')
people[1].status='欠席'
save()
people=[]
restore()
render()
assert.equal(get('total').textContent,'出席 1人　お弁当 1個')
assert.equal(message.value,'練習会のお弁当を1個お願いします。')
people[0].lunch=false
update()
assert(message.value.includes('0個'))
""")


if __name__ == '__main__':
    unittest.main()
