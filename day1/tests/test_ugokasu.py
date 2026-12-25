from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'ugokasu.html').read_text(encoding='utf8')
FUNCTIONS, UI = re.findall(r'<script>(.*?)</script>', PAGE, re.S)


class Runner(unittest.TestCase):
    def check_js(self, checks):
        subprocess.run(['node'], input="const assert = require('node:assert/strict')\n"
                       + FUNCTIONS + checks, text=True, check=True)

    def test_extract(self):
        self.check_js(r"""
const doc = '<!DOCTYPE html><HTML>ABC</HTML>'
const fence = s => '```html\n' + s + '\n```'
assert.equal(extractHtml(fence(doc)), doc)
assert.equal(extractHtml('こちらです。' + doc + '終わり'), doc)
assert.equal(extractHtml([fence('<html>old</html>'),fence(doc),fence('abc')].join('\n')), doc)
assert.equal(extractHtml(fence('<html>途中')), '<html>途中')
assert.equal(extractHtml('<html>old</html>\n\n' + doc), doc)
assert.equal(extractHtml('<html>old</html>' + doc + '\n終わり'), doc)
assert.equal(extractHtml('こんにちは'), '')
assert.equal(extractHtml('説明<html>OK</html>以上'), '<html>OK</html>')
""")

    def test_document_and_storage(self):
        self.check_js(r"""
const vm = require('node:vm')
const prefix = '<!DOCTYPE html>'
const body = '\n<html><script>go()</script></html>'
const seed = {x:'</script>\u2028\u2029'}
const output = buildDoc(prefix + body, seed)
assert.ok(output.startsWith(prefix + '<script>'))
assert.ok(output.endsWith('</script>' + body))
assert.ok(buildDoc(body, {}).startsWith('<!doctype html><script>'))
const source = output.slice(prefix.length + 8, output.indexOf('</script>'))
assert.doesNotMatch(source, /[\u2028\u2029]/)
const sent = [], listeners = {}
let copied = false
const ctx = {
  navigator:{clipboard:{writeText:async () => {throw Error()}}},
  document:{createElement:()=>({style:{},focus(){},select(){},remove(){}}),
            body:{append(){}},execCommand:cmd => copied = cmd === 'copy'},
  parent:{postMessage:m => sent.push(structuredClone(m))},
  addEventListener:(name, fn) => listeners[name] = fn
}
ctx.window = ctx
vm.runInNewContext(source, ctx)
const s = ctx.localStorage
assert.equal(s.x, seed.x)
assert.equal(s.length, 1)
assert.equal(s.key(0), 'x')
assert.equal(s.key(1), null)
assert.equal(s.getItem('missing'), null)
s.setItem('a', 1)
s.b = false
assert.equal(s.getItem('b'), 'false')
assert.equal(s.a, '1')
assert.deepEqual(Object.keys(s), ['x','a','b'])
delete s.b
s.removeItem('x')
s.clear()
assert.equal(s.length, 0)
ctx.sessionStorage.a = 'temp'
assert.equal(ctx.sessionStorage.getItem('a'), 'temp')
assert.deepEqual(sent, [{...seed,a:'1'},{...seed,a:'1',b:'false'},{...seed,a:'1'},{a:'1'},{}]
  .map(data => ({type:'data',data})))
listeners.error({message:'oops',lineno:2})
assert.deepEqual(sent.pop(), {type:'error',message:'oops',line:2})
ctx.navigator.clipboard.writeText('hello').then(() => assert.ok(copied))
""")

    def test_page(self):
        self.assertNotIn('allow-same-origin', PAGE.lower())
        self.assertIn('sandbox="allow-scripts allow-forms allow-modals allow-downloads allow-popups allow-popups-to-escape-sandbox"', PAGE)
        self.assertEqual((ROOT/'tejun.html').read_text().count('href="ugokasu.html"'), 6)
        subprocess.run(['node', '--check'], input=FUNCTIONS + UI, text=True, check=True)

    def test_room_storage(self):
        setup = UI[UI.index('const heya'):UI.index('function valid')]
        self.check_js("""
const db = new Map()
const localStorage = {
  getItem: key => db.get(key),
  setItem: (key,value) => db.set(key,value),
  removeItem: key => db.delete(key)
}
function openRoom(search) {
  const location = {search}
  const link = {href:'tejun.html'}
  const $ = () => link
""" + setup + """
  return {link,read,store}
}
for (const key of ['prev','ran','code','data']) {
  openRoom('').store(key,'original')
  for (const id of ['01-ume','11-ume','11-take','12-matsu']) {
    const room = openRoom('?heya='+id)
    assert.equal(room.link.href,'index.html#heya-'+id)
    assert.equal(room.read(key),'')
    room.store(key,id)
    assert.equal(db.get('ugokasu-'+id+'-'+key),id)
  }
  for (const id of ['','1-ume','00-ume','13-take','01-x','11-ume%0A','01-matsu-extra','x11-ume']) {
    const room = openRoom('?heya='+id)
    assert.equal(room.link.href,'tejun.html')
    assert.equal(room.read(key),'original')
  }
  openRoom('?heya=11-ume').store(key,'')
  assert.equal(openRoom('?heya=11-take').read(key),'11-take')
}
""")
