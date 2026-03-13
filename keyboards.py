from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)

# ───────────────────────────── Reply keyboards ─────────────────────────────

def phone_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Telefon yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def location_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📍 Lokatsiya yuborish", request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()

# ───────────────────────────── Inline keyboards ─────────────────────────────

def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Mahsulotlarni ko'rish", callback_data="show_products")]
    ])

def products_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧥 Classic Blazer — 500,000 so'm",   callback_data="product_1")],
        [InlineKeyboardButton(text="👔 Classic Shirt — 250,000 so'm",     callback_data="product_2")],
        [InlineKeyboardButton(text="👖 Elegant Trousers — 300,000 so'm",  callback_data="product_3")],
        [InlineKeyboardButton(text="👕 Old Money T-shirt — 220,000 so'm", callback_data="product_4")],
        [InlineKeyboardButton(text="🧥 Wool Coat — 800,000 so'm",         callback_data="product_5")],
    ])

def size_menu(product_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="S",  callback_data=f"size_{product_id}_S"),
            InlineKeyboardButton(text="M",  callback_data=f"size_{product_id}_M"),
        ],
        [
            InlineKeyboardButton(text="L",  callback_data=f"size_{product_id}_L"),
            InlineKeyboardButton(text="XL", callback_data=f"size_{product_id}_XL"),
        ],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="show_products")],
    ])

def delivery_menu(product_id: str, size: str) -> InlineKeyboardMarkup:
    """Dostavka yoki olib ketish."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🚗 Avto yetkazib berish (+20,000 so'm)",
            callback_data=f"delivery_auto_{product_id}_{size}"
        )],
        [InlineKeyboardButton(
            text="🏪 O'zim olib ketaman (bepul)",
            callback_data=f"delivery_pickup_{product_id}_{size}"
        )],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"product_{product_id}")],
    ])

def confirm_menu(product_id: str, size: str, delivery: str) -> InlineKeyboardMarkup:
    """To'lovni tasdiqlash tugmalari."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="💳 To'lash (Invoice)",
            callback_data=f"pay_{product_id}_{size}_{delivery}"
        )],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="show_products")],
    ])