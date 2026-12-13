"""Singleton deseni: uygulama genelinde tek veritabanı yöneticisi."""
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings


class DatabaseManager:
    """SQLite motorunu (engine) tek örnek olarak yönetir.

    Neden Singleton? Her istekte yeni motor oluşturmak bağlantı havuzunu çoğaltır
    ve SQLite üzerinde kilit çakışmalarını artırır. Çift kontrollü kilitleme ile
    çoklu iş parçacığında da yalnızca bir örnek oluşur.
    """

    _instance: "DatabaseManager | None" = None
    _lock = threading.Lock()

    def __new__(cls, database_path: Path | None = None) -> "DatabaseManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialize(database_path or settings.database_path)
                    cls._instance = instance
        return cls._instance

    def _initialize(self, database_path: Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(
            f"sqlite:///{self.database_path.as_posix()}",
            connect_args={"check_same_thread": False, "timeout": 15},
        )
        event.listen(self.engine, "connect", self._apply_pragmas)

    @staticmethod
    def _apply_pragmas(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

    def create_tables(self) -> None:
        from app.models import entities  # noqa: F401  (tabloları metadata'ya kaydeder)

        SQLModel.metadata.create_all(self.engine)

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Hata durumunda geri alınan bir veritabanı oturumu açar."""
        session = Session(self.engine, expire_on_commit=False)
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @classmethod
    def reset_instance(cls) -> None:
        """Testlerin temiz bir veritabanıyla başlayabilmesi için örneği sıfırlar."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.engine.dispose()
                cls._instance = None
