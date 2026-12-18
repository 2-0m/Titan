import re
import subprocess
import time
import xml.etree.ElementTree as ET

def adb(*args):
    return subprocess.check_output(['adb', 'shell', *args], text=True, timeout=25)

def screen(label, tap=True):
    for attempt in range(5):
        time.sleep(.6)
        try:
            xml=adb('uiautomator', 'dump', '/dev/tty')
            tree=ET.fromstring(xml[xml.index('<?xml'):xml.index('</hierarchy>')+12])
        except (ValueError,ET.ParseError,subprocess.CalledProcessError):
            continue
        for node in tree.iter('node'):
            if label in (node.get('text'),node.get('content-desc')):
                print('Found',label,flush=True)
                if tap:
                    a,b,c,d=map(int,re.findall(r'\d+',node.get('bounds')))
                    adb('input','tap',str((a+c)//2),str((b+d)//2))
                return
    if 'tree' in locals():
        print([node.get('text') for node in tree.iter('node') if node.get('text')])
    raise RuntimeError('Missing UI: '+label)

screen('متابعة')
screen('المتابعة كضيف')
screen('التحاضير')
screen('إضافة تحضير')
adb('input','text','Review')
screen('حفظ')
screen('Review')
screen('المكتبة')
screen('فتح ملف PDF',False)
screen('الجداول')
screen('أسبوعك الدراسي',False)
screen('الرئيسية')
screen('المساعد الذكي')
screen('المساعد غير متصل',False)
screen('التبليغات')
screen('التبليغات غير متاحة للضيف',False)
screen('الحساب')
screen('English')
screen('Dark mode')
screen('Light mode',False)
screen('Tasks')
screen('Review',False)
screen('Account')
screen('Leave guest mode')
screen('Sign in',False)
print('Offline guest smoke passed')
