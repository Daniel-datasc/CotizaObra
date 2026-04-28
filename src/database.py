import logging
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Configuración de Logger
logger = logging.getLogger("DatavergenciaDB")

# Configuración de Rutas (Proyecto Raíz)
# El archivo está en src/, por lo que la raíz es un nivel arriba
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "b2b_analytics.db"
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# Guard Clause: Validar entorno antes de proceder
if not BASE_DIR.exists():
    raise RuntimeError(f"Error fatal: El directorio base {BASE_DIR} no es accesible.")

# Conexión
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class MaestroUsuario(Base):
    __tablename__ = "maestros_usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    especialidad = Column(String, default="General")
    
    cotizaciones = relationship("CotizacionHistorial", back_populates="maestro")

class CotizacionHistorial(Base):
    __tablename__ = "cotizaciones_historial"
    id = Column(Integer, primary_key=True, index=True)
    maestro_id = Column(Integer, ForeignKey("maestros_usuarios.id"))
    cliente_nombre = Column(String)
    m2_superficie = Column(Float)
    total_facturado = Column(Float)
    fecha_emision = Column(DateTime, default=datetime.utcnow)
    
    maestro = relationship("MaestroUsuario", back_populates="cotizaciones")
    insumos = relationship("InsumoRecetado", back_populates="cotizacion")

class InsumoRecetado(Base):
    __tablename__ = "insumos_recetados"
    id = Column(Integer, primary_key=True, index=True)
    cotizacion_id = Column(Integer, ForeignKey("cotizaciones_historial.id"))
    tipo_insumo = Column(String)
    cantidad = Column(Float)
    
    cotizacion = relationship("CotizacionHistorial", back_populates="insumos")

# Inicialización segura de BD
def init_db():
    try:
        Base.metadata.create_all(bind=engine)
        logger.info(f"Base de datos inicializada correctamente en: {DB_PATH}")
    except Exception as e:
        logger.error(f"Error crítico al crear tablas: {e}")
        raise e

# Dependencia para FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
