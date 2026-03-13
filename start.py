from aiogram import Router, F
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup
from aiogram.filters import CommandStart
from inline import products_menu


router = Router()

location_keyboard = ReplyKeyboardMarkup(

    keyboard=[

        [KeyboardButton(text="📍 Lokatsiyani yuborish", request_location=True)]

    ],
    resize_keyboard=True

)

@router.message(CommandStart())

async def start_handler(message: Message):

    await message.answer(

        "👋 Old Money Store\n\nRo'yxatdan o'tish uchun lokatsiya yuboring:",

        reply_markup=location_keyboard

    )

@router.message(F.location)

async def get_location(message: Message):

    await message.answer(

        "✅ Ro'yxatdan o'tdingiz!\n\nMahsulotni tanlang:",

        reply_markup=products_menu()

    ) 