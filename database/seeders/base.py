"""
Base seeder class.
"""
from abc import ABC, abstractmethod
from sqlalchemy.ext.asyncio import AsyncSession


class BaseSeeder(ABC):
    """Base class for all seeders."""

    def __init__(self, session: AsyncSession):
        """
        Initialize seeder.

        Args:
            session: Database session
        """
        self.session = session

    @abstractmethod
    async def seed(self) -> any:
        """
        Seed database with data.

        Returns:
            Created objects (list or dict)
        """
        pass

    async def clear(self) -> None:
        """
        Clear seeded data (optional implementation).
        """
        pass

    def log(self, message: str) -> None:
        """
        Log message.

        Args:
            message: Message to log
        """
        print(f"[{self.__class__.__name__}] {message}")

