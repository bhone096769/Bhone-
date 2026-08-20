import asyncio
import re
from telethon import TelegramClient, events

# Telegram API အချက်အလက်များ
api_id = 21727780
api_hash = '85fe5e78393e1503c2fa36b4dbcb3335'

client = TelegramClient('user_session', api_id, api_hash)

# စာရင်း မှတ်သားရန် Array နှင့် နံပါတ်စဉ်
user_list = []
account_count = 0

# ပို့ပေးရမည့် TG Username
FORWARD_TARGET = '@Maungponghu1'

@client.on(events.NewMessage)
async def handle_new_message(event):
    global account_count

    text = event.raw_text

    # Phone နှင့် Name ကို စစ်ဆေးရှာဖွေခြင်း
    phone_match = re.search(r'(?:Phone|နံပါတ်|ဖုန်း)\s*[:=-]?\s*(\+?\d[\d\s-]{7,})', text, re.IGNORECASE)
    name_match = re.search(r'(?:Name|အမည်|နာမည်)\s*[:=-]?\s*([^\n]+)', text, re.IGNORECASE)

    if phone_match and name_match:
        account_count += 1
        current_id = account_count
        
        phone = phone_match.group(1).strip()
        name = name_match.group(1).strip()

        # စာပို့လာသူ၏ TG Username ကို ရယူခြင်း
        sender = await event.get_sender()
        user_username = f"@{sender.username}" if sender and sender.username else "Username မရှိပါ"

        # စာရင်းထဲသို့ ထည့်သွင်းခြင်း
        user_data = {
            'id': current_id,
            'name': name,
            'phone': phone,
            'username': user_username
        }
        user_list.append(user_data)

        # ၁။ စာရင်းသွင်းသူထံ အကြောင်းပြန်ခြင်း
        response = f"✅ အကောင့်နံပါတ်စဉ် ({current_id}) မှတ်သားပြီးပါပြီ။\nName: {name}\nPhone: {phone}"
        await event.reply(response)

        # ၂။ @Maungponghu1 ထံသို့ ဖောက်သည်၏ Username အချက်အလက်ကို ပို့ပေးခြင်း
        forward_msg = f"📩 **ဖောက်သည် သတင်းအချက်အလက် (No. {current_id})**\n" \
                      f"Username: {user_username}\n" \
                      f"Name: {name}\n" \
                      f"Phone: {phone}"
        
        try:
            await client.send_message(FORWARD_TARGET, forward_msg)
        except Exception as e:
            pass

        # ၃။ နောက်တစ်ကောင့် မမှတ်မီ ၁၅ စက္ကန့် စောင့်ဆိုင်းခြင်း
        await asyncio.sleep(15)

    # စာရင်း ပြန်ကြည့်ရန် Command (/list)
    elif text == '/list':
        if not user_list:
            await event.reply("လက်ရှိ မှတ်သားထားသော စာရင်းမရှိသေးပါ။")
            return

        msg = "📋 **မှတ်သားထားသော စာရင်းများ**\n\n"
        for item in user_list:
            msg += f"{item['id']}။ Name: {item['name']} | Phone: {item['phone']} | Username: {item['username']}\n"
        
        await event.reply(msg)

client.start()
client.run_until_disconnected()
