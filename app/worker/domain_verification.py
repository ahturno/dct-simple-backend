from warnings import deprecated

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Domain
from app.models.enum import DomainVerificationStatus
from app.services.domain import DomainService
from app.utils import current_millis


class DomainVerificationWorker:
    def __init__(self, interval_minutes: int = 5):
        self.interval_minutes = interval_minutes
        self.scheduler = BackgroundScheduler(timezone="UTC")
        self._started = False

    def start(self):
        """
        Start scheduler only once.
        """
        if self._started:
            return

        self.scheduler.add_job(
            self.run,
            trigger="interval",
            minutes=self.interval_minutes,
            id="dns_verification_worker",
            replace_existing=True,
            max_instances=1,  # prevents overlapping runs
            coalesce=True,  # merge missed runs
        )

        self.scheduler.start()
        self._started = True

    def shutdown(self):
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

    def run(self):
        """
        Actual job logic
        """
        db: Session = SessionLocal()
        try:
            cutoff = current_millis() - (48 * 60 * 60 * 1000)

            domains = db.query(Domain).filter(Domain.verification_status == DomainVerificationStatus.PENDING, Domain.created_at >= cutoff).all()

            if not domains:
                return

            service = DomainService(db)

            for domain in domains:
                service.verify_domain(domain=domain)

        except Exception as e:
            pass
        finally:
            db.close()
