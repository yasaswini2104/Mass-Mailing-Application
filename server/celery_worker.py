from app import create_app
from celery import Celery
from celery.schedules import crontab

# Create a Flask app instance for the Celery worker
flask_app = create_app()

# Create a Celery instance
celery = Celery(flask_app.import_name, broker=flask_app.config['REDIS_URL'])
celery.conf.update(flask_app.config)

# This class ensures that tasks are executed within the Flask application context
class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)

celery.Task = ContextTask

# Optional: Example of a scheduled task (Celery Beat)
# We will use this later for sending scheduled campaigns.
# @celery.on_after_configure.connect
# def setup_periodic_tasks(sender, **kwargs):
#     # Executes every minute
#     sender.add_periodic_task(60.0, periodic_task_example.s('hello'), name='add every 60')

# @celery.task
# def periodic_task_example(arg):
#     print(f"Periodic task running with arg: {arg}")