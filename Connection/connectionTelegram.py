import telebot
from telethon.sync import TelegramClient
from telethon.tl.types import InputPeerUser, InputPeerChannel
from telethon import TelegramClient, sync, events
import time
import random
  
# get your api_id, api_hash, token
# from telegram as described above
api_id = '22389490'
api_hash = 'ea8260626d4a343f942137409359bf6d'
token = '7642402967:AAF25SmJrsvSHiDGg5D-wEohMAT1BJTnb6k'
 
# your phone number
phone = '+593994143430'
  
# creating a telegram session and assigning
# it to a variable client
client = TelegramClient('session', api_id, api_hash)
  
# connecting and building the session
client.connect()
 
# in case of script ran first time it will
# ask either to input token or otp sent to
# number or sent or your telegram id 
if not client.is_user_authorized():  
    client.send_code_request(phone)
    # signing in the client
    client.sign_in(phone, input('Enter the code: '))
  
while True: 
    try:
        message = str(random.randint(100000,999999))
        # receiver user_id and access_hash, use
        # my user_id and access_hash for reference
        user = client.get_entity('Dlsrage_bot')  # Ej: 'OpenAI'
        receiver = InputPeerUser(user_id=user.id, access_hash=user.access_hash)
        # sending message using telegram client
        client.send_message(receiver, message, parse_mode='html')
        time.sleep(5)
    except Exception as e:
        
        # there may be many error coming in while like peer
        # error, wrong access_hash, flood_error, etc
        print(e);
        break
 
# disconnecting the telegram session 
client.disconnect()