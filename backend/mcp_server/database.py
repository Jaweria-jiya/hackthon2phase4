"""Database session management for MCP server.

This module provides async database session management with connection pooling
for stateless tool execution.
"""
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy.pool import NullPool
from sqlmodel.ext.asyncio.session import AsyncSession
from app.config import settings

logger = logging.getLogger(__name__)

# Create async engine with connection pooling
# Using NullPool for MCP server to ensure clean session lifecycle per tool call
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    echo=False,
    poolclass=NullPool,  # No connection pooling - new connection per session
    future=True
)


async def get_session() -> AsyncSession:
    """
    Create a new database session.

    This function creates a new AsyncSession for each tool call,
    ensuring stateless execution with no shared state between calls.

    Returns:
        AsyncSession: New database session

    Usage:
        async with get_session() as session:
            # Perform database operations
            pass
    """
    return AsyncSession(engine, expire_on_commit=False)


async def close_engine():
    """
    Close the database engine and all connections.

    This should be called when shutting down the MCP server.
    """
    await engine.dispose()
    logger.info("Database engine closed")


# Connection pool monitoring
def get_pool_status() -> dict:
    """
    Get current connection pool status.

    Returns:
        dict: Pool statistics including size and active connections
    """
    pool = engine.pool
    return {
        "pool_size": pool.size() if hasattr(pool, 'size') else 0,
        "checked_in": pool.checkedin() if hasattr(pool, 'checkedin') else 0,
        "checked_out": pool.checkedout() if hasattr(pool, 'checkedout') else 0,
        "overflow": pool.overflow() if hasattr(pool, 'overflow') else 0,
        "pool_class": pool.__class__.__name__
    }
