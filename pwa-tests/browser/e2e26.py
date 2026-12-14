# 2.5.0: выгрузка посещений по дням — неделя / месяц / свой интервал, CSV и PDF (A4 альбомный)
from playwright.sync_api import sync_playwright
import sys, re
B='http://localhost:8765/'; bad=0
def ok(n,c):
    global bad; print(('OK   ' if c else 'FAIL ')+n); bad+= (not c)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},locale='ru-RU',service_workers='block',accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(B); pg.wait_for_selector('.auth'); pg.click('.mode-card[data-mode=studio]')
    pg.fill('.auth input >> nth=0','Админ'); pg.fill('.auth input >> nth=1','1234'); pg.fill('.auth input >> nth=2','1234')
    pg.select_option('.auth select','Город, в котором вы родились?'); pg.fill('.auth input[aria-label="Ответ на контрольный вопрос"]','Астана')
    pg.click('.auth button.btn >> nth=-1'); pg.wait_for_selector('.tabbar')
    pg.evaluate("""(()=>{const s=App.store,t=App.today();const c=s.addQuickSale({name:'Айгуль',phone:'+7 701',tariffName:'8 занятий',purchaseDate:t,expiryDate:Studio.RU.addDays(30,t),visitsTotal:8,price:28000,paid:true,paidDate:t});
      const d=s.addQuickSale({name:'Бота',phone:'+7 702',tariffName:'8 занятий',purchaseDate:t,expiryDate:Studio.RU.addDays(30,t),visitsTotal:8,price:28000,paid:true,paidDate:t});
      s.markVisit(c.id,t); s.markVisit(d.id,t);})()""")
    pg.goto(B+'#/visits'); pg.wait_for_selector('#visits-export'); ok('кнопка выгрузки на экране «Визиты»', pg.locator('#visits-export').count()==1)
    pg.click('#visits-export'); pg.wait_for_selector('.overlay')
    txt=pg.inner_text('.overlay'); ok('окно: Неделя / Месяц / Свой интервал', all(x in txt for x in ['Неделя','Месяц','Свой интервал']))
    ok('неделя: 7 дней, 2 посещения, 2 клиента', '7 дней' in txt and 'Посещений: 2' in txt and 'Клиентов: 2' in txt)
    pg.click('.overlay .chip >> text=Месяц'); txt=pg.inner_text('.overlay'); ok('месяц: посещения те же', 'Посещений: 2' in txt)
    pg.click('.overlay .chip >> text=Свой интервал'); pg.wait_for_selector('.overlay input[type=date]')
    pg.evaluate("(()=>{const i=document.querySelectorAll('.overlay input[type=date]')[0];i.value='2020-01-01';i.dispatchEvent(new Event('change'))})()")
    txt=pg.inner_text('.overlay'); ok('длинный интервал: предупреждение, кнопки отключены', 'не больше 62' in txt and pg.is_disabled('#va-pdf') and pg.is_disabled('#va-csv'))
    pg.evaluate("(()=>{const i=document.querySelectorAll('.overlay input[type=date]')[0];i.value=Studio.RU.addDays(-3,App.today());i.dispatchEvent(new Event('change'))})()")
    txt=pg.inner_text('.overlay'); ok('свой интервал 4 дня', '4 дня' in txt and 'Посещений: 2' in txt)
    with pg.expect_download() as dl: pg.click('#va-csv')
    f=dl.value; ok('имя CSV', f.suggested_filename.startswith('poseshcheniya-') and f.suggested_filename.endswith('.csv'))
    data=open(f.path(),encoding='utf-8-sig').read(); ok('CSV: клиенты, дни, итоги', 'Айгуль' in data and 'Бота' in data and 'Всего за день' in data and 'Клиент;' in data and 'Посещений;Пропусков;Переносов' in data)
    pg.click('#va-pdf'); pg.wait_for_selector('.overlay >> text=PDF готов',timeout=20000); ok('PDF готов, A4 альбомный', pg.locator('.overlay >> text=A4 альбомный').count()>=1)
    href=pg.get_attribute('.overlay a.btn >> text=Открыть для просмотра','href'); raw=pg.evaluate("async h=>{const r=await fetch(h);const b=new Uint8Array(await r.arrayBuffer());let s='';for(let i=0;i<b.length;i++)s+=String.fromCharCode(b[i]);return s}",href)
    mb=re.search(r'/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]',raw); ok('размер страницы 842×595 (альбомная)', bool(mb) and abs(float(mb.group(1))-841.89)<1 and abs(float(mb.group(2))-595.28)<1)
    pg.keyboard.press('Escape'); pg.evaluate("document.querySelectorAll('.overlay').forEach(o=>o.remove())")
    pg.goto(B+'#/settings'); pg.wait_for_selector('#settings-attendance'); pg.click('#settings-attendance'); pg.wait_for_selector('.overlay'); ok('из настроек открывается то же окно', 'Посещения по дням' in pg.inner_text('.overlay'))
    ok('ошибок JS нет', not errs)
    print('итог: ошибок', bad); b.close()
sys.exit(1 if bad else 0)
