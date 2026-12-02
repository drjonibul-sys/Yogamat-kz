# 2.3.0: «Написать нам» — почта через сервис форм (подмена), WhatsApp-ссылка, номер и почта не показываются
from playwright.sync_api import sync_playwright
import sys, json
B='http://localhost:8765/'; bad=0
def ok(n,c):
    global bad; print(('OK   ' if c else 'FAIL ')+n); bad+= (not c)
sent=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},locale='ru-RU',service_workers='block'); pg=ctx.new_page()
    def route(r):
        sent.append(json.loads(r.request.post_data)); r.fulfill(status=200,content_type='application/json',body='{"success":true}')
    pg.route('https://api.web3forms.com/submit',route)
    pg.goto(B); pg.wait_for_selector('.auth'); pg.click('.mode-card[data-mode=studio]')
    pg.fill('.auth input >> nth=0','Админ'); pg.fill('.auth input >> nth=1','1234'); pg.fill('.auth input >> nth=2','1234')
    pg.select_option('.auth select','Город, в котором вы родились?'); pg.fill('.auth input[aria-label="Ответ на контрольный вопрос"]','Астана')
    pg.click('.auth button.btn >> nth=-1'); pg.wait_for_selector('.tabbar')
    pg.evaluate("App.FEEDBACK.formKey='test-key'")
    pg.wait_for_selector('#home-feedback'); ok('кнопка на главном экране рядом с «?»', pg.evaluate("(()=>{const f=document.getElementById('home-feedback'),q=document.querySelector('.help-btn');return f.nextElementSibling===q})()"))
    pg.click('#home-feedback'); pg.wait_for_selector('.overlay'); ok('с главного экрана открывается окно', 'Написать нам' in pg.inner_text('.overlay')); pg.keyboard.press('Escape'); pg.evaluate("document.querySelectorAll('.overlay .close, .overlay [aria-label=Закрыть]').forEach(b=>b.click())"); pg.wait_for_timeout(400)
    pg.goto(B+'#/settings'); pg.wait_for_selector('#feedback-btn'); ok('кнопка «Написать нам» в настройках','Написать нам' in pg.inner_text('#feedback-btn'))
    pg.click('#feedback-btn'); pg.wait_for_selector('.overlay')
    pg.click('.overlay .btn >> text=Отправить'); ok('без данных — ошибка', pg.locator('.overlay .err').count()==1)
    txt=pg.inner_text('.overlay'); ok('номер WhatsApp и почта не показаны', '7013247664' not in txt.replace(' ','') and 'gmail' not in txt)
    pg.evaluate("(()=>{const i=document.querySelector('.overlay input[type=tel]');i.value='+7 701 234 56 78';i.dispatchEvent(new Event('input'))})()"); pg.fill('.overlay textarea','Здравствуйте! Тест'); pg.click('.overlay .btn >> text=Отправить'); pg.wait_for_selector('text=Открыть WhatsApp')
    ok('запрос ушёл в сервис форм', len(sent)==1)
    d=sent[0] if sent else {}
    ok('тема «Приложение Yoga_matkz»', d.get('subject')=='Приложение Yoga_matkz')
    ok('в тексте телефон, ник студии и сообщение', '+7 701 234 56 78' in d.get('message','') and 'Студия yoga_matkz' in d.get('message','') and 'Здравствуйте' in d.get('message',''))
    ok('адрес почты не в запросе', 'gmail' not in json.dumps(d))
    href=pg.get_attribute('.overlay a.btn','href'); ok('WhatsApp-ссылка на номер студии с текстом', href.startswith('https://wa.me/77013247664?text=') and 'Yoga_matkz' in __import__('urllib.parse').parse.unquote(href))
    txt=pg.inner_text('.overlay'); ok('после отправки номер и почта не показаны', '7013247664' not in txt.replace(' ','') and 'gmail' not in txt)
    ok('телефон запомнен', pg.evaluate("App.prefs.feedbackPhone")=='+7 701 234 56 78')
    print('итог: ошибок', bad); b.close()
sys.exit(1 if bad else 0)
