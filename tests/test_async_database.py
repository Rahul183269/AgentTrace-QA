
import asyncio
import threading
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.async_database as async_database


def test_async_database_operation(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    monkeypatch.setattr(
        async_database,
        "SessionLocal",
        TestSessionLocal,
    )

    def database_operation(db):
        return db.execute(
            text("SELECT 42")
        ).scalar_one()

    result = asyncio.run(
        async_database.run_db_operation(
            database_operation
        )
    )

    assert result == 42

    engine.dispose()


def test_async_database_operation_propagates_errors(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestSessionLocal = sessionmaker(bind=engine)

    monkeypatch.setattr(
        async_database,
        "SessionLocal",
        TestSessionLocal,
    )

    def failing_operation(db):
        raise ValueError("Database operation failed")

    try:
        asyncio.run(
            async_database.run_db_operation(
                failing_operation
            )
        )
    except ValueError as error:
        assert str(error) == "Database operation failed"
    else:
        raise AssertionError("Expected ValueError")

    engine.dispose()


def test_async_database_operation_does_not_block_event_loop(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestSessionLocal = sessionmaker(bind=engine)

    monkeypatch.setattr(
        async_database,
        "SessionLocal",
        TestSessionLocal,
    )

    operation_started = threading.Event()
    release_operation = threading.Event()

    def slow_database_operation(db):
        operation_started.set()
        release_operation.wait(timeout=5)
        return "completed"

    async def run_test():
        task = asyncio.create_task(
            async_database.run_db_operation(
                slow_database_operation
            )
        )

        try:
            # Wait asynchronously for the worker thread to start.
            for _ in range(100):
                if operation_started.is_set():
                    break
                await asyncio.sleep(0.01)

            assert operation_started.is_set()

            # The event loop remains responsive.
            await asyncio.sleep(0.05)

            assert not task.done()

            release_operation.set()

            return await task

        finally:
            release_operation.set()

    result = asyncio.run(run_test())

    assert result == "completed"

    engine.dispose()