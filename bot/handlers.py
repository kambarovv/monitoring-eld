import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select

from database import AsyncSessionLocal, AlertState, Worker

logger = logging.getLogger(__name__)
router = Router()

def escape_md(text):
    special = r'_*[]()~`>#+-=|{}.!'
    return ''.join(f'\\{c}' if c in special else c for c in str(text))

@router.callback_query(F.data.startswith("fixed:"))
async def handle_fixed(callback: CallbackQuery):
    parts = callback.data.split(":")
    alert_id = int(parts[1])
    worker_id = int(parts[2]) if len(parts) > 2 else 0

    # "Other" clicked — show full worker list
    if worker_id == 0:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(Worker).where(Worker.is_active == True))
            workers = result.scalars().all()

        buttons = []
        row = []
        for w in workers:
            row.append(InlineKeyboardButton(
                text=f"✅ {w.name}",
                callback_data=f"fixed:{alert_id}:{w.id}"
            ))
            if len(row) == 2:
                buttons.append(row)
                row = []
        if row:
            buttons.append(row)

        try:
            await callback.message.edit_reply_markup(
                reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
            )
        except Exception as e:
            logger.error(f"Edit keyboard error: {e}")
        await callback.answer("Choose who fixed it:", show_alert=False)
        return

    # Mark as fixed with selected worker
    async with AsyncSessionLocal() as session:
        alert = await session.get(AlertState, alert_id)

        if not alert:
            await callback.answer("Alert not found.", show_alert=True)
            return

        if alert.is_fixed:
            await callback.answer("Already marked as fixed.", show_alert=True)
            return

        worker_display = callback.from_user.full_name
        if worker_id > 0:
            worker = await session.get(Worker, worker_id)
            if worker:
                worker_display = worker.name
                alert.fixed_by_worker_id = worker.id

        alert.is_fixed = True
        await session.commit()

    fixed_time = datetime.utcnow().strftime('%m/%d/%Y %H:%M:%S')
    original_text = callback.message.text or ""
    new_text = original_text + f"\n\n✅ Fixed by: {worker_display}\n🕐 {fixed_time} UTC"

    try:
        await callback.message.edit_text(
            new_text,
            parse_mode="MarkdownV2",
            reply_markup=None,
            disable_web_page_preview=True,
        )
    except Exception as e:
        logger.error(f"Edit message error: {e}")
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except:
            pass

    await callback.answer(f"Fixed by {worker_display}", show_alert=False)
