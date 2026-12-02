# 2.2.3: поворот экрана — масштаб/ширина пересчитываются, фиксация масштаба возвращается
from playwright.sync_api import sync_playwright
import sys
B='http://localhost:8765/'; bad=0
def ok(n,c):
    global bad; print(('OK   ' if c else 'FAIL ')+n); bad+= (not c)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':800},locale='ru-RU',service_workers='block'); pg=ctx.new_page()
    pg.goto(B); pg.wait_for_selector('.auth'); pg.click('.mode-card[data-mode=studio]')
    pg.fill('.auth input >> nth=0','Админ'); pg.fill('.auth input >> nth=1','1234'); pg.fill('.auth input >> nth=2','1234')
    pg.select_option('.auth select','Город, в котором вы родились?'); pg.fill('.auth input[aria-label="Ответ на контрольный вопрос"]','Астана')
    pg.click('.auth button.btn >> nth=-1'); pg.wait_for_selector('.tabbar')
    meta=lambda: pg.evaluate("document.querySelector('meta[name=viewport]').content")
    fixed=meta(); ok('исходно масштаб зафиксирован', 'maximum-scale=1' in fixed)
    for w,h,name in [(844,390,'альбомная'),(390,844,'книжная'),(1112,834,'iPad альбомная'),(834,1112,'iPad книжная')]:
        pg.set_viewport_size({'width':w,'height':h}); pg.wait_for_timeout(120)
        mid=meta(); ok(name+': на время поворота фиксация снята', 'maximum-scale' not in mid)
        pg.wait_for_timeout(500)
        ok(name+': фиксация возвращена', meta()==fixed)
        ok(name+': нет горизонтальной прокрутки', pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"))
        ok(name+': нижнее меню в пределах экрана', pg.evaluate("(()=>{const r=document.querySelector('.tabbar').getBoundingClientRect();return r.left>=0&&r.right<=window.innerWidth+1})()"))
    pg.evaluate("window.dispatchEvent(new Event('orientationchange'))"); pg.wait_for_timeout(120)
    ok('событие orientationchange снимает фиксацию', 'maximum-scale' not in meta()); pg.wait_for_timeout(500); ok('и возвращает', meta()==fixed)
    print('итог: ошибок', bad); b.close()
sys.exit(1 if bad else 0)
