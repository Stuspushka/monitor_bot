from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from .db import AsyncSessionLocal

class MonitorScheduler:
    def __init__(self, bot):
        self.scheduler = AsyncIOScheduler()
        self.bot = bot

    def start(self):
        self.scheduler.start()

    def shutdown(self):
        try: self.scheduler.shutdown(wait=False)
        except Exception: pass

    def add_job_for_site(self, site):
        job_id = f"site_{site.id}"
        try: self.scheduler.remove_job(job_id)
        except Exception: pass
        self.scheduler.add_job(
            func=self._job_wrapper,
            trigger=IntervalTrigger(seconds=site.interval_seconds),
            args=[site.id],
            id=job_id,
            max_instances=1,
            coalesce=True,
            replace_existing=True,
        )

    def remove_job(self, site_id):
        job_id = f"site_{site_id}"
        try: self.scheduler.remove_job(job_id)
        except Exception: pass

    async def _job_wrapper(self, site_id: int):
        async with AsyncSessionLocal() as session:
            from .services import check_site_once
            await check_site_once(session, self.bot, site_id)

    async def load_existing(self):
        async with AsyncSessionLocal() as session:
            res = await session.execute("SELECT id, interval_seconds FROM sites WHERE is_active = 1")
            rows = res.fetchall()
            for r in rows:
                site = type("S", (), {"id": r[0], "interval_seconds": r[1]})
                self.add_job_for_site(site)
