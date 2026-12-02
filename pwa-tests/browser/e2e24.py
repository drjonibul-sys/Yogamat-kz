# 2.2.6/2.2.7: закреплённая шапка без подложки в покое; при прокрутке подложка и размытие только по размеру названия
from playwright.sync_api import sync_playwright
import sys
B='http://localhost:8765/'; bad=0
def ok(n,c):
    global bad; print(('OK   ' if c else 'FAIL ')+n); bad+= (not c)
bg=lambda pg: pg.evaluate("getComputedStyle(document.querySelector('.head.sticky h1')).backgroundColor")
hb=lambda pg: pg.evaluate("getComputedStyle(document.querySelector('.head.sticky')).backgroundColor")
wid=lambda pg: pg.evaluate("(()=>{const h=document.querySelector('.head.sticky'),t=h.querySelector('h1');return [t.getBoundingClientRect().width,h.getBoundingClientRect().width,getComputedStyle(t).backdropFilter]})()")
with sync_playwright() as p:
    b=p.chromium.launch()
    for th in ['light','dark']:
        ctx=b.new_context(viewport={'width':390,'height':700},locale='ru-RU',service_workers='block',color_scheme=th); pg=ctx.new_page()
        pg.goto(B); pg.wait_for_selector('.auth'); pg.click('.mode-card[data-mode=studio]')
        pg.fill('.auth input >> nth=0','Админ'); pg.fill('.auth input >> nth=1','1234'); pg.fill('.auth input >> nth=2','1234')
        pg.select_option('.auth select','Город, в котором вы родились?'); pg.fill('.auth input[aria-label="Ответ на контрольный вопрос"]','Астана')
        pg.click('.auth button.btn >> nth=-1'); pg.wait_for_selector('.tabbar')
        pg.evaluate("for(let i=0;i<40;i++)App.store.addQuickSale({name:'Клиент '+i,phone:'',tariffName:'8',purchaseDate:'2026-11-01',expiryDate:'2027-12-30',visitsTotal:8,price:28000,paid:true,paidDate:'2026-11-01'})")
        for tab in ['clients','visits','classes']:
            pg.goto(B+'#/'+tab); pg.wait_for_selector('.head.sticky'); pg.wait_for_timeout(300)
            ok(th+' '+tab+': в покое подложки нет', bg(pg) in ('rgba(0, 0, 0, 0)','transparent'))
        pg.goto(B+'#/clients'); pg.wait_for_selector('.head.sticky'); pg.wait_for_timeout(500); pg.evaluate("document.getElementById('main').scrollTop=300"); pg.wait_for_timeout(400)
        ok(th+': при прокрутке фон есть у названия', bg(pg) not in ('rgba(0, 0, 0, 0)','transparent'))
        ok(th+': шапка целиком без фона', hb(pg) in ('rgba(0, 0, 0, 0)','transparent'))
        w=wid(pg); ok(th+': подложка по размеру названия (%d из %d px), размытие %s'%(w[0],w[1],w[2]), w[0]<w[1]*0.6 and 'blur' in w[2])
        pg.screenshot(path='/tmp/claude-0/-home-claude/b85a0a26-329e-59df-904a-1b6790dbfaae/scratchpad/stuck-%s.png'%th)
        pg.evaluate("document.getElementById('main').scrollTop=0"); pg.wait_for_timeout(400)
        ok(th+': вверху снова без подложки', bg(pg) in ('rgba(0, 0, 0, 0)','transparent')); ctx.close()
    print('итог: ошибок', bad); b.close()
sys.exit(1 if bad else 0)
