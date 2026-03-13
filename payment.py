from aiogram import Router, F, Bot
from aiogram.types import (
    CallbackQuery, Message,
    LabeledPrice, PreCheckoutQuery
)

from config import PAYMENT_TOKEN, DELIVERY_AUTO, DELIVERY_PICKUP, ADMIN_ID
from database import add_order, get_user, update_order_status
from products import PRODUCTS
from keyboards import products_menu

router = Router()

# ──────────────────────────────────────────────────────────────
# 1. Dostavka tanlash → summary + invoice chiqarish
# ──────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("delivery_"))
async def delivery_selected(callback: CallbackQuery, bot: Bot):
    # delivery_{type}_{product_id}_{size}
    parts = callback.data.split("_")
    delivery_type_key = parts[1]        # "auto" | "pickup"
    product_id        = parts[2]
    size              = parts[3]

    product = PRODUCTS.get(product_id)
    if not product:
        await callback.answer("Mahsulot topilmadi!", show_alert=True)
        return

    user = get_user(callback.from_user.id)
    if not user:
        await callback.answer("⚠️ Avval /start orqali ro'yxatdan o'ting!", show_alert=True)
        return

    # Narxlarni hisoblash
    item_price      = product["price"]
    delivery_price  = DELIVERY_AUTO if delivery_type_key == "auto" else DELIVERY_PICKUP
    total_price     = item_price + delivery_price

    delivery_label  = "🚗 Avto yetkazib berish" if delivery_type_key == "auto" else "🏪 O'zim olib ketaman"
    delivery_cost_str = f"+{delivery_price:,} so'm" if delivery_price > 0 else "Bepul"

    # Xulosa xabari
    summary = (
        f"🧾 <b>Buyurtma xulosasi</b>\n\n"
        f"{product['emoji']} <b>{product['name']}</b>\n"
        f"📏 Razmer: <b>{size}</b>\n"
        f"💰 Mahsulot narxi: <b>{item_price:,} so'm</b>\n"
        f"🚚 {delivery_label}: <b>{delivery_cost_str}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"💳 <b>Jami to'lov: {total_price:,} so'm</b>\n\n"
        f"👤 Xaridor: {user[2]} {user[3]}\n"
        f"📍 Manzil: {user[6]}"
    )
    await callback.message.answer(summary, parse_mode="HTML")

    # Aiogram invoice uchun narx tiyin (tiyinga aylantirish: so'm × 100)
    # Telegram invoice payload orqali ma'lumot uzatamiz
    payload = f"{product_id}|{size}|{delivery_type_key}"

    prices = [
        LabeledPrice(label=product["name"], amount=item_price * 100),
    ]
    if delivery_price > 0:
        prices.append(
            LabeledPrice(label="Yetkazib berish", amount=delivery_price * 100)
        )

    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"{product['emoji']} {product['name']}",
        description=(
            f"Razmer: {size} | "
            f"{'Yetkazib berish' if delivery_type_key == 'auto' else 'Olib ketish'}\n"
            f"Jami: {total_price:,} so'm"
        ),
        payload=payload,
        provider_token=PAYMENT_TOKEN,
        currency="UZS",
        prices=prices,
        start_parameter="buy_product",
        photo_url=product["photo_url"],
        photo_width=800,
        photo_height=600,
        need_name=False,
        need_phone_number=False,
        need_email=False,
        need_shipping_address=False,
        is_flexible=False,
    )
    await callback.answer()


# ──────────────────────────────────────────────────────────────
# 2. Pre-checkout query — Telegram talab qiladi, tasdiqlash kerak
# ──────────────────────────────────────────────────────────────

@router.pre_checkout_query()
async def pre_checkout_handler(pre_checkout: PreCheckoutQuery, bot: Bot):
    await bot.answer_pre_checkout_query(pre_checkout.id, ok=True)


# ──────────────────────────────────────────────────────────────
# 3. Muvaffaqiyatli to'lov
# ──────────────────────────────────────────────────────────────

@router.message(F.successful_payment)
async def successful_payment(message: Message, bot: Bot):
    payment = message.successful_payment
    payload = payment.invoice_payload          # "product_id|size|delivery_type_key"

    parts           = payload.split("|")
    product_id      = parts[0]
    size            = parts[1]
    delivery_type_key = parts[2]

    product        = PRODUCTS.get(product_id)
    product_name   = product["name"] if product else "Noma'lum"
    item_price     = product["price"] if product else 0
    delivery_price = DELIVERY_AUTO if delivery_type_key == "auto" else DELIVERY_PICKUP
    total_price    = item_price + delivery_price

    delivery_label = "Avto yetkazib berish" if delivery_type_key == "auto" else "O'zim olib ketaman"

    user_id = message.from_user.id
    user    = get_user(user_id)

    # Bazaga saqlash
    order_id = add_order(
        user_id       = user_id,
        product_name  = product_name,
        size          = size,
        delivery_type = delivery_label,
        status        = "paid",
        total_price   = total_price,
    )

    # Xaridorga xabar
    await message.answer(
        f"✅ <b>To'lov qabul qilindi!</b>\n\n"
        f"🆔 Buyurtma #<b>{order_id}</b>\n"
        f"🛍 {product_name} — {size}\n"
        f"🚚 {delivery_label}\n"
        f"💰 To'langan: <b>{total_price:,} so'm</b>\n\n"
        f"📞 Tez orada operatorimiz bog'lanadi: <b>+998503771065</b>",
        reply_markup=products_menu(),
        parse_mode="HTML"
    )

    # Adminga xabar
    user_info = (
        f"👤 {user[2]} {user[3]} | {user[4]}\n📍 {user[6]}"
        if user else f"user_id: {user_id}"
    )
    await bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            f"🔔 <b>Yangi to'langan buyurtma!</b>\n\n"
            f"🆔 Order #{order_id}\n"
            f"🛍 {product_name} — {size}\n"
            f"🚚 {delivery_label}\n"
            f"💰 {total_price:,} so'm\n\n"
            f"{user_info}"
        ),
        parse_mode="HTML"
    )