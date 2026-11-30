
import json
import logging
import os
import queue
import threading
import urllib.request

from fastapi import FastAPI, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import create_engine, Boolean, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

# Configure the standard Python logger.
# INFO messages and above will be recorded.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

logger = logging.getLogger("task-manager")


# --------------------------------------------------
# Splunk HEC logging handler
# --------------------------------------------------

class SplunkHECHandler(logging.Handler):
    """
    Sends application log events to Splunk using HTTP Event Collector (HEC).

    A background thread handles log delivery so API requests do not
    have to wait for Splunk to respond.
    """

    def __init__(self, url, token):
        super().__init__()

        self.url = url
        self.token = token

        # Use a bounded queue to temporarily store log events.
        # The maximum size prevents unlimited memory usage.
        self.log_queue = queue.Queue(maxsize=1000)

        # Start a background worker to send queued events to Splunk.
        self.worker = threading.Thread(
            target=self._send_logs,
            daemon=True
        )
        self.worker.start()

    def emit(self, record):
        """
        Format a log record as a Splunk HEC JSON event
        and add it to the queue without blocking the application.
        """
        try:
            event = {
                "event": {
                    "message": self.format(record),
                    "level": record.levelname,
                    "logger": record.name
                },
                "sourcetype": "_json"
            }

            # Add the event immediately.
            # If the queue is full, the event is discarded.
            self.log_queue.put_nowait(event)

        except Exception:
            # Logging failures must not interrupt the application.
            pass

    def _send_logs(self):
        """
        Continuously send queued log events to Splunk HEC.
        Network requests run in the background.
        """
        while True:
            event = self.log_queue.get()

            try:
                # Convert the event into JSON before sending it to Splunk.
                data = json.dumps(event).encode("utf-8")

                # Create an authenticated HTTP POST request.
                request = urllib.request.Request(
                    self.url,
                    data=data,
                    headers={
                        "Authorization": f"Splunk {self.token}",
                        "Content-Type": "application/json"
                    },
                    method="POST"
                )

                with urllib.request.urlopen(request, timeout=2):
                    pass

            except Exception as exc:
                # Splunk being unavailable must not crash the API.
                # Failed events are not retried in this simple implementation.
                print(
                    f"Splunk HEC error: {type(exc).__name__}: {exc}",
                    flush=True
                )

            finally:
                # Mark the queue item as processed.
                self.log_queue.task_done()


# --------------------------------------------------
# Configure Splunk HEC logging
# --------------------------------------------------

# Read the HEC token from an environment variable.
# Never hardcode authentication tokens in the source code.
SPLUNK_HEC_TOKEN = os.getenv("SPLUNK_HEC_TOKEN")

# Only enable Splunk logging when a token is available.
# Without a token, the application's normal logging continues to work.
if SPLUNK_HEC_TOKEN:
    splunk_handler = SplunkHECHandler(
        url=os.getenv(
            "SPLUNK_HEC_URL",
            "http://localhost:8088/services/collector/event"
        ),
        token=SPLUNK_HEC_TOKEN
    )

    # Connect the Splunk handler to the application logger.
    logger.addHandler(splunk_handler)


# --------------------------------------------------
# Database configuration
# --------------------------------------------------

# Read the database connection string from the environment.
# Use a local SQLite database by default.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./tasks.db"
)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Configure SQLAlchemy database sessions.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Provide a database session to API endpoints.
# Always close the session after the request is completed.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# Database models
# --------------------------------------------------

class Base(DeclarativeBase):
    pass


class Task(Base):
    # Define the database table and its columns.
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(title="Task Manager API")


# Log incoming HTTP requests and their response status.
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(
        "Request started: method=%s path=%s",
        request.method,
        request.url.path
    )

    response = await call_next(request)

    logger.info(
        "Request completed: method=%s path=%s status_code=%s",
        request.method,
        request.url.path,
        response.status_code
    )

    return response


# --------------------------------------------------
# API request models
# --------------------------------------------------

# Define the expected data when creating a task.
class TaskCreate(BaseModel):
    title: str
    completed: bool = False


# --------------------------------------------------
# API endpoints
# --------------------------------------------------

# Health check endpoint.
@app.get("/health")
def health_check():
    logger.info("Health check requested")
    return {"status": "healthy"}


# Create a new task.
@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = Task(
        title=task.title,
        completed=task.completed
    )

    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    logger.info("Task created: task_id=%s", db_task.id)

    return {
        "id": db_task.id,
        "title": db_task.title,
        "completed": db_task.completed
    }


# Retrieve all tasks.
@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    logger.info("Tasks retrieved: count=%s", len(tasks))
    return tasks


# Create database tables if they do not already exist.
Base.metadata.create_all(bind=engine)


# Delete a task using its ID.
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        logger.warning("Task not found: task_id=%s", task_id)
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    logger.info("Task deleted: task_id=%s", task_id)

    return {"message": "Task deleted successfully"}



