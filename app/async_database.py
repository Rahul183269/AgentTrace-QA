
import asyncio
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.database import SessionLocal


def _execute_database_operation(
    operation: Callable[..., Any],
    *args: Any,
    **kwargs: Any,
) -> Any:
    """Execute a synchronous database operation in a worker thread."""

    db: Session = SessionLocal()

    try:
        return operation(db, *args, **kwargs)
    finally:
        db.close()


async def run_db_operation(
    operation: Callable[..., Any],
    *args: Any,
    **kwargs: Any,
) -> Any:
    """Run a database operation without blocking the event loop."""

    return await asyncio.to_thread(
        _execute_database_operation,
        operation,
        *args,
        **kwargs,
    )
