from pathlib import Path
from html import escape
import re

SHIJISHO_URL = "https://github.com/Ahiru-ai-cafe/hackathon-2026-12-sample/blob/main/day1/shijisho-take.md"
ROOT = Path(__file__).resolve().parent


def embed(match):
    name = match[1]
    if name == 'SHIJISHO_URL':
        return SHIJISHO_URL
    path = ROOT / (name if name.endswith('.md') else f'prompts/{name}.txt')
    body = path.read_text(encoding='utf-8').replace('{{SHIJISHO_URL}}', SHIJISHO_URL)
    return (f'<pre id="{path.stem}" tabindex="0">{escape(body)}</pre>'
            f'<button data-copy="{path.stem}">コピーする</button>'
            '<span aria-live="polite"></span>')


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def copy_button(key, label):
    return f'<button data-copy="{key}">{label}</button><span aria-live="polite"></span>'


def code_copy():
    return re.sub(r'{{(code-denai|code-tochu)}}',
                  lambda m: escape(read(f'prompts/{m[1]}.txt')), read('code-copy.html'))


def individual():
    import json
    links, chapters = [], []
    for item in json.loads(read('kobetsu/odai.json')):
        n, slug = item['no'], item['slug']
        title = n + '　' + escape(item['title'])
        links.append(f'<a href="#odai-{n}"><b>{title}</b>梅　{escape(item["ume"])}'
                     f'<br>竹　{escape(item["take"])}<br>松　{escape(item["matsu"])}</a>')
        path = f'kobetsu/take/{n}-{slug}.md'
        url = SHIJISHO_URL.rsplit('/', 1)[0] + '/' + path
        prompt = read('prompts/take-url.txt').replace('{{SHIJISHO_URL}}', url)
        groups = {}
        for line in read(f'kobetsu/matsu/{n}.txt').splitlines():
            heading, text = line.split('：', 1)
            groups.setdefault(heading, []).append(f'<li>{escape(text)}</li>')
        hints = ''.join(f'<h4>{escape(h)}</h4><ul>{"".join(rows)}</ul>' for h, rows in groups.items())
        chapters.append(f"""
<section id="odai-{n}">
<h2>{title}</h2><a href="#list">お題の一覧に戻る</a>
<article><h3>梅（見ながら作る）</h3>
<ol><li>下の文章をAIのアプリに貼ります。</li><li>できたHTMLを<a href="ugokasu.html">貼って動かします</a>。</li><li>気になるところを1つずつ直してもらいます。</li></ol>
<pre tabindex="0" id="ume-{n}">{escape(read(f'kobetsu/ume/{n}.txt'))}</pre>
{copy_button('ume-'+n, 'プロンプトをコピーする')}</article>
<article><h3>竹（指示書を渡す）</h3>
<pre tabindex="0" id="url-{n}">{escape(prompt)}</pre>
{copy_button('url-'+n, 'URLを渡すプロンプトをコピーする')}
<p>AIが合言葉「{escape(item['word'])}」を答えたら読めています。読めないときは本文を貼ります。</p>
{copy_button('take-'+n, '本文をコピーする')}
<details><summary>指示書の全文</summary><pre tabindex="0" id="take-{n}">{escape(read(path))}</pre></details></article>
<article><h3>松（自分で指示書を書く）</h3>{hints}
{copy_button('hinagata-matsu', 'ひな形をコピーする')}</article>
<a href="mihon/kobetsu/{escape(item['sample'])}">完成見本を見る</a>
<p>見本には、竹より多い機能が入っていることがあります。</p>
<a href="#list">お題の一覧に戻る</a></section>""")
    template = re.sub(r'{{(hinagata-matsu.md|komatta)}}', embed, read('template-kobetsu.html'))
    return template.replace('{{APP_NOTE}}', read('app-note.html')).replace('{{LIST}}', '\n'.join(links)).replace('{{CHAPTERS}}', ''.join(chapters))


LEVELS = [('ume', '梅', '見ながら作る'), ('take', '竹', '指示書を渡す'), ('matsu', '松', '自分で書く')]
FIRST = dict(no='01', title='みんなの教室　集まりの出欠', ume='お知らせカード',
             take='集まりの出欠メモ', matsu='お弁当の注文')
SHORT = ['定休日の設定', '自動仕分け', '駅から近い順', '文体の指定', '用途別の型', 'CSVの読み込み',
         '2か所の気温と服装', '話者の記録', '種類別の記録', 'くり返しの予定', '候補の比較']


def files(item):
    n = item['no']
    paths = ['ugokasu.html', 'hinagata-matsu.md', 'prompts/take-url.txt', 'prompts/komatta.txt',
             'prompts/code-denai.txt', 'prompts/code-tochu.txt']
    if n == '01':
        paths += ['tejun.html', 'shijisho-take.md', 'kinyurei-matsu.md', 'prompts/take-chumon.txt']
        paths += [f'prompts/ume-{i}.txt' for i in range(1, 4)]
        paths += [f'mihon/{key}.html' for key, *_ in LEVELS]
    else:
        paths += ['kobetsu.html', 'kobetsu/odai.json', f'kobetsu/ume/{n}.txt',
                  f'kobetsu/take/{n}-{item["slug"]}.md', f'kobetsu/matsu/{n}.txt',
                  'mihon/kobetsu/' + item['sample']]
    for path in paths:
        if not (ROOT / path).is_file():
            raise FileNotFoundError(path)
    return ''.join(f'<li><code>{p}</code></li>' for p in paths)


def school(tejun, kobetsu):
    import json
    doors, rooms = [], []
    for item in [FIRST] + json.loads(read('kobetsu/odai.json')):
        n = item['no']
        first = n == '01'
        title = escape(item['title'])
        start = '<strong>はじめての方はここから</strong>' if first else ''
        doors.append(f"""<a class="door" href="#heya-{n}"><span class="sign"><b>{n}</b>
<svg aria-hidden="true" viewBox="0 0 64 64"><use href="#pic{n}"/></svg>
<span>{start}{title}</span></span><span data-stamps="{n}"></span></a>""")
        if first:
            sample = 'tejun.html#samples'
            lessons = [re.search(f'<section id="{key}">.*?</section>', tejun, re.S)[0]
                       .replace('href="#save"', 'href="tejun.html#save"') for key, *_ in LEVELS]
        else:
            sample = 'mihon/kobetsu/' + item['sample']
            chapter = kobetsu.split(f'<section id="odai-{n}">')[1].split('</section>')[0]
            lessons = re.findall('<article>.*?</article>', chapter, re.S)
            lessons = [re.sub('<h3>.*?</h3>|<ol>.*?</ol>', '', lesson, flags=re.S) for lesson in lessons]
            note = chapter.rsplit('</article>', 1)[1].split('<a href="#list">')[0]
            lessons[2] = lessons[2].replace('hinagata-matsu', 'blank-'+n)
            lessons[2] += (f'<details><summary>ひな形を読む</summary><pre id="blank-{n}" tabindex="0">'
                           f'{escape(read("hinagata-matsu.md"))}</pre></details>')
        screens, panels = [], []
        for i, (key, label, method) in enumerate(LEVELS):
            uid = n + '-' + key
            description = SHORT[int(n)-2] if i == 2 and not first else escape(item[key])
            screens.append(f"""<div><button class="screen" aria-expanded="false" aria-controls="heya-{uid}">
<span class="painting"><svg viewBox="0 0 150 200" aria-hidden="true"><use href="#{key}-art"/></svg></span>
<b>{label}</b></button><strong>{method}</strong>{description}
<button data-done="{uid}" aria-label="{label} できた！" aria-pressed="false">できた！</button></div>""")
            run = 'ugokasu.html?heya=' + uid
            body = lessons[i].replace('href="ugokasu.html"', f'href="{run}"')
            if not first:
                body += note
            else:
                body += f'<a href="mihon/{key}.html">完成見本を見る</a>'
            links = """<a target="_blank" rel="noopener" href="https://chatgpt.com/">ChatGPTを開く</a>
<a target="_blank" rel="noopener" href="https://gemini.google.com/">Geminiを開く</a>
<small>アプリが開かないときは、ホーム画面のアプリから開いてください。</small>"""
            go = f'<a href="{run}">貼って動かす</a>'
            guide = '<button type="button" data-guide>コピーする方法を見る</button>'
            steps = (f'<div class="steps open">{links} {guide} {go}</div>' if first else
                     f"""<h2>{label}　{escape(item[key])}</h2><div class="steps"><div>① 下の文章をコピーします</div>
<div>② AIのアプリに貼ります<br>{links}</div><div>③ できたコードを<br>{guide} {go}</div>
<div>④ 気になるところを、1つずつAIに直してもらいます</div></div>""")
            panels.append(f"""<div class="lesson" hidden tabindex="-1" id="heya-{uid}" aria-label="{label}の手順" role="region">
{steps}{body}<div data-slot></div>{go} <a href="#heya-{n}">襖に戻ります</a></div>""")
        rooms.append(f"""<section hidden class="room" id="heya-{n}" tabindex="-1">
<a href="#school">学校の画面に戻る</a><h2>{n}　{title}</h2>
<div data-stamps="{n}"></div><div data-plate="{n}"><span></span></div><button data-home="{n}">ここをわたしの部屋にする</button>
<p>左からやさしい順です。襖を1枚押してください。</p>
<div class="alcove"><a href="{sample}">完成見本</a><svg viewBox="0 0 100 90" aria-hidden="true"><use href="#mochi"/></svg></div>
<div class="screens">{''.join(screens)}</div>
{''.join(panels)}<details><summary>このお部屋のファイル</summary><ul>{files(item)}</ul></details></section>""")
    copy = tejun.split('/* copy-start */')[1].split('</script>')[0]
    return (read('template-gakkou.html').replace('{{CODE_COPY}}', code_copy())
            .replace('{{APP_NOTE}}', read('app-note.html')).replace('{{DOORS}}', ''.join(doors))
            .replace('{{ROOMS}}', ''.join(rooms)).replace('{{COPY}}', copy))


if __name__ == '__main__':
    tejun = re.sub(r'{{([\w.-]+)}}', embed, read('template.html').replace('{{CODE_COPY}}', code_copy())
                   .replace('{{APP_NOTE}}', read('app-note.html')))
    kobetsu = individual()
    (ROOT / 'tejun.html').write_text(tejun, encoding='utf-8')
    (ROOT / 'kobetsu.html').write_text(kobetsu, encoding='utf-8')
    (ROOT / 'index.html').write_text(school(tejun, kobetsu), encoding='utf-8')
