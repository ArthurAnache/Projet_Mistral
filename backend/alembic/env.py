import asyncio
import os
from logging.config import fileConfig
import sys
from pathlib import Path

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# --- CONFIGURATION DU CHEMIN PYTHON ---
# On ajoute le dossier parent (backend) au chemin pour qu'Alembic trouve le module 'app'
sys.path.append(str(Path(__file__).parent.parent))

# --- IMPORTATION DE VOS MODELES ---
from app.database import Base
from app.models import SearchHistory

# Interpretation du fichier de config pour le logging
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# --- AJOUT CRUCIAL POUR DOCKER ET POSTGRESQL ---
# On recupere l'URL de la base de donnees injectee par Docker Compose
db_url = os.getenv("DATABASE_URL")
if db_url:
    config.set_main_option("sqlalchemy.url", db_url)
# -----------------------------------------------

# On lie la cible des métadonnées à votre Base SQLAlchemy
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Execute les migrations en mode 'offline'."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    """Cree un moteur et associe une connexion au contexte."""
    
    # On s'assure que la configuration asynchrone prend bien la nouvelle URL
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = config.get_main_option("sqlalchemy.url")

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

def run_migrations_online() -> None:
    """Execute les migrations en mode 'online'."""
    asyncio.run(run_async_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()