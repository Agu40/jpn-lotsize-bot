import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

APP_ID = "fdad9c5ab6404979a51d1bf5202bfb87"
ENDPOINT = "https://openexchangerates.org/api/latest.json"

RISK, STOPLOSS, ACCOUNT = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Enter your risk percentage:")
    return RISK

async def risk_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["risk_percent"] = float(update.message.text)
    await update.message.reply_text("Enter stoploss based on greenline:")
    return STOPLOSS

async def stoploss_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["stop_loss"] = float(update.message.text)
    await update.message.reply_text("Enter your current account size:")
    return ACCOUNT

async def account_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["account_size"] = float(update.message.text)

    # Fetch exchange rate
    response = requests.get(f"{ENDPOINT}?app_id={APP_ID}")
    exchange_rates = response.json()
    jpy_amount = exchange_rates['rates']['JPY']

    calc = {
        'risk_percent': context.user_data["risk_percent"],
        'index_point': 1000,
        'stop_loss': context.user_data["stop_loss"],
        'account_size': context.user_data["account_size"],
        'percentage': 100
    }

    lot_size = (calc['risk_percent'] / calc['percentage']) * calc['account_size'] * calc['index_point'] / (calc['stop_loss'] * (calc['index_point'] / jpy_amount)) / 10

    await update.message.reply_text(f"OBIAGU, here is your lot size: {lot_size}")

    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Calculation cancelled.")
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token("YOUR_TELEGRAM_BOT_TOKEN").build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            RISK: [MessageHandler(filters.TEXT & ~filters.COMMAND, risk_input)],
            STOPLOSS: [MessageHandler(filters.TEXT & ~filters.COMMAND, stoploss_input)],
            ACCOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, account_input)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    app.run_polling()

if __name__ == "__main__":
    main()
