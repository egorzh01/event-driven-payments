from __future__ import annotations

from collections.abc import AsyncIterable

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from event_driven_payments.application.interfaces import (
    IEventBus,
    IPaymentRepository,
    ITransactionManager,
)
from event_driven_payments.application.usecases.create_payment import CreatePaymentUC
from event_driven_payments.cmd.configs import (
    PostgresConfig,
)
from event_driven_payments.infrastructure.sqlalchemy.transaction_manager import (
    TransactionManager,
)
from event_driven_payments.presentation.api.presenters.interfaces import (
    IPaymentReadRepository,
)
from event_driven_payments.presentation.api.presenters.payment import PaymentPresenter


class SQLAlchemyProvider(Provider):
    scope = Scope.APP

    @provide
    async def engine(self, cfg: PostgresConfig) -> AsyncIterable[AsyncEngine]:
        engine = create_async_engine(
            url=str(cfg.dsn),
            echo=False,
            query_cache_size=1200,
            pool_size=20,
            max_overflow=200,
        )
        try:
            yield engine
        finally:
            await engine.dispose()

    @provide
    def db_session_factory(
        self,
        engine: AsyncEngine,
    ) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(
            bind=engine,
            expire_on_commit=False,
        )

    @provide(scope=Scope.REQUEST)
    async def db_session(
        self,
        db_session_factory: async_sessionmaker[AsyncSession],
    ) -> AsyncIterable[AsyncSession]:
        async with db_session_factory() as session:
            yield session

    @provide(scope=Scope.REQUEST)
    async def transaction_manager(
        self,
        db_session: AsyncSession,
    ) -> ITransactionManager:
        return TransactionManager(
            db_session=db_session,
        )


class RepositoriesProvider(Provider):
    scope = Scope.REQUEST


class UseCasesProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def create_payment_uc(
        self,
        transaction_manager: ITransactionManager,
        profile_repo: IPaymentRepository,
        event_bus: IEventBus,
    ) -> CreatePaymentUC:
        return CreatePaymentUC(
            transaction_manager=transaction_manager,
            payment_repo=profile_repo,
            event_bus=event_bus,
        )


class PresentersProvider(Provider):
    scope = Scope.REQUEST

    @provide
    async def payment_presenter(
        self,
        payment_repo: IPaymentReadRepository,
    ) -> PaymentPresenter:
        return PaymentPresenter(payment_repo=payment_repo)
