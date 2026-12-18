import re
import subprocess
import time
import xml.etree.ElementTree as ET

def adb(*args):
    return subprocess.check_output(['adb', 'shell', *args], text=True, timeout=25)

def screen(label, tap=True, checked=None):
    for attempt in range(5):
        time.sleep(.6)
        try:
            adb('uiautomator', 'dump', '/data/local/tmp/cste.xml')
            xml=adb('cat','/data/local/tmp/cste.xml')
            tree=ET.fromstring(xml.strip())
        except (ValueError,ET.ParseError,subprocess.CalledProcessError) as e:
            print(str(e)[:140])
            continue
        for node in tree.iter('node'):
            if label.casefold() in (node.get('text','').casefold(),node.get('content-desc','').casefold()):
                if checked is not None and node.get('checked') != checked:
                    continue
                print('Found',label,flush=True)
                if tap:
                    a,b,c,d=map(int,re.findall(r'\d+',node.get('bounds')))
                    adb('input','tap',str((a+c)//2),str((b+d)//2))
                return
        if attempt==2:
            adb('input','swipe','540','1300','540','450','400')
    if 'tree' in locals():
        print('visible nodes', len(list(tree.iter('node'))))
    raise RuntimeError('Missing UI: '+label)

screen('متابعة')
screen('المتابعة كضيف')
screen('التحاضير')
screen('إضافة تحضير')
time.sleep(2.2)
adb('input','text','777')
screen('حفظ')
screen('777')
screen('المكتبة')
screen('فتح ملف PDF',False)
screen('الجداول')
screen('أسبوعك الدراسي',False)
screen('الرئيسية')
screen('المساعد الذكي')
screen('المساعد غير متصل',False)
screen('الرئيسية')
screen('التبليغات')
screen('التبليغات غير متاحة للضيف',False)
screen('الحساب')
screen('English')
screen('Dark mode')
screen('Light mode',False)
screen('Tasks')
screen('777',False,checked='true')
screen('Account')
screen('Leave guest mode')
screen('Sign in',False)
print('Offline guest smoke passed')

# Disposable loopback-only CI server. No credentials are baked into the APK.
import os
def type_field(label, value):
    screen(label)
    time.sleep(.8)
    for char in value:
        adb('input','text',char)
        time.sleep(.12)
    if 'mInputShown=true' in adb('dumpsys','input_method'):
        adb('input','keyevent','4')

screen('Department account')
type_field('HTTPS server URL','http://127.0.0.1:8000')
type_field('Account ID','operator')
type_field('Password',os.environ['CSTE_TEST_PASS'])
screen('Log in')
screen('Administration')
screen('Students and search',False)
screen('Structure and subjects',False)
screen('Audit log')
screen('Recent operations',False)
adb('input','keyevent','4')
time.sleep(.8)
adb('input','keyevent','4')
screen('Sign out')
screen('Log in',False)
print('Connected owner smoke passed')
