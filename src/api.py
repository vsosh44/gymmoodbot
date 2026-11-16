import asyncio
import logging
from datetime import datetime, date, timezone

from aiohttp import ClientError, ClientSession, ClientTimeout, ContentTypeError

from src.types.enums import MoodType
from src.utils.config import settings
from src.utils.httpclient import http_client
from src.types.schemas import Mood, User

logger = logging.getLogger(__name__)


async def _post_rucaptcha(url: str, body: dict) -> dict:
    timeout = ClientTimeout(total=30, connect=10, sock_read=20)

    try:
        async with ClientSession(timeout=timeout) as session:
            async with session.post(url, json=body) as response:
                try:
                    js = await response.json()
                except ContentTypeError:
                    text = await response.text()
                    logger.warning(
                        "rucaptcha request returned non-JSON response. Status: %s. Response: %s",
                        response.status,
                        text[:500],
                    )
                    return {}

                if not isinstance(js, dict):
                    logger.warning(
                        "rucaptcha request returned invalid response type. Status: %s. Response: %s",
                        response.status,
                        js,
                    )
                    return {}

                if response.status >= 400:
                    logger.warning(
                        "rucaptcha request failed with HTTP status %s. Response: %s",
                        response.status,
                        js,
                    )
                    return {}

                return js

    except asyncio.CancelledError:
        raise
    except (ClientError, asyncio.TimeoutError) as e:
        logger.warning("rucaptcha request failed. URL: %s. Error: %s", url, e)
        return {}
    except Exception as e:
        logger.exception("rucaptcha request unexpected error. URL: %s. Error: %s", url, e)
        return {}


async def create_rucaptcha_task(sitekey: str, siteurl: str) -> int | None:
    if not sitekey:
        logger.warning("create_rucaptcha_task(): empty sitekey")
        return None

    if not siteurl:
        logger.warning("create_rucaptcha_task(): empty siteurl")
        return None

    url = "https://api.rucaptcha.com/createTask"

    body = {
        "clientKey": settings.captcha_api,
        "task": {
            "type": "YandexSmartCaptchaTaskProxyless",
            "websiteKey": sitekey,
            "websiteURL": siteurl,
        },
    }

    js = await _post_rucaptcha(url, body)
    if not js:
        return None

    if js.get("errorId") != 0:
        print(js)
        return None

    task_id = js.get("taskId")
    if not isinstance(task_id, int):
        logger.warning("create_rucaptcha_task(): taskId not found or invalid. Response: %s", js)
        return None

    return task_id


async def get_rucaptcha_task_result(task_id: int) -> tuple[str, str]:
    if not isinstance(task_id, int):
        logger.warning("get_rucaptcha_task_result(): invalid task_id: %s", task_id)
        return "", ""

    url = "https://api.rucaptcha.com/getTaskResult"

    body = {
        "clientKey": settings.captcha_api,
        "taskId": task_id,
    }

    js = await _post_rucaptcha(url, body)
    if not js:
        return "", ""

    if js.get("errorId") != 0:
        print(js)
        return "", ""

    status = js.get("status", "")
    if not isinstance(status, str):
        logger.warning("get_rucaptcha_task_result(): invalid status. Response: %s", js)
        return "", ""

    if status != "ready":
        return status, ""

    solution = js.get("solution")
    if not isinstance(solution, dict):
        logger.warning("get_rucaptcha_task_result(): invalid solution. Response: %s", js)
        return status, ""

    token = solution.get("token", "")
    if not isinstance(token, str):
        logger.warning("get_rucaptcha_task_result(): invalid token. Response: %s", js)
        return status, ""

    return status, token


async def student_login(
    user: User,
    af: str,
    captcha_token: str | None = None,
) -> dict:
    if not af:
        logger.warning("student_login(): empty af. User id: %s", user.mood_id)
        return {}
    url = "https://app.xn----8sbivqdhdes5ni.xn--p1ai/functions/v1/student-login"

    body = {
        "className": user.classname,
        "studentNo": user.mood_id,
        "password": user.password,
        "af": af,
    }

    if captcha_token is not None:
        body["captcha_token"] = captcha_token

    js = await http_client.post(url, "", body)
    if js is None:
        logger.warning(
            "student_login(): empty or invalid response. User id: %s, classname: %s, password: %s",
            str(user.mood_id),
            user.classname,
            user.password,
        )
        return {}

    if not isinstance(js, dict):
        logger.warning("student_login(): invalid response type. Response: %s", js)
        return {}

    return js


async def get_profile(access_token: str) -> tuple[str, str]:
    if not access_token:
        logger.warning("get_profile(): empty access token")
        return "", ""

    url = "https://app.xn----8sbivqdhdes5ni.xn--p1ai/rest/v1/profiles?select=id%2Cclass_id"

    js = await http_client.get(url, access_token)
    if not isinstance(js, list):
        logger.warning(
            "get_profile(): empty or invalid response. Token: %s. Response: %s",
            access_token,
            js,
        )
        return "", ""

    if not js:
        logger.warning("get_profile(): profile not found. Token: %s", access_token)
        return "", ""

    profile = js[0]
    if not isinstance(profile, dict):
        logger.warning(
            "get_profile(): invalid profile item. Token: %s. Profile: %s",
            access_token,
            profile,
        )
        return "", ""

    student_id = profile.get("id")
    class_id = profile.get("class_id")

    if not isinstance(student_id, str) or not student_id:
        logger.warning("get_profile(): invalid student id. Profile: %s", profile)
        return "", ""

    if not isinstance(class_id, str) or not class_id:
        logger.warning("get_profile(): invalid class id. Profile: %s", profile)
        return "", ""

    return student_id, class_id


def _parse_api_datetime(value: object) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError(f"invalid datetime value: {value}")

    try:
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f%z")
    except ValueError:
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S%z")

    return parsed.astimezone(timezone.utc)


async def get_moods(access_token: str, day: date) -> list[Mood]:
    if not access_token:
        logger.warning("get_moods(): empty access token")
        return []

    url = (f"https://app.xn----8sbivqdhdes5ni.xn--p1ai/rest/v1/mood_logs?"
           f"select=id%2Cstudent_id%2Cmood%2Cscore%2Ccreated_at%2Clocal_date%2Cprofiles%21mood_logs_student_id_fkey%28full_name%29%2Cclasses%21mood_logs_class_id_fkey%28name%29&"
           f"local_date=gte.{day.strftime('%Y-%m-%d')}&"
           f"order=created_at.asc")

    js = await http_client.get(url, access_token)
    if not isinstance(js, list):
        logger.warning(
            "get_moods(): empty or invalid response. Token: %s. Response: %s",
            access_token,
            js,
        )
        return []

    result = []
    for i, item in enumerate(js):
        if not isinstance(item, dict):
            logger.warning("get_moods(): skip invalid mood record %s. Item: %s", i, item)
            continue

        try:
            classes = item.get("classes")
            profiles = item.get("profiles")

            if not isinstance(classes, dict):
                raise ValueError("invalid classes field")

            if not isinstance(profiles, dict):
                raise ValueError("invalid profiles field")

            mood = Mood(
                classname=classes["name"],
                type=MoodType(item["mood"]),
                id=item["id"],
                score=item["score"],
                profile=profiles["full_name"],
                student_id=item["student_id"],
                created_at=_parse_api_datetime(item.get("created_at")),
                local_date=datetime.strptime(item["local_date"], "%Y-%m-%d").date(),
            )
            result.append(mood)
        except Exception as e:
            logger.warning(
                "get_moods(): skip invalid mood record %s. Error: %s. Item: %s",
                i,
                e,
                item,
            )

    return result


async def send_mood(access_token: str, student_id: str, class_id: str, mood: Mood) -> bool:
    if not access_token:
        logger.warning("send_mood(): empty access token")
        return False

    if not student_id or not class_id:
        logger.warning(
            "send_mood(): empty student_id or class_id. student_id: %s, class_id: %s",
            student_id,
            class_id,
        )
        return False

    url = "https://app.xn----8sbivqdhdes5ni.xn--p1ai/rest/v1/mood_logs?on_conflict=student_id%2Clocal_date"

    body = {
        "student_id": student_id,
        "class_id": class_id,
        "mood": mood.type.value,
        "score": 5,
        "note": None,
        "local_date": mood.local_date.strftime("%Y-%m-%d"),
    }

    js = await http_client.post(url, access_token, body)
    if js is None:
        logger.warning("send_mood(): empty or invalid response for token %s", access_token)
        return False

    if isinstance(js, dict) and js.get("error"):
        logger.warning("send_mood(): API returned error. Token: %s. Response: %s", access_token, js)
        return False

    logger.info("send_mood(): mood sent. Token: %s, Type: %s", access_token, mood.type)
    return True
