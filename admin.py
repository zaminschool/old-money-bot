from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from config import ADMIN_ID
from database import get_orders

router = Router()


def admin_only(message: Message) -> bool:
    return message.from_user.id == ADMIN_ID


@router.message(Command("orders"))
async def admin_orders(message: Message):
    if not admin_only(message):
        await message.answer("❌ Siz admin emassiz!")
        return

    orders = get_orders()
    if not orders:
        await message.answer("📭 Hozircha buyurtmalar yo'q.")
        return

    STATUS_EMOJI = {"paid": "✅", "pending": "⏳", "cancelled": "❌"}

    text = f"📦 <b>Barcha buyurtmalar</b> ({len(orders)} ta):\n\n"
    for o in orders:
        status_icon = STATUS_EMOJI.get(o[5], "❓")
        text += (
            f"{status_icon} <b>#{o[0]}</b> | user: {o[1]}\n"
            f"   🛍 {o[2]} — {o[3]}\n"
            f"   🚚 {o[4]} | 💰 {o[6]:,} so'm\n"
            f"   📅 {o[7] if len(o) > 7 else '—'}\n\n"
        )

    # Telegram 4096 belgi limiti
    for i in range(0, len(text), 4000):
        await message.answer(text[i:i+4000], parse_mode="HTML")


@router.message(Command("stats"))
async def admin_stats(message: Message):
    if not admin_only(message):
        return

    orders = get_orders()
    total_revenue = sum(o[6] for o in orders if o[5] == "paid")
    paid_count    = sum(1 for o in orders if o[5] == "paid")
    pending_count = sum(1 for o in orders if o[5] == "pending")

    await message.answer(
        f"📊 <b>Statistika</b>\n\n"
        f"📦 Jami buyurtmalar: <b>{len(orders)}</b>\n"
        f"✅ To'langan: <b>{paid_count}</b>\n"
        f"⏳ Kutilmoqda: <b>{pending_count}</b>\n"
        f"💰 Umumiy daromad: <b>{total_revenue:,} so'm</b>",
        parse_mode="HTML"
    )