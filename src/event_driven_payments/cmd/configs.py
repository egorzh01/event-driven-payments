from __future__ import annotations

from functools import cached_property
from typing import Literal

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings


class BaseConfig(BaseSettings):
    model_config = {
        "arbitrary_types_allowed": True,
    }
    mode: Literal["DEV", "TEST", "PROD"] = Field(
        default="DEV",
        validation_alias="MODE",
    )


class PostgresConfig(BaseSettings):
    host: str = Field(
        default="localhost",
        validation_alias="POSTGRES_HOST",
    )
    port: int = Field(
        default=5432,
        validation_alias="POSTGRES_PORT",
    )
    user: str = Field(
        default="postgres",
        validation_alias="POSTGRES_USER",
    )
    password: str = Field(
        default="postgres",
        validation_alias="POSTGRES_PASSWORD",
    )
    db_name: str = Field(
        default="postgres",
        validation_alias="POSTGRES_DB",
    )

    @cached_property
    def dsn(self) -> PostgresDsn:
        return PostgresDsn(
            f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.db_name}",
        )


class RabbitMQConfig(BaseSettings):
    host: str = Field(
        default="localhost",
        validation_alias="RABBITMQ_HOST",
    )
    port: int = Field(
        default=5672,
        validation_alias="RABBITMQ_PORT",
    )
    username: str = Field(
        default="guest",
        validation_alias="RABBITMQ_USERNAME",
    )
    password: str = Field(
        default="guest",
        validation_alias="RABBITMQ_PASSWORD",
    )


class ApiConfig(BaseSettings):
    base: BaseConfig = BaseConfig()
    postgres: PostgresConfig = PostgresConfig()


class OutboxProcessorConfig(BaseSettings):
    base: BaseConfig = BaseConfig()
    rabbitmq: RabbitMQConfig = RabbitMQConfig()
    postgres: PostgresConfig = PostgresConfig()


class ConsumerConfig(BaseSettings):
    base: BaseConfig = BaseConfig()
    rabbitmq: RabbitMQConfig = RabbitMQConfig()
    postgres: PostgresConfig = PostgresConfig()
