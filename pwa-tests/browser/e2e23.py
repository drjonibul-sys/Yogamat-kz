# 2.2.4: «Визиты» в альбомной ориентации телефона — все столбцы таблицы видны, рабочая область на всю ширину
from playwright.sync_api import sync_playwright
import sys
B='http://localhost:8765/'; bad=0
def ok(n,c):
    global bad; print(('OK   ' if c else 'FAIL ')+n); bad+= (not c)
JS="""(()=>{const w=document.querySelector('.att-wrap').getBoundingClientRect();const cells=[...document.querySelectorAll('.att-table tr:first-child th')];
return {vis:cells.filter(c=>{const r=c.getBoundingClientRect();return r.left>=w.left-1&&r.right<=w.right+1}).length,cols:cells.length,page:document.querySelector('.page').getBoundingClientRect().width,win:innerWidth,over:document.documentElement.scrollWidth>innerWidth+1}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},locale='ru-RU',service_workers='block'); pg=ctx.new_page()
    pg.goto(B); pg.wait_for_selector('.auth'); pg.click('.mode-card[data-mode=studio]')
    pg.fill('.auth input >> nth=0','Админ'); pg.fill('.auth input >> nth=1','1234'); pg.fill('.auth input >> nth=2','1234')
    pg.select_option('.auth select','Город, в котором вы родились?'); pg.fill('.auth input[aria-label="Ответ на контрольный вопрос"]','Астана')
    pg.click('.auth button.btn >> nth=-1'); pg.wait_for_selector('.tabbar')
    pg.evaluate("App.store.addQuickSale({name:'Айгуль',phone:'',tariffName:'8',purchaseDate:'2026-11-01',expiryDate:'2027-12-30',visitsTotal:8,price:28000,paid:true,paidDate:'2026-11-01'})")
    pg.goto(B+'#/visits'); pg.wait_for_selector('.att-table')
    r=pg.evaluate(JS); ok('книжная: часть столбцов скрыта (%d из %d)'%(r['vis'],r['cols']), r['vis']<r['cols'])
    pg.set_viewport_size({'width':844,'height':390}); pg.wait_for_timeout(600); r=pg.evaluate(JS)
    ok('альбомная: все столбцы видны (%d из %d)'%(r['vis'],r['cols']), r['vis']==r['cols'])
    ok('альбомная: страница на всю ширину', abs(r['page']-r['win'])<2); ok('альбомная: нет прокрутки страницы вширь', not r['over'])
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(600); r=pg.evaluate(JS)
    ok('назад в книжную: столбцы снова скрыты', r['vis']<r['cols'])
    print('итог: ошибок', bad); b.close()
sys.exit(1 if bad else 0)
