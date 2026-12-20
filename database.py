import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from dotenv import load_dotenv

# 1. Cargar variables de entorno (útil para local, en prod Vercel las inyecta directo)
load_dotenv()

# 2. Obtener la URL de la base de datos
# En producción se define en Settings > Environment Variables del proyecto en Vercel.
# Si no existe, fallamos al arrancar.
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("❌ Error Crítico: No se encontró la variable DATABASE_URL.")

# 3. Corrección de protocolo para SQLAlchemy (Fix postgres:// -> postgresql://)
# Esto es vital porque algunos proveedores devuelven el protocolo antiguo.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# 4. Crear el motor SIN pool propio (Vercel es serverless)
# Cada instancia de la función es efímera y puede haber varias en paralelo, así que
# mantener un pool por instancia agota las conexiones de Postgres. El pooling lo hace
# Supabase (Supavisor): DATABASE_URL debe ser la del "Transaction pooler" (puerto 6543).
# psycopg2 no usa prepared statements, así que es compatible con el modo transacción.
engine = create_engine(DATABASE_URL, poolclass=NullPool)

# 5. Configurar la sesión y la base declarativa
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 6. Dependencia para obtener la DB en los endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 7. Inicialización de tablas (útil para proyectos simples sin migraciones como Alembic)
# Solo se ejecuta al arrancar si INIT_DB_ON_STARTUP=true (ver lifespan en main.py).
def init_db():
    Base.metadata.create_all(bind=engine)