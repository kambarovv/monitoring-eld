from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from datetime import datetime
from config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()


class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    company_key = Column(String(200), nullable=False, unique=True)
    eld_provider = Column(String(50), default="factor")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Worker(Base):
    __tablename__ = "workers"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    telegram_id = Column(String(50), nullable=True)
    telegram_username = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Shift(Base):
    __tablename__ = "shifts"
    id = Column(Integer, primary_key=True)
    worker_id = Column(Integer, nullable=False)
    shift_type = Column(String(20), nullable=False)
    day_of_week = Column(Integer, nullable=False)
    worker_id_2 = Column(Integer, nullable=True)


class AlertState(Base):
    __tablename__ = "alert_states"
    id = Column(Integer, primary_key=True)
    driver_id = Column(String(100), nullable=False)
    company_key = Column(String(200), nullable=False)
    alert_type = Column(String(10), nullable=False)
    status_field = Column(String(50), nullable=False)  # e.g. "break" or "break+drive"
    is_fixed = Column(Boolean, default=False)
    fixed_by_worker_id = Column(Integer, nullable=True)
    first_sent_at = Column(DateTime, default=datetime.utcnow)
    last_sent_at = Column(DateTime, default=datetime.utcnow)
    telegram_message_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Settings(Base):
    __tablename__ = "settings"
    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)


class MessageTemplate(Base):
    __tablename__ = "message_templates"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    label = Column(String(200), nullable=False)
    template = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select

        r = await session.execute(select(Company))
        if not r.scalars().first():
            session.add(Company(
                name="BA EXPRESS INC",
                company_key="9e3563f2cd4ca52da85ce0f46bfffac3913fd4dd89d731d542d0b3543ea4dce7"
            ))

        defaults = {
            "warn_threshold_min": "30",
            "zero_repeat_interval_min": "30",
            "check_interval_min": "1",
        }
        for k, v in defaults.items():
            if not await session.get(Settings, k):
                session.add(Settings(key=k, value=v))

        templates = [
            ("alert_30min", "30 Min Warning (single field)",
             "⚠️ *HOS ALERT*\n━━━━━━━━━━━━━━━━━━\n👤 *Driver:* [{driver_name}]({logbook_url})\n🏢 *Company:* {company_name}\n━━━━━━━━━━━━━━━━━━\n⚠️ *Warning:*\n{warning_lines}\n━━━━━━━━━━━━━━━━━━\n📅 *Date:* {date}\n{tags}"),
            ("alert_30min_multi", "30 Min Warning (multiple fields)",
             "⚠️ *HOS ALERT — MULTIPLE LIMITS*\n━━━━━━━━━━━━━━━━━━\n👤 *Driver:* [{driver_name}]({logbook_url})\n🏢 *Company:* {company_name}\n━━━━━━━━━━━━━━━━━━\n⚠️ *Multiple warnings:*\n{warning_lines}\n━━━━━━━━━━━━━━━━━━\n📅 *Date:* {date}\n{tags}"),
            ("alert_0min", "0 Min Critical (single field)",
             "🚨 *URGENT HOS ALERT*\n━━━━━━━━━━━━━━━━━━\n👤 *Driver:* [{driver_name}]({logbook_url})\n🏢 *Company:* {company_name}\n━━━━━━━━━━━━━━━━━━\n🚨 *No time remaining:*\n{warning_lines}\n━━━━━━━━━━━━━━━━━━\n📅 *Date:* {date}\n{tags}"),
            ("alert_0min_multi", "0 Min Critical (multiple fields)",
             "🚨 *URGENT — NO TIME IN MULTIPLE LIMITS*\n━━━━━━━━━━━━━━━━━━\n👤 *Driver:* [{driver_name}]({logbook_url})\n🏢 *Company:* {company_name}\n━━━━━━━━━━━━━━━━━━\n🚨 *Critical — no time remaining:*\n{warning_lines}\n━━━━━━━━━━━━━━━━━━\n📅 *Date:* {date}\n{tags}"),
        ]
        for name, label, tmpl in templates:
            r2 = await session.execute(select(MessageTemplate).where(MessageTemplate.name == name))
            if not r2.scalars().first():
                session.add(MessageTemplate(name=name, label=label, template=tmpl))

        await session.commit()
