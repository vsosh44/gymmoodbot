import asyncio
from datetime import datetime, time, timedelta, UTC
from zoneinfo import ZoneInfo
import random
import logging

from aiogram import Bot
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api import send_mood, student_login, get_profile, get_moods
from src.utils.database import Session
from src.types.enums import MoodType
from src.types.models import UserOrm, MoodLogOrm
from src.types.schemas import Mood, User
from src.utils.config import settings

logger = logging.getLogger(__name__)


async def notify_mood_verification_failed(
    bot: Bot, tg_id: int, student_id: str, mood: Mood
) -> None:
    message = (
        "⚠️ Не удалось подтвердить отправку настроения.\n"
        f"Telegram ID пользователя: {tg_id}\n"
        f"Student ID: {student_id}\n"
        f"Дата: {mood.local_date}\n"
        f"Настроение: {mood.type.value}\n"
        "Запись не найдена в get_moods. Повторная попытка — через минуту."
    )
    try:
        await bot.send_message(settings.main_admin, message)
    except asyncio.CancelledError:
        raise
    except Exception:
        logger.exception(
            "notify_mood_verification_failed(): could not notify admin for user %s",
            tg_id,
        )


def next_random_time(start_hour, end_hour, include_weekends: bool = False) -> datetime:
    zone = ZoneInfo("Europe/Moscow")
    now = datetime.now(zone)

    day = (now + timedelta(days=1)).date()

    while not include_weekends and day.weekday() in {5, 6}:
        day += timedelta(days=1)

    start = datetime.combine(day, time(start_hour, 0), zone)
    end = datetime.combine(day, time(end_hour, 0), zone)

    return start + timedelta(
        seconds=random.randint(0, int((end - start).total_seconds()))
    )


def resolve_random_mood_type() -> MoodType:
    return random.choice([
        MoodType.joy,
        MoodType.calm,
        MoodType.inspired,
    ])


def resolve_mood_type(mood_type: str) -> MoodType:
    try:
        selected_mood = MoodType(mood_type)
    except ValueError:
        logger.warning("resolve_mood_type(): invalid mood_type from database: %s. Fallback to random.", mood_type)
        selected_mood = MoodType.random

    if selected_mood == MoodType.random:
        return resolve_random_mood_type()

    return selected_mood


async def fetch_due_users(session: AsyncSession) -> list[UserOrm]:
    stmt = (
        select(UserOrm)
        .where(
            UserOrm.expires_at > datetime.now(UTC),
            UserOrm.next_mood_at <= datetime.now(UTC),
        )
        .with_for_update(skip_locked=True)
    )

    result = await session.execute(stmt)
    return list(result.scalars().all())


async def process_users(bot: Bot):
    async with Session() as session:
        async with session.begin():
            users = await fetch_due_users(session)

            for user in users:
                time_now = datetime.now(UTC)

                try:
                    mood = Mood(
                        type=resolve_mood_type(user.mood_type),
                        local_date=time_now.date(),
                    )

                    user_model = User.model_validate(user, from_attributes=True)
                    access_token = await student_login(user_model)
                    student_id, class_id = await get_profile(access_token)
                    await asyncio.sleep(4)

                    sent = await send_mood(access_token, student_id, class_id, mood)
                    if not sent:
                        await notify_mood_verification_failed(
                            bot, user.tg_id, student_id, mood
                        )
                        raise RuntimeError("Mood was not sent to API")

                    await asyncio.sleep(5)
                    recorded_moods = await get_moods(access_token, mood.local_date)
                    verified = any(
                        recorded.student_id == student_id
                        and recorded.local_date == mood.local_date
                        and recorded.type == mood.type
                        for recorded in recorded_moods
                    )
                    if not verified:
                        await notify_mood_verification_failed(
                            bot, user.tg_id, student_id, mood
                        )
                        raise RuntimeError("Mood was not confirmed by get_moods")

                    session.add(MoodLogOrm(
                        user_id=user.tg_id,
                        mood_time=time_now
                    ))

                    user.next_mood_at = next_random_time(7, 8, user.set_mood_on_weekends)

                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    logger.warning(
                        "process_users(): failed to process user %s. Retry later. Error: %s",
                        user.tg_id,
                        e,
                    )

                    user.next_mood_at = time_now + timedelta(minutes=1)


async def scheduler(bot: Bot):
    while True:
        try:
            await process_users(bot)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.exception("scheduler(): process_users failed: %s", e)

        await asyncio.sleep(60)
