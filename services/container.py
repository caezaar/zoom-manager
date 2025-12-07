from database.database import SessionLocal
from database.repositories import (
    AuthRepository,
    EmployeeRepository,
    OrderRepository,
    FinanceRepository,
    SettingsRepository,
    PaymentRepository,
    GiftRepository,
    ServiceRepository,
)
from services.booking_service import BookingService
from services.finance_service import FinanceService
from services.gift_service import GiftService
from services.employee_service import EmployeeService
from services.settings_service import SettingsService
from services.auth_service import AuthService
from services.notification_service import NotificationService
from services.file_transfer_service import FileTransferService
from services.network_provider import SocketNetworkProvider
from services.time_service import TimeService


class ServiceContainer:
    def __init__(self, db_session=None):
        """
        Initialize the container.
        If db_session is provided, it uses it (Scoped mode).
        If not, it creates a new main session (Main App mode).
        """
        self.db_session = db_session if db_session else SessionLocal()
        self.is_scoped = db_session is not None

        # Repositories
        self.auth_repo = AuthRepository(self.db_session)
        self.emp_repo = EmployeeRepository(self.db_session)
        self.order_repo = OrderRepository(self.db_session)
        self.settings_repo = SettingsRepository(self.db_session)
        self.finance_repo = FinanceRepository(self.db_session)
        self.payment_repo = PaymentRepository(self.db_session)
        self.gift_repo = GiftRepository(self.db_session)
        self.service_repo = ServiceRepository(self.db_session)

        # Services
        self.time_service = TimeService()
        self.booking_service = BookingService(
            self.order_repo, self.payment_repo, self.time_service, self.service_repo
        )
        self.finance_service = FinanceService(
            self.payment_repo, self.order_repo, self.finance_repo, self.time_service
        )
        self.gift_service = GiftService(self.gift_repo)
        self.employee_service = EmployeeService(self.emp_repo)
        self.settings_service = SettingsService(self.settings_repo)
        self.auth_service = AuthService(self.auth_repo)

        # Network Services (Singletons usually, but here instantiated per container if needed)
        # Note: Network services usually don't need DB, so they can be shared.
        # For simplicity in this refactor, we'll instantiate them here but ideally they should be singletons passed in.
        # We will handle them in MainWindow and pass them if needed, or instantiate here.
        # Since they are stateful (sockets), we should probably NOT re-instantiate them in scoped containers.
        self.net_provider = None
        self.notif_service = None
        self.file_transfer_service = None

    def init_network_services(self):
        """Initialize network services. Should only be called on the main container."""
        self.net_provider = SocketNetworkProvider()
        self.file_transfer_service = FileTransferService(self.net_provider)
        self.notif_service = NotificationService(
            self.net_provider, self.settings_service
        )

    def create_scope(self):
        """
        Creates a new independent ServiceContainer with its own Database Session.
        Useful for Threads.
        """
        new_session = SessionLocal()
        return ServiceContainer(db_session=new_session)

    def close(self):
        """Close the database session."""
        self.db_session.close()
