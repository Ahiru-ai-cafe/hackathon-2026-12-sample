const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')

// 必要な画面操作だけをまねて、HTML内のスクリプトをそのまま実行します。
class Element {
  value = ''
  children = []
  append(...items){ this.children.push(...items) }
  add(item){ this.append(item) }
  replaceChildren(){ this.children = [] }
  insertRow(){ const row = new Element(); this.append(row); return row }
  insertCell(){ return this.insertRow() }
  setAttribute(){}
  reset(){}
}
function openApp(no, stored=null){
  const dir = 'mihon/kobetsu/'
  const file = fs.readdirSync(dir).find(f => f.startsWith(no+'-'))
  const script = fs.readFileSync(dir+file,'utf8').split('<script>')[1].split('</script>')[0]
  const nodes = {}
  const ctx = vm.createContext({
    document:{getElementById:id => nodes[id] ??= new Element(),createElement:()=>new Element()},
    Option:Element, TextDecoder, AbortController, URLSearchParams, setTimeout, clearTimeout,
    localStorage:{getItem:()=>stored,setItem:(_,v)=>stored=v},
    urls:[], fetch:async url=>{ctx.urls.push(url); throw Error('offline')}
  })
  const run = code => vm.runInContext(code,ctx)
  run(script)
  return {run,nodes,stored:()=>stored,urls:ctx.urls}
}
for(const no of ['11','12']){
  for(const bad of ['{','{"budget":"0","rows":[null]}']){
    assert.equal(openApp(no,bad).run('rows.length'),0)
  }
}
const cal = openApp('11')
for(const [year,count] of [[2027,28],[2028,29]]){
  cal.run('selected="'+year+'-02-01"; render()')
  assert.equal(cal.nodes.grid.children.flatMap(w=>w.children.flatMap(c=>c.children)).length,count)
}
cal.run('selected="2027-12-31"; move(1)')
assert.equal(cal.run('selected'),'2028-01-01')
cal.run(`
const event = {day:"2099-02-01", start:"12:00", end:"13:00", what:"練習", place:"広場", gear:"笛"}
rows = [{...event,start:"",end:""},event,{...event,start:"09:00"}]
selected = event.day
render()
save()`)
assert.equal(cal.run('rows.map(r=>r.start).join()'),'09:00,12:00,')
assert.match(cal.nodes.nearest.textContent,/09:00/)
assert.match(cal.nodes.message.value,/12:00〜13:00 練習 場所：広場 持ち物：笛/)
assert.equal(cal.run('valid({...event,end:"11:00"})'),false)
assert.equal(openApp('11',cal.stored()).run('rows.length'),3)

const shop = openApp('12')
shop.run(`budget="1000"
const item={what:"皿",room:"キッチン",bought:false,price:"300",count:"2",paid:"500"}
rows=[item,{...item,bought:true,room:"寝室"}]; render(); save()`)
assert.match(shop.nodes.total.textContent,/1200円.*500円.*-100円/)
assert.match(shop.nodes.warning.textContent,/超え/)
shop.run('$("pending").checked=true; render()')
assert.equal(shop.nodes.list.children.length,1)
shop.run('$("filter").value="寝室"; render()')
assert.equal(shop.nodes.list.children.length,0)
assert.equal(openApp('12',shop.stored()).nodes.total.textContent,shop.nodes.total.textContent)
assert.equal(shop.run('integer("-1") || integer("1.2") || integer("")'),false)

async function imports(){
  const {run,nodes} = openApp('07')
  nodes.encoding.value='Shift_JIS'
  const bytes=Buffer.concat([Buffer.from('date,shop,cost\n2026/12/01,'),Buffer.from([0x93,0x8c,0x8b,0x9e]),Buffer.from(',300')])
  nodes.statement.files=[{arrayBuffer:async()=>bytes}]
  await nodes.statement.onchange()
  assert.match(nodes.raw.value,/東京/)
  nodes.preview.onclick()
  nodes.commit.onclick()
  nodes.rules.value='abc,食費\na,交通'
  nodes.raw.value='店,額,日\nABC店,"￥1,200",2026年12月2日\nx,300円,2026-12-03\ny,-1,2026/12/04\nbad'
  nodes.raw.oninput()
  run('$("shop").selectedIndex=0; $("cost").selectedIndex=1; $("when").selectedIndex=2')
  nodes.preview.onclick()
  assert.equal(run('draft.map(r=>r.category).join()'),'食費,未分類')
  assert.match(nodes.report.textContent,/2件（4、5行目）/)
  const select=nodes.review.children[1].children[0]
  select.value='交通'
  select.onchange()
  nodes.commit.onclick()
  assert.equal(run('data.entries.map(r=>r.amount).join()'),'300,1200,300')
  assert.equal(run('data.entries[2].category'),'交通')
  assert.ok(run('valid(data)'))
  const weather=openApp('08')
  weather.run('$("home"); $("destination")')
  weather.nodes.home.value='熱海'
  weather.nodes.destination.value='沼津'
  await weather.nodes.weatherForm.onsubmit({preventDefault(){}})
  assert.equal(weather.urls.length,2)
  for(const url of weather.urls) assert.equal(new URL(url).hostname,'api.open-meteo.com')
  assert.match(weather.urls[0],/latitude=35.0960&longitude=139.0716/)
  assert.match(weather.urls[1],/latitude=35.0956&longitude=138.8635/)
  assert.match(weather.nodes.status.textContent,/取得できません/)
}
imports().catch(error=>{console.error(error);process.exitCode=1})

// 直接開く、一覧に戻る、履歴で再表示する順にハッシュを変えます。
const page = fs.readFileSync('kobetsu.html','utf8')
const links = [...page.matchAll(/href="(#odai-\d+)"/g)].map(([,hash])=>({
  hash, setAttribute(name,value){ this[name]=value }
}))
const panels = Object.fromEntries(links.map(l=>[l.hash,{scrollIntoView(){}}]))
const location = {hash:'#odai-07'}
const window = {}
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0],{
  location, window, document:{
    getElementById:id=>panels['#'+id],
    querySelector:hash=>panels[hash],
    querySelectorAll:selector=>selector==='nav a'?links:[]
  }
})
assert.equal(links.length,11)
for(const hash of ['#odai-07','#list','#odai-07','#odai-12','']){
  location.hash=hash
  window.onhashchange()
  for(const link of links){
    assert.equal(link['aria-current'],String(link.hash===hash))
    assert.equal(panels[link.hash].hidden,link.hash!==hash)
  }
}
