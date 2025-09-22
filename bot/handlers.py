from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from datetime import datetime, timedelta
from .utils import normalize_url
from .db import AsyncSessionLocal
from .repositories import add_site, list_user_sites, delete_site, get_checks_for_site

router = Router()

class AddSiteState(StatesGroup):
    url = State()
    interval = State()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я монитор-бот. /add — добавить сайт, /list — список сайтов, /stats <id> — статистика")

@router.message(Command("add"))
async def cmd_add(message: types.Message, state: FSMContext):
    await state.set_state(AddSiteState.url)
    await message.answer("Отправьте URL сайта (например: example.com)")

@router.message(AddSiteState.url)
async def process_url(message: types.Message, state: FSMContext):
    url = normalize_url(message.text)
    if not url:
        await message.answer("Неверный URL. Попробуйте ещё раз.")
        return
    await state.update_data(url=url)
    await state.set_state(AddSiteState.interval)
    await message.answer("Интервал проверки в секундах (например: 60)")

@router.message(AddSiteState.interval)
async def process_interval(message: types.Message, state: FSMContext, scheduler):
    try:
        interval = int(message.text)
        if interval < 10:
            await message.answer("Слишком маленький интервал (минимум 10 сек).")
            return
    except ValueError:
        await message.answer("Введите целое число (секунды).")
        return
    data = await state.get_data()
    url = data["url"]
    user_id = message.from_user.id
    async with AsyncSessionLocal() as session:
        site = await add_site(session, user_id, url, interval)
    scheduler.add_job_for_site(site)
    await state.clear()
    await message.answer(f"Сайт добавлен: {site.url} (id={site.id}), интервал {site.interval_seconds}s")

@router.message(Command("list"))
async def cmd_list(message: types.Message):
    user_id = message.from_user.id
    async with AsyncSessionLocal() as session:
        sites = await list_user_sites(session, user_id)
    if not sites:
        await message.answer("У вас нет добавленных сайтов.")
        return
    text = "Ваши сайты:\n"
    for s in sites:
        text += f"- id={s.id} {s.url} (интервал {s.interval_seconds}s) active={s.is_active}\n"
    await message.answer(text)

@router.message(Command("delete"))
async def cmd_delete(message: types.Message):
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Используйте: /delete <site_id>")
        return
    try:
        site_id = int(parts[1])
    except ValueError:
        await message.answer("Неверный id.")
        return
    async with AsyncSessionLocal() as session:
        await delete_site(session, site_id)
    await message.answer(f"Сайт {site_id} удалён.")

@router.message(Command("stats"))
async def cmd_stats(message: types.Message):
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Используйте: /stats <site_id>")
        return
    try:
        site_id = int(parts[1])
    except ValueError:
        await message.answer("Неверный id.")
        return
    async with AsyncSessionLocal() as session:
        since = datetime.utcnow() - timedelta(days=7)
        checks = await get_checks_for_site(session, site_id, since)
    if not checks:
        await message.answer("Нет данных за последние 7 дней.")
        return
    total = len(checks)
    up = sum(1 for c in checks if c.status_code is not None and c.status_code < 400)
    avg_resp = sum((c.response_time_ms or 0) for c in checks) / total
    uptime = up / total * 100
    await message.answer(f"Статистика за 7 дней:\nuptime: {uptime:.2f}%\nchecks: {total}\navg response: {avg_resp:.0f} ms")
