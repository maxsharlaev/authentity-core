"""
Repository for token operations.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import Token
from repositories.base import BaseRepository


class TokenRepository(BaseRepository[Token]):
    """Repository for token operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Token, session)

    async def get_by_token(self, token: str) -> Optional[Token]:
        """
        Get token by value.

        Args:
            token: Token value

        Returns:
            Token or None
        """
        return await self.first(Token.token == token)

    async def get_by_user_to_project_id(self, user_to_project_id: UUID) -> List[Token]:
        """
        Get all tokens for user_to_project relationship.

        Args:
            user_to_project_id: user_to_project relationship ID

        Returns:
            List of tokens
        """
        return await self.filter(Token.user_to_project_id == user_to_project_id)

    async def delete_expired(self) -> int:
        """
        Delete all expired tokens (optimized with bulk delete).

        Returns:
            Number of deleted tokens
        """
        from sqlalchemy import delete
        
        # Bulk delete instead of N individual deletes
        result = await self.session.execute(
            delete(Token).filter(Token.expires_at < datetime.utcnow())
        )
        count = result.rowcount
        
        if count > 0:
            await self.session.commit()

        return count

    async def is_valid(self, token: str) -> bool:
        """
        Check token validity.

        Args:
            token: Token value

        Returns:
            True if token is valid
        """
        token_obj = await self.get_by_token(token)
        if not token_obj:
            return False

        if token_obj.expires_at < datetime.utcnow():
            # Delete expired token
            self.session.delete(token_obj)
            await self.session.commit()
            return False

        return True
