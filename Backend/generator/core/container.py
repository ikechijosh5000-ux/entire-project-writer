"""
generator/core/container.py

Lightweight Dependency Injection (DI) Container.

This module centralizes application dependency creation and lifetime
management. It replaces scattered global calls such as:

    get_settings()
    get_logger()
    LLMFactory.create()

with explicit dependency registration and resolution.

Supported lifetimes
-------------------
- Singleton
- Transient
- Factory

The container should be initialized once during application startup.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum
from typing import Any, TypeVar

T = TypeVar("T")


# =============================================================================
# SERVICE LIFETIME
# =============================================================================


class ServiceLifetime(str, Enum):
    """Supported service lifetimes."""

    SINGLETON = "singleton"

    TRANSIENT = "transient"

    FACTORY = "factory"


# =============================================================================
# SERVICE DESCRIPTOR
# =============================================================================


class ServiceDescriptor:
    """
    Describes how a service should be created.
    """

    def __init__(
        self,
        *,
        lifetime: ServiceLifetime,
        implementation: Callable[..., Any],
    ) -> None:

        self.lifetime = lifetime

        self.implementation = implementation

        self.instance: Any | None = None


# =============================================================================
# CONTAINER
# =============================================================================


class Container:
    """
    Lightweight Dependency Injection Container.
    """

    def __init__(self) -> None:

        self._services: dict[type[Any], ServiceDescriptor] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register_singleton(
        self,
        interface: type[T],
        implementation: Callable[..., T],
    ) -> None:
        """
        Register a singleton service.
        """

        self._services[interface] = ServiceDescriptor(
            lifetime=ServiceLifetime.SINGLETON,
            implementation=implementation,
        )

    def register_transient(
        self,
        interface: type[T],
        implementation: Callable[..., T],
    ) -> None:
        """
        Register a transient service.
        """

        self._services[interface] = ServiceDescriptor(
            lifetime=ServiceLifetime.TRANSIENT,
            implementation=implementation,
        )

    def register_factory(
        self,
        interface: type[T],
        factory: Callable[..., T],
    ) -> None:
        """
        Register a factory service.
        """

        self._services[interface] = ServiceDescriptor(
            lifetime=ServiceLifetime.FACTORY,
            implementation=factory,
        )

    # ------------------------------------------------------------------
    # Resolution
    # ------------------------------------------------------------------

    def resolve(
        self,
        interface: type[T],
    ) -> T:
        """
        Resolve a service.
        """

        descriptor = self._services.get(interface)

        if descriptor is None:
            raise LookupError(f"Service not registered: {interface.__name__}")

        if descriptor.lifetime is ServiceLifetime.SINGLETON:
            if descriptor.instance is None:
                descriptor.instance = descriptor.implementation()

            return descriptor.instance

        if descriptor.lifetime is ServiceLifetime.TRANSIENT:
            return descriptor.implementation()

        return descriptor.implementation()

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def is_registered(
        self,
        interface: type[Any],
    ) -> bool:
        """
        Check if a service is registered.
        """

        return interface in self._services

    def clear(self) -> None:
        """
        Remove all registrations.

        Useful during testing.
        """

        self._services.clear()
