# Mapokezi: two languages (SW / EN), transfers in (wanaohamia) and the PDF reports, in a real browser against a stand-in Supabase.
# Run from the repo root:  python3 tests/mapokezi_test.py   (needs Playwright, and SUPABASE_JS = supabase-js 2.45.4's UMD file)
import json, os, time, uuid, threading, functools, http.server, urllib.parse as up
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SBJS = os.environ['SUPABASE_JS']
SUPA = 'https://fdfezzqqzdqoxbkweffo.supabase.co'; HK = 'sb-fdfezzqqzdqoxbkweffo-auth-token'; SCH = 'sch-1'
SEL = [{'k': 'PS02041950008', 'x': 'PS0204195-0008', 's': 'F', 'sc': 'BRAGGIN PRIMARY SCHOOL', 'hm': 'UBUNGO MC'},
       {'k': 'PS02041950009', 'x': 'PS0204195-0009', 's': 'M', 'sc': 'BRAGGIN PRIMARY SCHOOL', 'hm': 'UBUNGO MC'}]
G = {'fn': 'JOHN', 'ln': 'MSUYA', 'rel': 'FATHER', 'phone': '0716643637'}
STU = {'PS02041950008': {'key': 'PS02041950008', 'exam': 'PS0204195-0008', 'fn': 'ASHA', 'mn': 'JUMA', 'ln': 'MSUYA', 'sex': 'F', 'dob': '2013-02-02', 'reg': '2027-01-11', 'sc': 'BRAGGIN PRIMARY SCHOOL', 'g': G, 'createdAt': '2027-01-11T08:00:00Z'},
       'PS02041950777': {'key': 'PS02041950777', 'exam': 'PS0204195-0777', 'fn': 'BARAKA', 'mn': 'ALLY', 'ln': 'MOSHI', 'sex': 'M', 'dob': '2012-05-05', 'reg': '2027-01-12', 'sc': 'MBEZI PRIMARY', 'outside': True, 'g': G, 'createdAt': '2027-01-12T08:00:00Z'}}
SAVED = []

def handler(route, req):
    u = up.urlparse(req.url); p = u.path; t = p.replace('/rest/v1/', '')
    H = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*', 'access-control-expose-headers': '*'}
    J = lambda o, st=200: route.fulfill(status=st, content_type='application/json', body=json.dumps(o), headers=H)
    if req.method == 'OPTIONS': return route.fulfill(status=200, headers=H)
    if t == 'members' and req.method == 'GET':
        q = up.parse_qs(u.query)
        if 'schools' in q.get('select', [''])[0]: return J([{'school_id': SCH, 'role': 'admin', 'active': True, 'full_name': 'Reuben', 'schools': {'name': 'Kinzudi Secondary School'}}])
        return J([{'user_id': 'u1', 'full_name': 'Reuben', 'email': 'r@k.test', 'role': 'admin', 'active': True}])
    if t == 'schools': return J({'join_code': '64813792'})
    if t == 'f1_selection': return J(SEL)
    if t == 'f1_students':
        if req.method == 'GET': return J([{'k': k, 'data': v} for k, v in STU.items()])
        if req.method == 'POST':
            row = json.loads(req.post_data); row = row[0] if isinstance(row, list) else row
            SAVED.append(row); STU[row['k']] = row['data']; return route.fulfill(status=201, headers=H, body='')
        if req.method == 'DELETE': return route.fulfill(status=204, headers=H, body='')
    return J([])

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % httpd.server_address[1]
fails = 0; n = 0
def ok(c, m):
    global fails, n; n += 1
    if not c: fails += 1; print('FAIL', m)

with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={'width': 1280, 'height': 900})
    c.route(SUPA + '/**', handler)
    c.route('**/supabase-js@2.45.4/**', lambda r: r.fulfill(path=SBJS, content_type='application/javascript'))
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script('window.print = () => { window.__printed = (window.__printed || 0) + 1 }')
    pg.goto(BASE + '/missing.txt')
    pg.evaluate('([k, v]) => localStorage.setItem(k, v)', [HK, json.dumps({'access_token': 'acc-' + uuid.uuid4().hex, 'refresh_token': 'r', 'token_type': 'bearer', 'expires_in': 3600,
        'expires_at': int(time.time()) + 3600, 'user': {'id': 'u1', 'email': 'r@k.test', 'aud': 'authenticated'}})])
    pg.goto(BASE + '/', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    ok('Mapokezi ya wanafunzi' in pg.inner_text('main'), 'opens in Kiswahili')
    # --- language ---
    pg.click('.top [data-lang="en"]'); pg.wait_for_timeout(400)
    txt = pg.inner_text('body')
    ok('Student admission' in txt and 'Selected' in txt and 'Transfers in' in txt and 'Mapokezi ya wanafunzi' not in txt, 'English: headings and menu')
    ok(pg.get_attribute('#q', 'aria-label') == 'Exam number' and pg.evaluate('document.documentElement.lang') == 'en', 'English: labels and page language')
    ok('Boys 0 · Girls 0' in txt or 'Boys' in pg.inner_text('#cMF'), 'English: counts read in English')
    pg.fill('#q', 'PS0204195-0009'); pg.click('#findF button'); pg.wait_for_timeout(300)
    ok('On the selection list' in pg.inner_text('#res') and 'Receive and register' in pg.inner_text('#res'), 'English: lookup result')
    pg.click('#res [data-go]'); pg.wait_for_timeout(300)
    ok('Register a new student' in pg.inner_text('#sheet') and 'Basic details' in pg.inner_text('#steps') and 'First name' in pg.inner_text('#sheet'), 'English: the registration form')
    pg.click('#nx'); pg.wait_for_timeout(200)
    ok("Fill in all three of the student's names." in pg.inner_text('#err'), 'English: form checks')
    pg.click('#shX')
    ok(pg.evaluate("[...document.querySelectorAll('#grel option')].map(o => o.textContent).includes('Father')") and pg.evaluate("document.querySelector('#orpT option').value") == 'Baba', 'English: choices translated, saved values unchanged')
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    ok('Student admission' in pg.inner_text('main'), 'the chosen language is remembered')
    pg.click('.top [data-lang="sw"]'); pg.wait_for_timeout(400)
    ok('Mapokezi ya wanafunzi' in pg.inner_text('main') and 'Wanaohamia' in pg.inner_text('.side') and 'Student admission' not in pg.inner_text('body'), 'back to Kiswahili')
    # --- PDF of all received students, with girls and boys ---
    pg.evaluate('location.hash = "#waliosajiliwa"'); pg.wait_for_timeout(300)
    pg.click('#pdfReg'); pg.wait_for_timeout(300)
    pa = pg.evaluate('document.querySelector("#printArea").textContent.replace(/\\s+/g, " ")')
    ok(pg.evaluate('window.__printed') == 1 and 'ORODHA YA WANAFUNZI WALIOPOKELEWA KIDATO CHA KWANZA' in pa and 'KINZUDI SECONDARY SCHOOL' in pa, 'received-students PDF opens')
    ok('ASHA JUMA MSUYA' in pa and 'BARAKA ALLY MOSHI' in pa and 'Waliopokelewa 2 · Wavulana 1 · Wasichana 1 · Waliochaguliwa 2' in pa, 'every received student, with the girls/boys count')
    rows = pg.evaluate('''(() => [...document.querySelectorAll("#printArea table.sum tr")].map(r => [...r.cells].map(c => c.textContent.trim()).join("|")))()''')
    ok(rows[1:] == ['Kwenye orodha ya TAMISEMI|0|1|1', 'Nje ya orodha|1|0|1', 'Jumla|1|1|2'], 'summary: on the list / not on it, boys / girls / total (%s)' % rows)
    # --- transfers in ---
    pg.evaluate('location.hash = "#wanaohamia"'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#v-wanaohamia') and 'Hakuna mwanafunzi aliyehamia bado.' in pg.inner_text('#v-wanaohamia'), 'transfers section is there, empty at first')
    pg.click('#trNew'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#tform') and pg.is_visible('#tsc') and 'Sajili mwanafunzi anayehamia' in pg.inner_text('#shT'), 'the form asks for form and previous school')
    pg.click('#nx'); pg.wait_for_timeout(200)
    ok('Chagua kidato anachojiunga.' in pg.inner_text('#err'), 'form joining is required')
    vals = {'#tsc': 'mbezi secondary school', '#tarea': 'Kinondoni MC - Dar es Salaam', '#tlet': 'AB.123/456/01', '#trsn': 'Mzazi amehamishwa kazi',
            '#fn': 'neema', '#mn': 'peter', '#ln': 'mushi', '#dob': '2011-03-04', '#wt': '42', '#ht': '150'}
    pg.select_option('#tform', '3')
    for k, v in vals.items(): pg.fill(k, v)
    pg.select_option('#sex', 'F'); pg.click('#nx'); pg.click('#nx')
    pg.fill('#ward', 'Goba - Ubungo MC - Dar es Salaam'); pg.fill('#dist', '3'); pg.click('#nx')
    pg.fill('#gfn', 'peter'); pg.fill('#gln', 'mushi'); pg.select_option('#grel', 'FATHER'); pg.fill('#gph', '0755 123456')
    pg.click('#sv'); pg.wait_for_timeout(800)
    row = SAVED[-1]['data'] if SAVED else {}
    ok(row.get('transfer') is True and row.get('form') == 3 and row.get('sc') == 'MBEZI SECONDARY SCHOOL' and row.get('letter') == 'AB.123/456/01' and row.get('fn') == 'NEEMA' and SAVED[-1]['k'].startswith('TR'), 'transfer saved with its form, school and letter (%s)' % {k: row.get(k) for k in ('transfer', 'form', 'sc', 'letter')})
    t = pg.inner_text('#v-wanaohamia')
    ok('NEEMA PETER MUSHI' in t and 'Kidato cha 3' in t and 'MBEZI SECONDARY SCHOOL' in t, 'transfer shows in the list')
    ok(pg.inner_text('#nTr') == '1' and 'NEEMA' not in pg.inner_text('#rb'), 'counted under transfers, not in Form One received')
    pg.select_option('#tk', '2'); pg.wait_for_timeout(200)
    ok('NEEMA' not in pg.inner_text('#tb'), 'form filter')
    pg.select_option('#tk', '')
    pg.click('#pdfTr'); pg.wait_for_timeout(300)
    pa = pg.evaluate('document.querySelector("#printArea").textContent.replace(/\\s+/g, " ")')
    ok('ORODHA YA WANAFUNZI WANAOHAMIA KUTOKA SHULE NYINGINE' in pa and 'NEEMA PETER MUSHI' in pa and 'AB.123/456/01' in pa and 'Wanaohamia 1 · Wavulana 0 · Wasichana 1' in pa and 'Kidato cha 3' in pa, 'transfers PDF with form and girls/boys')
    pg.click('.top [data-lang="en"]'); pg.wait_for_timeout(300); pg.click('#pdfTr'); pg.wait_for_timeout(300)
    pa = pg.evaluate('document.querySelector("#printArea").textContent.replace(/\\s+/g, " ")')
    ok('STUDENTS TRANSFERRED IN FROM OTHER SCHOOLS' in pa and 'Transfers in 1 · Boys 0 · Girls 1' in pa, 'the PDF follows the chosen language')
    pg.set_viewport_size({'width': 380, 'height': 800}); pg.wait_for_timeout(300)
    ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1') and pg.is_visible('.bot a[href="#wanaohamia"]'), 'phone: fits the screen; Transfers in the bottom menu')
    pg.screenshot(path='/tmp/mapokezi-phone.png')
    ok(not errs, 'no page errors: %s' % errs)
    b.close()
httpd.shutdown()
print(('%d OF %d CHECKS FAILED' % (fails, n)) if fails else 'ALL %d CHECKS PASSED' % n)
