"""
generator/domain/models/architecture.py

Domain model representing the complete backend architecture.

This model is produced by the Architecture Planner and becomes the
foundation for blueprint generation, dependency planning, file
generation, validation, and review.

Nothing should be generated without an ArchitecturePlan.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# ENUMS
# =============================================================================


class ProjectType(StrEnum):
    REST_API = "rest_api"
    GRAPHQL = "graphql"
    MICROSERVICE = "microservice"
    CLI = "cli"
    WEBSOCKET = "websocket"


class Framework(StrEnum):
    FASTAPI = "fastapi"
    FLASK = "flask"
    DJANGO = "django"


class Database(StrEnum):
    POSTGRES = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"
    MONGODB = "mongodb"
    REDIS = "redis"


class AuthenticationType(StrEnum):
    JWT = "jwt"
    SESSION = "session"
    OAUTH2 = "oauth2"
    API_KEY = "api_key"
    NONE = "none"


# =============================================================================
# SUPPORTING MODELS
# =============================================================================


class SecurityPlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    authentication: AuthenticationType

    authorization: bool = True

    cors: bool = True

    csrf: bool = False

    rate_limiting: bool = True

    input_validation: bool = True

    password_hashing: bool = True

    audit_logging: bool = True


class DatabasePlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    engine: Database

    orm: str

    migration_tool: str

    connection_pooling: bool = True


class TestingPlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    framework: str = "pytest"

    unit_tests: bool = True

    integration_tests: bool = True

    api_tests: bool = True

    coverage_target: int = Field(
        default=90,
        ge=0,
        le=100,
    )


class DeploymentPlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    docker: bool = True

    docker_compose: bool = True

    ci_cd: bool = True

    github_actions: bool = True


# =============================================================================
# MAIN MODEL
# =============================================================================


class ArchitecturePlan(BaseModel):
    """
    Complete architecture definition.

    This object is the single source of truth describing how the project
    should be structured.
    """

    model_config = ConfigDict(
        validate_assignment=True,
    )

    # ---------------------------------------------------------
    # Identity
    # ---------------------------------------------------------

    project_name: str

    description: str

    project_type: ProjectType

    framework: Framework

    python_version: str = "3.13"

    # ---------------------------------------------------------
    # Database
    # ---------------------------------------------------------

    database: DatabasePlan

    # ---------------------------------------------------------
    # Security
    # ---------------------------------------------------------

    security: SecurityPlan

    # ---------------------------------------------------------
    # Testing
    # ---------------------------------------------------------

    testing: TestingPlan = Field(
        default_factory=TestingPlan,
    )

    # ---------------------------------------------------------
    # Deployment
    # ---------------------------------------------------------

    deployment: DeploymentPlan = Field(
        default_factory=DeploymentPlan,
    )

    # ---------------------------------------------------------
    # Features
    # ---------------------------------------------------------

    modules: list[str] = Field(
        default_factory=list,
    )

    middleware: list[str] = Field(
        default_factory=list,
    )

    external_services: list[str] = Field(
        default_factory=list,
    )

    environment_variables: list[str] = Field(
        default_factory=list,
    )

    dependencies: list[str] = Field(
        default_factory=list,
    )

    # ---------------------------------------------------------
    # Generation Flags
    # ---------------------------------------------------------

    generate_docs: bool = True

    generate_tests: bool = True

    generate_docker: bool = True

    generate_ci: bool = True

    generate_examples: bool = True

    # ---------------------------------------------------------
    # Helper Methods
    # ---------------------------------------------------------

    def requires_database(self) -> bool:
        return self.database.engine != Database.SQLITE

    def uses_authentication(self) -> bool:
        return self.security.authentication != AuthenticationType.NONE

    def uses_docker(self) -> bool:
        return self.deployment.docker

    def add_dependency(
        self,
        package: str,
    ) -> None:

        if package not in self.dependencies:
            self.dependencies.append(package)

    def add_module(
        self,
        module: str,
    ) -> None:

        if module not in self.modules:
            self.modules.append(module)
