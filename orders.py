from aiogram import Router, F
from aiogram.types import CallbackQuery

from products import PRODUCTS
from keyboards import products_menu, size_menu, delivery_menu
from database import get_user

router = Router()


@router.callback_query(F.data == "show_products")
async def show_products(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "🛍 <b>Mahsulotlarni tanlang:</b>",
        reply_markup=products_menu(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("product_"))
async def product_selected(callback: CallbackQuery):
    product_id = callback.data.split("_")[1]
    product = PRODUCTS.get(product_id)
    if not product:
        await callback.answer("Mahsulot topilmadi!", show_alert=True)
        return

    caption = (
        f"{product['emoji']} <b>{product['name']}</b>\n"
        f"💰 Narxi: <b>{product['price']:,} so'm</b>\n\n"
        f"📏 Razmer tanlang:"
    )
    await callback.message.answer_photo(
        photo=product["photo_url"],
        caption=caption,
        reply_markup=size_menu(product_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("size_"))
async def size_selected(callback: CallbackQuery):
    # size_{product_id}_{size}
    parts = callback.data.split("_")
    product_id = parts[1]
    size = parts[2]
    product = PRODUCTS.get(product_id)

    if not product:
        await callback.answer("Mahsulot topilmadi!", show_alert=True)
        return

    # Foydalanuvchi ro'yxatdan o'tganmi tekshirish
    user = get_user(callback.from_user.id)
    if not user:
        await callback.answer(
            "⚠️ Avval /start orqali ro'yxatdan o'ting!",
            show_alert=True
        )
        return

    await callback.message.answer(
        f"✅ <b>{product['name']}</b> — razmer: <b>{size}</b>\n\n"
        f"🚚 Yetkazib berish turini tanlang:",
        reply_markup=delivery_menu(product_id, size),
        parse_mode="HTML"
    )
    await callback.answer()