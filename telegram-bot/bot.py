import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    ContextTypes, filters
)
from apscheduler.schedulers.background import BackgroundScheduler
import pytz

# ====== تنظیمات ======
BOT_TOKEN = "7083120515:AAFvDlH--QJefO5hZarM-ZP9qmfnt98eRBk"
ADMIN_ID = 1763094975  # آیدی عددی خودت
PRODUCT_FILE = "products.json"

subscribed_users = set()

# ====== لاگ ======
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ====== مدیریت فایل محصولات ======
def load_products():
    if os.path.exists(PRODUCT_FILE):
        with open(PRODUCT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_products():
    with open(PRODUCT_FILE, "w", encoding="utf-8") as f:
        json.dump(PRODUCTS, f, ensure_ascii=False, indent=2)

# ====== لیست محصولات ======
PRODUCTS = [
    "سنسور فشار روغن موتور (اصلی)",
    "استپر موتور ال نود",
    "لوله رابط پمپ کلاچ به بلبرینگ ساندرو و ال نود",
    "واشر سرسیلندر کامل کپچر (ترک)",
    "سیبک فرمان ال نود و مگان (تایوان555)",
    "چشمی شیشه شور ال نود",
    "واشر سرسیلندر ال نود (ترک)",
    "سرسیلندر  ال نود (اصلی)",
    "قفل صندوق عقب داستر",
    "سر دنده کولئوس و تالیسمان",
    "استپر موتور رنوسرویس",
    "سنسور دمای هوای منیفولد (اصلی)",
    "سنسور دمای آب (اصلی)",
    "پوسته جلوی گیربکس ال نود",
    "کمپرسور کولر ال نود (اصلی)",
    "سنسور اکسیژن ال نود و ساندرو (اصلی)",
    "پمپ در باک مگان",
    "ماژول فرمان برقی کولئوس (اصلی)",
    "بلبرینگ سر شفت خروجی گیربکس ال نود (اصلی)",
    "سر سیم تعویض دنده اتومات",
    "توپی چرخ جلو کولئوس قدیم (اورجینال)",
    "اسبک سرسیلندر ال نود (اصلی)",
    "قاب زیر دسته دنده ال نود و ساندرو اتومات",
    "سرسیلندر کامل",
    "دیسک چرخ عقب مگان (بوش)",
    "کیت کلاچ (اصلی)",
    "کمک عقب مگان (OE max)",
    "کامپیوتر تالیسمان",
    "دریچه گاز برقی ال نود",
    "واشر کامل مگان1600 (ترک)",
    "یاتاقان متحرک (STD اصلی)",
    "کابل تنظیم چراغ جلو ال نود",
    "لوله رفت بنزین از باک به ریل سوخت",
    "میل سوپاپ ال نود (اورجینال)",
    "هواکش موتور کپچر",
    "پلوس چپ ال نود(وانت - پلاس) ساندرو دنده ای",
    "مکانیزم داخل درب بازکن کولئوس",
    "دیفایزر داستر (اورجینال)",
    "لنت غقب مگان (بوش)",
    "لنت جلو سیمبل (اورجینال)",
    "واشر کامل مگان2000 (ترک)"
]
# ====== ساخت منو ======
def get_product_menu():
    keyboard = []
    for idx, name in enumerate(PRODUCTS, start=1):
        button = InlineKeyboardButton(name, callback_data=f"product_{idx}")
        keyboard.append([button])
    return InlineKeyboardMarkup(keyboard)

def get_remove_menu():
    keyboard = []
    for idx, name in enumerate(PRODUCTS, start=1):
        button = InlineKeyboardButton(f"❌ {name}", callback_data=f"remove_{idx}")
        keyboard.append([button])
    return InlineKeyboardMarkup(keyboard)

def get_edit_menu():
    keyboard = []
    for idx, name in enumerate(PRODUCTS, start=1):
        button = InlineKeyboardButton(f"✏️ {name}", callback_data=f"edit_{idx}")
        keyboard.append([button])
    return InlineKeyboardMarkup(keyboard)

# ====== استارت ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    subscribed_users.add(user_id)
    await update.message.reply_text(
        "سلام 👋 شما به ربات استعلام قیمت وصل شدید.\n"
        "برای دیدن محصولات /menu\n"
        "➕ افزودن محصول /addproduct\n"
        "❌ حذف محصول /removeproduct\n"
        "✏️ ویرایش محصول /editproduct"
    )

# ====== ارسال پیام استعلام قیمت ======
async def send_price_request(app: Application):
    for user_id in subscribed_users:
        try:
            await app.bot.send_message(
                chat_id=user_id,
                text="📌 لطفا قیمت محصولات امروز را درج کنید:",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("➕ درج قیمت", callback_data="enter_price")]]
                ),
            )
        except Exception as e:
            logging.error(f"خطا در ارسال پیام به {user_id}: {e}")

# ====== هندل دکمه‌ها ======
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # انتخاب محصول برای وارد کردن قیمت
    if query.data == "enter_price":
        await query.edit_message_text("یک محصول انتخاب کنید:", reply_markup=get_product_menu())

    elif query.data.startswith("product_"):
        product_number = int(query.data.split("_")[1])
        product_name = PRODUCTS[product_number - 1]
        context.user_data["selected_product"] = product_number
        await query.edit_message_text(f"💰 لطفا قیمت {product_name} را تایپ کنید.")

    # حذف محصول
    elif query.data.startswith("remove_"):
        product_number = int(query.data.split("_")[1])
        product_name = PRODUCTS.pop(product_number - 1)
        save_products()

        await query.edit_message_text(
            f"❌ محصول «{product_name}» حذف شد.",
            reply_markup=get_product_menu()
        )

    # ویرایش محصول
    elif query.data.startswith("edit_"):
        product_number = int(query.data.split("_")[1])
        context.user_data["editing_product"] = product_number
        product_name = PRODUCTS[product_number - 1]

        await query.edit_message_text(
            f"✏️ نام جدید برای «{product_name}» را وارد کنید:"
        )

# ====== افزودن محصول ======
async def add_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✏️ لطفا نام محصول جدید را وارد کنید:")
    context.user_data["adding_product"] = True

# ====== حذف محصول ======
async def remove_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not PRODUCTS:
        await update.message.reply_text("⚠️ هیچ محصولی برای حذف وجود ندارد.")
        return
    await update.message.reply_text("❌ کدام محصول را می‌خواهید حذف کنید؟", reply_markup=get_remove_menu())

# ====== ویرایش محصول ======
async def edit_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not PRODUCTS:
        await update.message.reply_text("⚠️ هیچ محصولی برای ویرایش وجود ندارد.")
        return
    await update.message.reply_text("✏️ کدام محصول را می‌خواهید ویرایش کنید؟", reply_markup=get_edit_menu())

# ====== هندل متن ======
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    # اگر کاربر در حال افزودن محصول جدید بود
    if context.user_data.get("adding_product"):
        PRODUCTS.append(text)
        save_products()
        context.user_data["adding_product"] = False

        await update.message.reply_text(
            f"✅ محصول «{text}» اضافه شد.",
            reply_markup=get_product_menu()
        )
        return

    # اگر کاربر در حال ویرایش محصول بود
    if context.user_data.get("editing_product"):
        product_number = context.user_data["editing_product"]
        old_name = PRODUCTS[product_number - 1]
        PRODUCTS[product_number - 1] = text
        save_products()
        context.user_data["editing_product"] = False

        await update.message.reply_text(
            f"✏️ محصول «{old_name}» به «{text}» تغییر یافت.",
            reply_markup=get_product_menu()
        )
        return

    # اگر کاربر در حال وارد کردن قیمت بود
    if "selected_product" in context.user_data:
        product_number = context.user_data["selected_product"]
        price = text
        product_name = PRODUCTS[int(product_number) - 1]

        # ارسال به ادمین
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"✅ قیمت جدید:\n👤 کاربر: {user_id}\n📦 محصول: {product_name}\n💰 قیمت: {price}"
        )

        await update.message.reply_text(
            "✅ قیمت ثبت شد.\nمی‌خواهید محصول دیگری وارد کنید؟",
            reply_markup=get_product_menu()
        )
        del context.user_data["selected_product"]
    else:
        await update.message.reply_text(
            "اول از منو یک محصول انتخاب کنید یا با /addproduct محصول جدید اضافه کنید."
        )

# ====== برنامه اصلی ======
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # هندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", lambda u, c: u.message.reply_text("📦 محصولات:", reply_markup=get_product_menu())))
    app.add_handler(CommandHandler("addproduct", add_product))
    app.add_handler(CommandHandler("removeproduct", remove_product))
    app.add_handler(CommandHandler("editproduct", edit_product))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    # زمان‌بندی (ارسال خودکار ساعت ۹ صبح تهران)
    scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Tehran"))
    scheduler.add_job(lambda: app.create_task(send_price_request(app)), "cron", hour=9, minute=0)
    scheduler.start()

    print("🤖 ربات روشن شد...")
    app.run_polling()

if __name__ == "__main__":
    main()
