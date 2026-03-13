from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

from database import add_user, get_user
from keyboards import (
    phone_keyboard, location_keyboard,
    remove_keyboard, products_menu
)

router = Router()


class RegisterState(StatesGroup):
    first_name = State()
    last_name  = State()
    age        = State()
    phone      = State()
    address    = State()
    location   = State()


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    await state.clear()
    user = get_user(message.from_user.id)

    if user:
        # Ro'yxatdan o'tgan — to'g'ridan mahsulotlarga o'tkazish
        await message.answer(
            f"👋 Qaytib keldingiz, <b>{user[2]}</b>!\n\n🛍 Mahsulotni tanlang:",
            reply_markup=products_menu(),
            parse_mode="HTML"
        )
        return

    await message.answer(
        "👋 <b>Old Money Store</b>ga xush kelibsiz!\n\n"
        "Ro'yxatdan o'tish uchun ismingizni kiriting:",
        parse_mode="HTML"
    )
    await state.set_state(RegisterState.first_name)


@router.message(RegisterState.first_name)
async def get_first_name(message: Message, state: FSMContext):
    await state.update_data(first_name=message.text.strip())
    await message.answer("Familiyangizni kiriting:")
    await state.set_state(RegisterState.last_name)


@router.message(RegisterState.last_name)
async def get_last_name(message: Message, state: FSMContext):
    await state.update_data(last_name=message.text.strip())
    await message.answer("Yoshingizni kiriting (masalan: 25):")
    await state.set_state(RegisterState.age)


@router.message(RegisterState.age)
async def get_age(message: Message, state: FSMContext):
    if not message.text.strip().isdigit():
        await message.answer("⚠️ Iltimos, faqat raqam kiriting (masalan: 25):")
        return
    await state.update_data(age=int(message.text.strip()))
    await message.answer(
        "Telefon raqamingizni yuboring:",
        reply_markup=phone_keyboard()
    )
    await state.set_state(RegisterState.phone)


@router.message(RegisterState.phone, F.contact)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    await message.answer(
        "Yashash manzilingizni yozing (masalan: Toshkent, Chilonzor):",
        reply_markup=remove_keyboard()
    )
    await state.set_state(RegisterState.address)


@router.message(RegisterState.address)
async def get_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await message.answer(
        "Aniqroq manzil uchun lokatsiyangizni yuboring:",
        reply_markup=location_keyboard()
    )
    await state.set_state(RegisterState.location)


@router.message(RegisterState.location, F.location)
async def get_location(message: Message, state: FSMContext):
    data = await state.get_data()
    try:
        add_user(
            user_id    = message.from_user.id,
            first_name = data["first_name"],
            last_name  = data["last_name"],
            phone      = data["phone"],
            age        = data["age"],
            address    = data["address"],
            lat        = str(message.location.latitude),
            lon        = str(message.location.longitude),
        )
        await state.clear()
        await message.answer(
            f"✅ <b>Ro'yxatdan muvaffaqiyatli o'tdingiz!</b>\n\n"
            f"👤 {data['first_name']} {data['last_name']}\n"
            f"📍 {data['address']}",
            reply_markup=remove_keyboard(),
            parse_mode="HTML"
        )
        await message.answer("🛍 Mahsulotni tanlang:", reply_markup=products_menu())
    except Exception as e:
        await message.answer("⚠️ Xatolik yuz berdi. Qaytadan /start bosing.")
        print(f"DB Error: {e}")