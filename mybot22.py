import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice

TOKEN = "991029828:owosjebnd"
ADMIN_CHAT_ID = 24252637  # آیدی عددی خودت
bot = telebot.TeleBot(TOKEN)

# دیتای محصولات تک فیلم
single_films = {}  # ساختار: {"نام محصول": قیمت}

# دستور /start
@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup()

    vip_button = InlineKeyboardButton("اشتراک VIP", callback_data="vip_menu")
    remove_ads_button = InlineKeyboardButton("حذف تبلیغات", callback_data="remove_ads")
    buy_single_film_button = InlineKeyboardButton("خرید تک فیلم", callback_data="buy_single_film")

    markup.add(vip_button)
    markup.add(remove_ads_button, buy_single_film_button)
    bot.send_message(message.chat.id, "سلام! لطفاً محصول مورد نظر خود را انتخاب کنید:", reply_markup=markup)

# منوی VIP
@bot.callback_query_handler(func=lambda call: call.data == "vip_menu")
def vip_menu(call):
    markup = InlineKeyboardMarkup()
    vip_1_month = InlineKeyboardButton("1 ماهه", callback_data="vip_1_month")
    vip_3_month = InlineKeyboardButton("3 ماهه", callback_data="vip_3_month")
    vip_lifetime = InlineKeyboardButton("دائمی", callback_data="vip_lifetime")
    markup.add(vip_1_month, vip_3_month, vip_lifetime)
    bot.send_message(call.message.chat.id, "لطفاً نوع اشتراک VIP خود را انتخاب کنید:", reply_markup=markup)

# خرید VIP
@bot.callback_query_handler(func=lambda call: call.data.startswith("vip"))
def buy_vip(call):
    if call.data == "vip_1_month":
        price = 50
        title = "اشتراک VIP 1 ماهه"
    elif call.data == "vip_3_month":
        price = 100
        title = "اشتراک VIP 3 ماهه"
    elif call.data == "vip_lifetime":
        price = 199
        title = "اشتراک VIP دائمی"

    prices = [LabeledPrice(label=title, amount=price)]
    bot.send_invoice(chat_id=call.message.chat.id,
                     title=title,
                     description=f"این {title} با قیمت {price} استارز است.",
                     invoice_payload=title,
                     provider_token="توکن_پرداخت_تو",
                     currency="XTR",
                     prices=prices,
                     start_parameter="test_payment")

# خرید حذف تبلیغ
@bot.callback_query_handler(func=lambda call: call.data == "remove_ads")
def remove_ads(call):
    price = 99
    title = "حذف تبلیغات"
    prices = [LabeledPrice(label=title, amount=price)]
    bot.send_invoice(chat_id=call.message.chat.id,
                     title=title,
                     description=f"{title} با قیمت {price} استارز",
                     invoice_payload=title,
                     provider_token="توکن_پرداخت_تو",
                     currency="XTR",
                     prices=prices,
                     start_parameter="test_payment")

# خرید تک فیلم
@bot.callback_query_handler(func=lambda call: call.data == "buy_single_film")
def buy_single_film(call):
    markup = InlineKeyboardMarkup()
    # افزودن محصولات موجود
    for name in single_films:
        markup.add(InlineKeyboardButton(name, callback_data=f"single_{name}"))
    # دکمه ادمین برای اضافه/حذف محصول
    if call.from_user.id == ADMIN_CHAT_ID:
        markup.add(InlineKeyboardButton("➕ اضافه محصول", callback_data="admin_add_film"))
        markup.add(InlineKeyboardButton("❌ حذف محصول", callback_data="admin_remove_film"))
    bot.send_message(call.message.chat.id, "محصولات تک فیلم:", reply_markup=markup)

# خرید تک فیلم انتخاب‌شده
@bot.callback_query_handler(func=lambda call: call.data.startswith("single_"))
def buy_selected_film(call):
    name = call.data.replace("single_", "")
    price = single_films.get(name, 0)
    if price == 0:
        bot.send_message(call.message.chat.id, "❌ محصول پیدا نشد.")
        return
    prices = [LabeledPrice(label=name, amount=price)]
    bot.send_invoice(chat_id=call.message.chat.id,
                     title=name,
                     description=f"{name} با قیمت {price} استارز",
                     invoice_payload=name,
                     provider_token="توکن_پرداخت_تو",
                     currency="XTR",
                     prices=prices,
                     start_parameter="test_payment")

# ادمین: اضافه محصول
@bot.callback_query_handler(func=lambda call: call.data == "admin_add_film")
def admin_add_film(call):
    if call.from_user.id != ADMIN_CHAT_ID:
        return
    msg = bot.send_message(call.message.chat.id, "نام محصول را وارد کنید:")
    bot.register_next_step_handler(msg, get_film_name)

def get_film_name(message):
    global new_film_name
    new_film_name = message.text
    msg = bot.send_message(message.chat.id, "قیمت محصول را به استارز وارد کنید:")
    bot.register_next_step_handler(msg, get_film_price)

def get_film_price(message):
    try:
        price = int(message.text)
        single_films[new_film_name] = price
        bot.send_message(message.chat.id, f"✅ محصول {new_film_name} با قیمت {price} استارز اضافه شد.")
    except:
        bot.send_message(message.chat.id, "❌ قیمت نامعتبر است. دوباره امتحان کنید.")

# ادمین: حذف محصول
@bot.callback_query_handler(func=lambda call: call.data == "admin_remove_film")
def admin_remove_film(call):
    if call.from_user.id != ADMIN_CHAT_ID:
        return
    if not single_films:
        bot.send_message(call.message.chat.id, "هیچ محصولی برای حذف وجود ندارد.")
        return
    markup = InlineKeyboardMarkup()
    for name in single_films:
        markup.add(InlineKeyboardButton(name, callback_data=f"remove_{name}"))
    bot.send_message(call.message.chat.id, "محصول مورد نظر برای حذف را انتخاب کنید:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("remove_"))
def remove_selected_film(call):
    name = call.data.replace("remove_", "")
    if name in single_films:
        single_films.pop(name)
        bot.send_message(call.message.chat.id, f"✅ محصول {name} حذف شد.")

# پیش‌پرداخت
@bot.pre_checkout_query_handler(func=lambda query: True)
def pre_checkout(query):
    bot.answer_pre_checkout_query(query.id, ok=True)

# پرداخت موفق
@bot.message_handler(content_types=['successful_payment'])
def payment_success(message):
    stars = message.successful_payment.total_amount
    bot.send_message(message.chat.id, f"✅ پرداخت شما با موفقیت انجام شد✅\nاگر اشتراک VIP یا حذف تبلیغ خریداری کردید، این تغییر روی حساب شما بصورت خودکار معمولا آنی و یا کمتر از ۵ دقیقه فعال می‌گردد. در غیر اینصورت تا ۴۸ ساعت ممکن است طول بکشد.⏳\n(درصورت بروز مشکل به @viphld_bot پیام دهید)")

    # اطلاع ادمین
    user_id = message.from_user.id
    username = message.from_user.username or "ندارد"
    full_name = (message.from_user.first_name or "") + " " + (message.from_user.last_name or "")
    sp = message.successful_payment
    amount = sp.total_amount
    currency = sp.currency
    charge_id = getattr(sp, 'telegram_payment_charge_id', 'N/A')
    admin_text = f"پرداخت موفق ✅\nکاربر: {full_name} @{username}\nشناسه عددی: {user_id}\nمبلغ: {amount} {currency}\npayment_id: {charge_id}"
    bot.send_message(ADMIN_CHAT_ID, admin_text)

bot.infinity_polling()