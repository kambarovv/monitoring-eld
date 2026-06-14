import logging
from datetime import datetime, timedelta
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select, and_

from config import GROUP_ID
from database import AsyncSessionLocal, Company, Worker, Shift, AlertState, Settings, MessageTemplate
from eld_client import eld_client
from eld_factory import get_eld_client

logger = logging.getLogger(__name__)

STATUS_EMOJI = {"drive": "🟢", "break": "🟠", "shift": "🔵", "cycle": "🔴"}

def format_time(minutes):
    if minutes is None: return "N/A"
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

async def get_setting(session, key, default=""):
    obj = await session.get(Settings, key)
    return obj.value if obj else default

async def get_on_duty_workers(session):
    today = datetime.utcnow().weekday()
    result = await session.execute(select(Shift).where(Shift.day_of_week == today))
    shifts = result.scalars().all()
    worker_ids = set()
    for s in shifts:
        worker_ids.add(s.worker_id)
        if s.worker_id_2: worker_ids.add(s.worker_id_2)
    workers = []
    for wid in worker_ids:
        w = await session.get(Worker, wid)
        if w and w.is_active: workers.append(w)
    return workers

def build_mention(worker):
    if worker.telegram_username: return f"@{worker.telegram_username.lstrip('@')}"
    if worker.telegram_id: return f"[{worker.name}](tg://user?id={worker.telegram_id})"
    return worker.name

def escape_md(text):
    special = r'_*[]()~`>#+-=|{}.!'
    return ''.join(f'\\{c}' if c in special else c for c in str(text))

async def get_template(session, name, default):
    result = await session.execute(
        select(MessageTemplate).where(MessageTemplate.name == name, MessageTemplate.is_active == True)
    )
    obj = result.scalars().first()
    return obj.template if obj else default

def build_fixed_keyboard(alert_id, workers):
    buttons = []
    row = []
    for i, w in enumerate(workers):
        row.append(InlineKeyboardButton(text=f"✅ {w.name}", callback_data=f"fixed:{alert_id}:{w.id}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row: buttons.append(row)
    buttons.append([InlineKeyboardButton(text="👤 Other", callback_data=f"fixed:{alert_id}:0")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

async def build_message(driver_name, company_name, driver_id, company_id,
                         fields_info, alert_type, on_duty_workers, session, client=None):
    """
    fields_info: list of (field, minutes) tuples
    client: ELD client instance (used for logbook URL generation)
    """
    if client is None:
        client = eld_client
    logbook_url = client.get_logbook_url(driver_id, company_id, driver_name)
    tags = " ".join([build_mention(w) for w in on_duty_workers]) if on_duty_workers else ""
    date_str = datetime.utcnow().strftime('%m/%d/%Y %H:%M:%S')

    # Build warning lines for each affected field
    warning_lines = []
    for field, minutes in fields_info:
        label = field.capitalize()
        if alert_type == "30min":
            warning_lines.append(f"\u26a0\ufe0f *{escape_md(label)}:* Less than 30 min \({escape_md(format_time(minutes))}\)")
        else:
            warning_lines.append(f"\U0001f6a8 *{escape_md(label)}:* Reached 0 minutes\!")

    warning_block = "\n".join(warning_lines)
    multi = len(fields_info) > 1

    if alert_type == "30min":
        template_name = "alert_30min_multi" if multi else "alert_30min"
        default = (
            "\u26a0\ufe0f *HOS ALERT*\n\n"
            "\U0001f464 *Driver:* [{driver_name}]({logbook_url})\n"
            "\U0001f3e2 *Company:* {company_name}\n\n"
            "{warning_lines}\n\n"
            "\U0001f4c5 *Date:* {date}\n{tags}"
        )
    else:
        template_name = "alert_0min_multi" if multi else "alert_0min"
        default = (
            "\U0001f6a8 *URGENT HOS ALERT*\n\n"
            "\U0001f464 *Driver:* [{driver_name}]({logbook_url})\n"
            "\U0001f3e2 *Company:* {company_name}\n\n"
            "{warning_lines}\n\n"
            "\U0001f4c5 *Date:* {date}\n{tags}"
        )

    template = await get_template(session, template_name, default)
    return template.format(
        driver_name=escape_md(driver_name),
        logbook_url=logbook_url,
        company_name=escape_md(company_name),
        warning_lines=warning_block,
        date=escape_md(date_str),
        tags=tags,
    )

async def check_all_drivers(bot: Bot):
    logger.info("Running HOS check...")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Company).where(Company.is_active == True))
        companies = result.scalars().all()

        warn_threshold = int(await get_setting(session, "warn_threshold_min", "30"))
        repeat_interval = int(await get_setting(session, "zero_repeat_interval_min", "30"))
        group_id = GROUP_ID

        on_duty_workers = await get_on_duty_workers(session)
        logger.info(f"Checking {len(companies)} companies, group_id={group_id}")

        all_workers_r = await session.execute(select(Worker).where(Worker.is_active == True))
        all_workers = all_workers_r.scalars().all()

        for company in companies:
            await _check_company(bot, session, company, group_id, warn_threshold, repeat_interval, on_duty_workers, all_workers)

async def _check_company(bot, session, company, group_id, warn_threshold, repeat_interval, on_duty_workers, all_workers):
    client = get_eld_client(company.eld_provider, company.company_key)
    drivers_data = await client.get_latest_driver_status(company.company_key)
    drivers_info = await client.get_drivers_list(company.company_key)
    drivers_with_vehicles = await client.get_vehicle_statuses(company.company_key)
    logger.info(f"Company {company.name}: {len(drivers_data)} drivers")


    for driver_raw in drivers_data:
        hos = client.parse_hos_minutes(driver_raw)
        driver_id = str(hos.get("driver_id") or "")
        driver_name = hos.get("driver_name") or "Unknown"
        company_id = hos.get("company_id") or ""


        if not driver_id:
            continue

        # Get full info from /v2/drivers — full name + active status
        driver_info = drivers_info.get(driver_id)
        if driver_info:
            # Use full name
            first = driver_info.get("first_name") or ""
            last = driver_info.get("last_name") or ""
            full_name = f"{first} {last}".strip()
            if full_name:
                driver_name = full_name
            # Skip inactive drivers
            if driver_info.get("active") is False:
                logger.info(f"  {driver_name}: skipping — inactive")
                for field in ["drive", "break", "shift", "cycle"]:
                    await _auto_clear(session, driver_id, company.company_key, field)
                continue

        # Get status first
        current_status = str(hos.get("status") or hos.get("current_status") or "").upper()

        # Only alert for ON DUTY or DRIVING
        ACTIVE_STATUSES = {"ON", "D", "DR", "DRIVING", "ON_DUTY", "ON DUTY", "ONDUTY",
                          "YM", "YARDMOVE", "YARD_MOVE", "YARD MOVE",
                          "DS_D", "DS_ON", "DS_YM"}
        if current_status and current_status not in ACTIVE_STATUSES:
            logger.info(f"  {driver_name}: skipping — status '{current_status}'")
            for field in ["drive", "break", "shift", "cycle"]:
                await _auto_clear(session, driver_id, company.company_key, field)
            continue

        # Skip drivers without a vehicle assigned
        if drivers_with_vehicles and driver_id not in drivers_with_vehicles:
            logger.info(f"  {driver_name}: skipping — no vehicle assigned")
            for field in ["drive", "break", "shift", "cycle"]:
                await _auto_clear(session, driver_id, company.company_key, field)
            continue

        # Skip drivers where drive + shift + cycle are ALL zero (no truck / inactive)
        _drive = hos.get("drive") or 0
        _shift = hos.get("shift") or 0
        _cycle = hos.get("cycle") or 0
        if _drive == 0 and _shift == 0 and _cycle == 0:
            logger.info(f"  {driver_name}: skipping — all HOS zero (no truck)")
            for field in ["drive", "break", "shift", "cycle"]:
                await _auto_clear(session, driver_id, company.company_key, field)
            continue

        logger.info(f"  {driver_name}: status={current_status} drive={hos.get('drive')} break={hos.get('break')} shift={hos.get('shift')} cycle={hos.get('cycle')}")

        # Categorize each field
        zero_fields = []    # <= 0 minutes
        warn_fields = []    # 1..warn_threshold minutes
        ok_fields = []      # > warn_threshold

        for field in ["drive", "break", "shift", "cycle"]:
            minutes = hos.get(field)
            if minutes is None:
                continue
            if minutes <= 0:
                zero_fields.append((field, minutes))
            elif minutes <= warn_threshold:
                warn_fields.append((field, minutes))
            else:
                ok_fields.append(field)

        # Auto-clear alerts for OK fields
        for field in ok_fields:
            await _auto_clear(session, driver_id, company.company_key, field)

        # Handle ZERO alerts (grouped per driver)
        if zero_fields:
            await _handle_grouped_alert(
                bot, session, company, group_id,
                driver_id, driver_name, company.name, company_id,
                zero_fields, "0min", repeat_interval, on_duty_workers, all_workers,
                auto_clear_when_ok=True, client=client
            )
        
        # Handle WARN alerts (grouped per driver, send once)
        if warn_fields:
            await _handle_grouped_alert(
                bot, session, company, group_id,
                driver_id, driver_name, company.name, company_id,
                warn_fields, "30min", repeat_interval, on_duty_workers, all_workers,
                auto_clear_when_ok=False, client=client
            )

    await session.commit()

async def _handle_grouped_alert(bot, session, company, group_id,
                                  driver_id, driver_name, company_name, company_id,
                                  fields_with_minutes, alert_type,
                                  repeat_interval, on_duty_workers, all_workers,
                                  auto_clear_when_ok, client=None):
    now = datetime.utcnow()

    # Use a combined key: "drive+break" etc.
    field_key = "+".join(sorted([f for f, _ in fields_with_minutes]))

    # Check existing open alert for this driver+type+field_key
    existing = await _get_grouped_alert(session, driver_id, company.company_key, alert_type, field_key)

    if alert_type == "30min":
        # Send only once — if already sent (even fixed), skip
        if existing:
            return
        # Also skip if a 0min alert exists for same fields
        for field, _ in fields_with_minutes:
            zero_ex = await _get_alert_by_field(session, driver_id, company.company_key, "0min", field)
            if zero_ex and not zero_ex.is_fixed:
                return

    if alert_type == "0min":
        if existing and not existing.is_fixed:
            # Resend only after repeat_interval
            if (now - existing.last_sent_at) < timedelta(minutes=repeat_interval):
                return
            # else: time to resend — fall through
        else:
            # No active unfixed alert. Check if ANY recent alert (even fixed) was sent within repeat_interval
            # This prevents spam when a fixed alert immediately triggers a new one each cycle
            recent = await _get_any_recent_alert(session, driver_id, company.company_key, "0min", field_key, now, repeat_interval)
            if recent:
                return
            existing = None  # start fresh

    # Build and send the message
    msg = await build_message(
        driver_name, company_name, driver_id, company_id,
        fields_with_minutes, alert_type, on_duty_workers, session, client=client
    )

    if existing:
        alert_obj = existing
    else:
        alert_obj = AlertState(
            driver_id=driver_id,
            company_key=company.company_key,
            alert_type=alert_type,
            status_field=field_key,  # stores combined key like "break+drive"
        )
        session.add(alert_obj)
        await session.flush()

    try:
        sent = await bot.send_message(
            chat_id=group_id,
            text=msg,
            parse_mode="MarkdownV2",
            reply_markup=build_fixed_keyboard(alert_obj.id, all_workers),
            disable_web_page_preview=True,
        )
        alert_obj.telegram_message_id = sent.message_id
        alert_obj.last_sent_at = now
        alert_obj.is_fixed = False  # reset if re-sent
        logger.info(f"✅ Alert sent: {driver_name} / {field_key} / {alert_type}")
    except Exception as e:
        logger.error(f"Failed to send: {e}")

async def _auto_clear(session, driver_id, company_key, field):
    """When a field recovers to > threshold, mark related open alerts as fixed"""
    result = await session.execute(
        select(AlertState).where(and_(
            AlertState.driver_id == driver_id,
            AlertState.company_key == company_key,
            AlertState.is_fixed == False,
            AlertState.status_field.contains(field),
        ))
    )
    for alert in result.scalars().all():
        # Only auto-clear if ALL fields in this alert are now OK
        # For simplicity: if field is in the key, clear it
        alert.is_fixed = True
        logger.info(f"Auto-cleared alert for {driver_id} / {field}")

async def _get_grouped_alert(session, driver_id, company_key, alert_type, field_key):
    """
    For 0min: find unfixed alert (to check repeat interval)
    For 30min: find ANY alert (fixed or not) to prevent re-sending
    """
    conditions = [
        AlertState.driver_id == driver_id,
        AlertState.company_key == company_key,
        AlertState.alert_type == alert_type,
        AlertState.status_field == field_key,
    ]
    if alert_type == "0min":
        conditions.append(AlertState.is_fixed == False)
    result = await session.execute(select(AlertState).where(and_(*conditions)))
    return result.scalars().first()

async def _get_any_recent_alert(session, driver_id, company_key, alert_type, field_key, now, repeat_interval_min):
    """Find any alert (fixed or not) sent within the repeat interval — prevents spam after a fixed alert."""
    cutoff = now - timedelta(minutes=repeat_interval_min)
    result = await session.execute(
        select(AlertState).where(and_(
            AlertState.driver_id == driver_id,
            AlertState.company_key == company_key,
            AlertState.alert_type == alert_type,
            AlertState.status_field == field_key,
            AlertState.last_sent_at >= cutoff,
        ))
    )
    return result.scalars().first()


async def _get_alert_by_field(session, driver_id, company_key, alert_type, field):
    result = await session.execute(
        select(AlertState).where(and_(
            AlertState.driver_id == driver_id,
            AlertState.company_key == company_key,
            AlertState.alert_type == alert_type,
            AlertState.is_fixed == False,
            AlertState.status_field.contains(field),
        ))
    )
    return result.scalars().first()
