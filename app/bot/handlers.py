from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    WebAppInfo,
)
from telegram.ext import (
    Application,
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)

from app.core.config import WEBAPP_URL
from app.database.session import SessionLocal
from app.models.user import User


MOVIES_BUTTON = "🎬 Movies & Screenings"
BOOKINGS_BUTTON = "🎟 My Bookings"
CONTACT_BUTTON = "☎️ Contact"


def main_menu():
    return ReplyKeyboardMarkup(
        [
            [MOVIES_BUTTON],
            [BOOKINGS_BUTTON, CONTACT_BUTTON],
        ],
        resize_keyboard=True,
    )


def webapp_button(text):
    if not WEBAPP_URL.startswith("https://"):
        return None

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                text=text,
                web_app=WebAppInfo(url=WEBAPP_URL),
            )
        ]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_user = update.effective_user

    if not telegram_user:
        return

    db = SessionLocal()

    try:
        customer = db.query(User).filter(
            User.telegram_id == telegram_user.id
        ).first()

        if customer is None:
            customer = User(
                telegram_id=telegram_user.id,
                first_name=telegram_user.first_name or "Customer",
                username=telegram_user.username,
            )
            db.add(customer)
        else:
            customer.first_name = (
                telegram_user.first_name or customer.first_name
            )
            customer.username = telegram_user.username

        db.commit()
    finally:
        db.close()

    await update.effective_message.reply_text(
        "🎬 Welcome to Velvet Cinema!\n\n"
        "እንኳን ወደ Velvet Cinema በደህና መጡ!\n\n"
        "Discover movies, choose your seats and book your tickets.",
        reply_markup=main_menu(),
    )

    keyboard = webapp_button("🎟 Book Cinema Tickets")

    if keyboard:
        await update.effective_message.reply_text(
            "Open Velvet Cinema to browse movies and book your seats.",
            reply_markup=keyboard,
        )


async def movies_menu(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    keyboard = webapp_button("🎬 Browse Movies")

    await update.effective_message.reply_text(
        "Explore available movies and screening times.",
        reply_markup=keyboard,
    )


async def bookings_menu(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    keyboard = webapp_button("🎟 Open My Bookings")

    await update.effective_message.reply_text(
        "Open Velvet Cinema to view your bookings and tickets.",
        reply_markup=keyboard,
    )


async def contact_menu(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    await update.effective_message.reply_text(
        "☎️ Velvet Cinema Customer Support\n\n"
        "Please contact the cinema staff for assistance."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    await update.effective_message.reply_text(
        "Velvet Cinema Help\n\n"
        "/start - Open Velvet Cinema\n"
        "/help - Show this help message\n"
        "/mytickets - View your bookings and tickets",
        reply_markup=main_menu(),
    )


async def mytickets(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    await bookings_menu(update, context)


def register_handlers(application: Application):
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("mytickets", mytickets))

    application.add_handler(
        MessageHandler(
            filters.Regex(r"^🎬 Movies & Screenings$"),
            movies_menu,
        )
    )

    application.add_handler(
        MessageHandler(
            filters.Regex(r"^🎟 My Bookings$"),
            bookings_menu,
        )
    )

    application.add_handler(
        MessageHandler(
            filters.Regex(r"^☎️ Contact$"),
            contact_menu,
        )
    )
