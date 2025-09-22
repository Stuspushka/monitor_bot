from sqlalchemy.future import select
from .models import Site, Check
from sqlalchemy import delete

async def add_site(session, user_id: int, url: str, interval_seconds: int) -> Site:
    site = Site(user_id=user_id, url=url, interval_seconds=interval_seconds)
    session.add(site)
    await session.commit()
    await session.refresh(site)
    return site

async def get_site(session, site_id: int) -> Site | None:
    res = await session.execute(select(Site).where(Site.id == site_id))
    return res.scalars().first()

async def list_user_sites(session, user_id: int):
    res = await session.execute(select(Site).where(Site.user_id == user_id))
    return res.scalars().all()

async def delete_site(session, site_id: int):
    await session.execute(delete(Site).where(Site.id == site_id))
    await session.commit()

async def add_check(session, site_id: int, status_code: int | None, response_time_ms: float | None):
    chk = Check(site_id=site_id, status_code=status_code, response_time_ms=response_time_ms)
    session.add(chk)
    site = await get_site(session, site_id)
    from datetime import datetime
    site.last_checked_at = datetime.now()
    site.last_status_code = status_code
    await session.commit()
    await session.refresh(chk)
    return chk

async def get_checks_for_site(session, site_id: int, since):
    res = await session.execute(select(Check).where(Check.site_id==site_id, Check.checked_at >= since).order_by(Check.checked_at))
    return res.scalars().all()
