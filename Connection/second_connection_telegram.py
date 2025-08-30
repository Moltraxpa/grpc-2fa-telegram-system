import requests
import random
import time

TOKEN = "7642402967:AAF25SmJrsvSHiDGg5D-wEohMAT1BJTnb6k"
CHAT_ID = '5376237196'
# chat_id = response['result'][0]['message']['chat']['id']

while True: 
    code = random.randint(100000, 999999)

    message = f"""🔐 <b>Código de verificación</b>

Tu código de verificación es: <b>{code}</b>

⚠️ No compartas este código con nadie. Es válido por 15 segundos.
"""

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    }

    response = requests.post(url, data=payload)
    print("Código enviado:", code)

    time.sleep(5)