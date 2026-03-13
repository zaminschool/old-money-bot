from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Mahsulotlar", callback_data="show_products")]
    ])

def products_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧥 Classic Blazer", callback_data="product_1")],
        [InlineKeyboardButton(text="👔 Classic Shirt", callback_data="product_2")],
        [InlineKeyboardButton(text="👖 Elegant Trousers", callback_data="product_3")],
        [InlineKeyboardButton(text="👕 Old Money T-shirt", callback_data="product_4")],
        [InlineKeyboardButton(text="🧥 Wool Coat", callback_data="product_5")]
    ])

def size_menu(product_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="S", callback_data=f"buy_{product_id}_S"),
         InlineKeyboardButton(text="M", callback_data=f"buy_{product_id}_M")],
        [InlineKeyboardButton(text="L", callback_data=f"buy_{product_id}_L"),
         InlineKeyboardButton(text="XL", callback_data=f"buy_{product_id}_XL")],
        [InlineKeyboardButton(text="⬅ Orqaga", callback_data="back_to_products")]
    ])

def delivery_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚗 Avto (20,000)", callback_data="delivery_auto")],
        [InlineKeyboardButton(text="✈️ Avia (50,000)", callback_data="delivery_avia")]
    ])