import sqlite3
import csv
import os

db_path = r'C:\Users\user\Fortis-way\db\fortisway.db'
desktop = r'C:\Users\user\Desktop'
vcf_path = os.path.join(desktop, 'TransLogistica_2026_Контакты_WhatsApp.vcf')
csv_path = os.path.join(desktop, 'TransLogistica_2026_Google_Contacts.csv')

contacts_data = [
    {
        'id': 429,
        'name': 'Данилюк Евгений',
        'company': 'KURS',
        'company_full': 'KURS (Сервис, международные перевозки и логистика)',
        'position': 'специалист по логистике',
        'phones': [('+375333031680', 'CELL'), ('+375162290777', 'WORK')],
        'email': 'e.daniliuk@sp-kurs.com',
        'note': 'Международные перевозки и логистика (Беларусь). WeChat QR на визитке. TransLogistica 2026'
    },
    {
        'id': 430,
        'name': 'Shukurkhon Abdusattarov',
        'company': 'SILKWAY CENTRAL ASIA',
        'company_full': 'SILKWAY CENTRAL ASIA',
        'position': 'Head of Logistics Department',
        'phones': [('+998935343620', 'CELL')],
        'email': 'sh.abdusattarov@silkway-ca.uz',
        'note': 'Международная логистика (Ташкент). TransLogistica 2026'
    },
    {
        'id': 431,
        'name': 'Aliaksandr Andryievich',
        'company': 'KURS',
        'company_full': 'KURS (Service, international transport and logistics)',
        'position': 'Head of freight forwarding department',
        'phones': [('+37533860600', 'CELL'), ('+375162252540', 'WORK')],
        'email': 'sp_kurs@mail.ru',
        'note': 'Международные перевозки и экспедирование (Беларусь). TransLogistica 2026'
    },
    {
        'id': 432,
        'name': 'Чёмова Вера Николаевна',
        'company': 'ALFARAIL',
        'company_full': 'ALFARAIL (ALFARAIL.RU)',
        'position': 'Руководитель направления',
        'phones': [('+79214463095', 'CELL'), ('+78123319093', 'WORK')],
        'email': 'ALFARAIL5@ALFARAIL.RU',
        'note': 'Ж/д и контейнерные перевозки (СПб, РФ). TransLogistica 2026'
    },
    {
        'id': 433,
        'name': 'Махсуд Ма Мин Махсад',
        'company': 'Евразийская Звезда (EAS)',
        'company_full': 'ООО «ЕВРАЗИЙСКАЯ ЗВЕЗДА» / EURASIAN STAR Co., Ltd',
        'position': 'Директор',
        'phones': [('+375293153088', 'CELL'), ('+8613899912002', 'WORK')],
        'email': '13899912002@163.com',
        'note': 'WhatsApp +375293153088, WeChat +8613899912002. Перевозки Китай - Беларусь / СНГ. TransLogistica 2026'
    },
    {
        'id': 434,
        'name': '赖亚洁 Laura',
        'company': 'Xinya Logistics (Yiwu)',
        'company_full': 'Yiwu Xinya International Freight Forwarding Co., Ltd.',
        'position': 'Freight Forwarder',
        'phones': [('+8613575968739', 'CELL')],
        'email': 'laura@xinyafreight.com',
        'note': 'WeChat / Phone: 13575968739. Иу, Китай. TransLogistica 2026'
    },
    {
        'id': 435,
        'name': 'Lyubov Mihailova',
        'company': 'SIGIS',
        'company_full': 'SIGIS',
        'position': 'Project Manager',
        'phones': [('+37129621303', 'CELL')],
        'email': 'sales@sigis.lv',
        'note': 'Международная логистика (Латвия). TransLogistica 2026'
    },
    {
        'id': 436,
        'name': 'Павлова Дарья (达莎)',
        'company': 'MAMMOTH TRANS',
        'company_full': 'MAMMOTH TRANS',
        'position': 'Менеджер по работе с клиентами',
        'phones': [('+8613134708249', 'CELL')],
        'email': 'dasha@mammoth-trans.com',
        'note': 'WhatsApp/WeChat: +8613134708249. Перевозки Китай - Россия/СНГ (Маньчжурия). TransLogistica 2026'
    },
    {
        'id': 437,
        'name': 'Cindy (李星)',
        'company': 'TRANSASIA TRANSPORT',
        'company_full': 'Chengdu Trans-Euro Transport International Logistics Co., Ltd.',
        'position': 'Business Manager',
        'phones': [('+8613540167709', 'CELL')],
        'email': 'cindy@transasia-transport.com',
        'note': 'WhatsApp/WeChat: +8613540167709. Мультимодал Китай-Европа-ЦА (Чэнду). TransLogistica 2026'
    },
    {
        'id': 438,
        'name': 'Sonny David',
        'company': 'CIS Connect Global Logistics',
        'company_full': 'CIS Connect Global Logistics Pvt. Ltd.',
        'position': 'Managing Director',
        'phones': [('+918879615082', 'CELL'), ('+919619642389', 'WORK')],
        'email': 'sonny@cisconnect.in',
        'note': 'Логистика Индия / СНГ. TransLogistica 2026'
    },
    {
        'id': 439,
        'name': 'Юлдуз Есеркепова (Yulduz)',
        'company': 'CIS GLOBAL LOGISTICS',
        'company_full': 'CIS GLOBAL LOGISTICS',
        'position': 'Operation Specialist',
        'phones': [('+971567112920', 'CELL'), ('+998955262920', 'WORK')],
        'email': 'ops.uzb@cis-shipping.com',
        'note': 'Дубай: +971567112920, Ташкент: +998955262920. TransLogistica 2026'
    },
    {
        'id': 440,
        'name': 'Аброрбек Азимбеков',
        'company': 'CIS GLOBAL SHIPPING',
        'company_full': 'CIS GLOBAL SHIPPING LOGISTICS',
        'position': 'CIS Countries Specialist',
        'phones': [('+998777064050', 'CELL')],
        'email': 'sales.uzb@cis-shipping.com',
        'note': 'Ташкент / СНГ. TransLogistica 2026'
    },
    {
        'id': 441,
        'name': 'Alexander Zubov',
        'company': 'NEGABARITIKA',
        'company_full': 'NEGABARITIKA',
        'position': 'Региональный менеджер',
        'phones': [('+77770301315', 'CELL')],
        'email': 'aleksandr.zubov@negabaritika.kz',
        'note': 'WhatsApp/WeChat/TG: +77770301315. Негабаритные перевозки Казахстан/СНГ. TransLogistica 2026'
    },
    {
        'id': 442,
        'name': 'Vladimir Klimovich',
        'company': 'NCTS / ULC Terminal',
        'company_full': 'NCTS / ULC Terminal (Грузия)',
        'position': 'Chief Marketing Officer',
        'phones': [('+995574022033', 'CELL'), ('+995577335521', 'WORK')],
        'email': 'v.klimovich@ncts.ge',
        'note': 'Таможенный терминал и транзит NCTS (Тбилиси, Грузия). TransLogistica 2026'
    },
    {
        'id': 443,
        'name': 'Георги Джанкарашвили',
        'company': 'NCTS / ULC Terminal',
        'company_full': 'NCTS / ULC Terminal (Грузия)',
        'position': 'Директор',
        'phones': [('+995597003113', 'CELL')],
        'email': 'G.jankarashvili@ULCterminal.ge',
        'note': 'Таможенный терминал и транзит NCTS (Грузия). TransLogistica 2026'
    },
    {
        'id': 444,
        'name': 'Whitney (朱惠如)',
        'company': 'CARGO 517 (SUYI)',
        'company_full': 'SUYI IMPORT & EXPORT (CARGO 517 / 穗意供应链)',
        'position': 'Jamoa menejeri / Team Manager',
        'phones': [('+8619057488517', 'CELL')],
        'email': 'cargo517@suyi-exp.com',
        'note': 'WhatsApp/WeChat/TG: +8619057488517. WeChat ID: SYCK517. Экспресс-карго Китай-Узбекистан. TransLogistica 2026'
    },
    {
        'id': 445,
        'name': 'Жданов Юрий Алексеевич',
        'company': 'AXELOT',
        'company_full': 'AXELOT (Решения для логистики)',
        'position': 'Руководитель отдела международных продаж',
        'phones': [('+79250462744', 'CELL'), ('+74959612609', 'WORK')],
        'email': 'y.zhdanov@axelot.ru',
        'note': 'WMS/TMS решения для логистики. Москва. TransLogistica 2026'
    },
    {
        'id': 446,
        'name': 'Olga Glusanina',
        'company': 'Quinto LOGISTICS',
        'company_full': 'Quinto LOGISTICS',
        'position': 'Head of Freight Forwarding',
        'phones': [('+37129630018', 'CELL')],
        'email': 'olga@quintologistics.com',
        'note': 'GSM: +37129630018, Skype: olga_alfaprim. Логистика и таможня (Рига, Латвия). TransLogistica 2026'
    },
    {
        'id': 447,
        'name': 'Бахтиёр Сафаров (Логистика)',
        'company': 'DUNYO',
        'company_full': 'DUNYO (Advanced Logistics Service)',
        'position': 'Руководитель отдела логистики',
        'phones': [('+992900007262', 'CELL'), ('+992446107070', 'WORK')],
        'email': 'info@dunyocargo.com',
        'note': 'WhatsApp: +992900007262. Таджикистан / СНГ. TransLogistica 2026'
    },
    {
        'id': 448,
        'name': 'Saidolimkhon Adkhamov',
        'company': 'OOO Sino Railway',
        'company_full': 'OOO Sino Railway',
        'position': 'Business Development Manager',
        'phones': [('+998956260888', 'CELL')],
        'email': 'sinorailway888@gmail.com',
        'note': 'Ж/д перевозки Китай - Узбекистан. Ташкент (Nest One). TransLogistica 2026'
    }
]

# Generate VCF 3.0
vcf_lines = []
for item in contacts_data:
    display_name = f"{item['name']} ({item['company']})"
    vcf_lines.append('BEGIN:VCARD')
    vcf_lines.append('VERSION:3.0')
    vcf_lines.append(f"FN;CHARSET=UTF-8:{display_name}")
    vcf_lines.append(f"N;CHARSET=UTF-8:;{display_name};;;")
    vcf_lines.append(f"ORG;CHARSET=UTF-8:{item['company_full']}")
    vcf_lines.append(f"TITLE;CHARSET=UTF-8:{item['position']}")
    for phone_num, ptype in item['phones']:
        vcf_lines.append(f"TEL;TYPE={ptype},VOICE:{phone_num}")
    if item['email']:
        vcf_lines.append(f"EMAIL;TYPE=WORK:{item['email']}")
    if item['note']:
        vcf_lines.append(f"NOTE;CHARSET=UTF-8:{item['note']}")
    vcf_lines.append('END:VCARD')

with open(vcf_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(vcf_lines) + '\n')

print(f"OK: VCF generated at {vcf_path} with {len(contacts_data)} contacts.")

# Generate Google Contacts CSV
csv_fields = [
    'Name', 'Given Name', 'Additional Name', 'Family Name', 'Yomi Name', 'Given Name Yomi', 
    'Additional Name Yomi', 'Family Name Yomi', 'Name Prefix', 'Name Suffix', 'Initials', 
    'Nickname', 'Short Name', 'Maiden Name', 'Birthday', 'Gender', 'Location', 
    'Billing Information', 'Directory Server', 'Mileage', 'Occupation', 'Hobby', 
    'Sensitivity', 'Priority', 'Subject', 'Notes', 'Language', 'Photo', 'Group Membership', 
    'E-mail 1 - Type', 'E-mail 1 - Value', 'Phone 1 - Type', 'Phone 1 - Value', 
    'Phone 2 - Type', 'Phone 2 - Value', 'Organization 1 - Type', 'Organization 1 - Name', 
    'Organization 1 - Title'
]

with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=csv_fields)
    writer.writeheader()
    for item in contacts_data:
        p1_val = item['phones'][0][0] if len(item['phones']) > 0 else ''
        p1_type = 'Mobile' if len(item['phones']) > 0 else ''
        p2_val = item['phones'][1][0] if len(item['phones']) > 1 else ''
        p2_type = 'Work' if len(item['phones']) > 1 else ''
        row_dict = {
            'Name': f"{item['name']} ({item['company']})",
            'Given Name': item['name'],
            'Notes': item['note'],
            'Group Membership': 'TransLogistica 2026 ::: * myContacts',
            'E-mail 1 - Type': 'Work',
            'E-mail 1 - Value': item['email'],
            'Phone 1 - Type': p1_type,
            'Phone 1 - Value': p1_val,
            'Phone 2 - Type': p2_type,
            'Phone 2 - Value': p2_val,
            'Organization 1 - Type': 'Work',
            'Organization 1 - Name': item['company_full'],
            'Organization 1 - Title': item['position']
        }
        writer.writerow(row_dict)

print(f"OK: CSV generated at {csv_path}")
