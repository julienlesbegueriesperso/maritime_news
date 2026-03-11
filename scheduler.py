import asyncio

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from config import SCHEDULE_HOUR, SCHEDULE_MINUTE
from converter import convert_md_to_pdf
from report_generator import generate_daily_report


def job_wrapper():
    md_path = asyncio.run(generate_daily_report())
    pdf_path = convert_md_to_pdf(md_path)
    return md_path, pdf_path


def setup_scheduler():
    scheduler = BlockingScheduler()
    trigger = CronTrigger(hour=SCHEDULE_HOUR, minute=SCHEDULE_MINUTE)
    scheduler.add_job(job_wrapper, trigger, id="daily_report")
    return scheduler


def start_scheduler():
    scheduler = setup_scheduler()
    scheduler.start()
