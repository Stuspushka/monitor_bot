import aiohttp, time
from .repositories import add_check, get_site
from sqlalchemy.ext.asyncio import AsyncSession

async def check_site_once(session: AsyncSession, bot, site_id: int):
    site = await get_site(session, site_id)
    if not site or not site.is_active:
        return
    url = site.url
    timeout = aiohttp.ClientTimeout(total=15)
    status_code = None
    response_time_ms = None
    try:
        start = time.monotonic()
        async with aiohttp.ClientSession(timeout=timeout) as client:
            async with client.get(url) as resp:
                status_code = resp.status
                elapsed = time.monotonic() - start
                response_time_ms = elapsed * 1000
    except Exception:
        status_code = None
        response_time_ms = None
    chk = await add_check(session, site_id, status_code, response_time_ms)
    prev = site.last_status_code
    was_up = prev is not None and prev < 400
    now_up = status_code is not None and status_code < 400
    if was_up and not now_up:
        text = f"❌ Ваш сайт <{site.url}> недоступен (код: {status_code})."
        try: await bot.send_message(site.user_id, text)
        except Exception: pass
    elif not was_up and now_up:
        text = f"✅ Ваш сайт <{site.url}> восстановлен (код: {status_code})."
        try: await bot.send_message(site.user_id, text)
        except Exception: pass
    return chk
