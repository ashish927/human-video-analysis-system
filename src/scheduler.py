from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.cron import CronTrigger

jobstores = {
    'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')
}

background_scheduler = BackgroundScheduler(jobstores=jobstores)


def start():
    background_scheduler.start()


def shutdown():
    background_scheduler.shutdown()


def add_background_jobs(request_meta_data, job_name, *params):
    background_scheduler.add_job(
        job_name,
        args=params,
        trigger=CronTrigger.from_crontab("* * * * * "),
        id=str(request_meta_data['request_id'] + "_" + request_meta_data['session_id']) + "_" + str(job_name.__name__)
    )


def remove_background_jobs(request_meta_data, *jobs_name):
    for job_name in jobs_name:
        background_scheduler.remove_job(
            str(request_meta_data['request_id'] + "_" + request_meta_data['session_id']) + "_" + str(job_name.__name__)
        )
