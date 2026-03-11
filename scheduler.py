from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import asyncio

import config
from report_generator import generate_daily_report


scheduler = AsyncIOScheduler()


def job_wrapper():
    asyncio.run(generate_daily_report())


def setup_scheduler():
    trigger = CronTrigger(
        hour=config.SCHEDULE_HOUR,
        minute=config.SCHEDULE_MINUTE
    )
    scheduler.add_job(job_wrapper, trigger, id="daily_report")
    return scheduler


def start_scheduler():
    scheduler = setup_scheduler()
    scheduler.start()
    return scheduler
