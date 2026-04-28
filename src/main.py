import logging
from pathlib import Path
# from fastapi import FastAPI, HTTPException, Depends # Comentado para modo script
# from fastapi.responses import FileResponse # Comentado para modo script
# from fastapi.middleware.cors import CORSMiddleware # Comentado para modo script
# from pydantic import BaseModel # Comentado para modo script
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

# Importaciones relativas al paquete src
from src.motor_apu import MotorAPU
from src.generador_pdf import ReportePresupuestoPDF
from src.database import SessionLocal, init_db, MaestroUsuario, CotizacionHistorial, InsumoRecetado

# 1. Configuración de Logging profesional
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("DatavergenciaPipeline")

# 2. Configuración de rutas (Raíz del proyecto)
BASE_DIR = Path(__file__).resolve().parent.parent
CATALOGO_PATH = BASE_DIR / "catalogo_ceramicas_poc.json"

# app = FastAPI(title="Datavergencia APU API") # Comentado
# app.add_middleware(CORSMiddleware, allow_origins=["*"]) # Comentado

# Inicialización segura
init_db() # Nos aseguramos de crear tablas al iniciar
motor_global = None
try:
    if CATALOGO_PATH.exists():
        motor_global = MotorAPU(str(CATALOGO_PATH))
        logger.info("Motor APU inicializado.")
    else:
        logger.warning(f"Catálogo no encontrado en {CATALOGO_PATH}. Continuando en modo prueba.")
except Exception as e:
    logger.error(f"Error crítico al cargar el catálogo: {e}")

# Lógica de procesamiento (Extraída de la ruta de API)
def ejecutar_pipeline(m2_area, cliente_nombre="Cliente_Demo"):
    logger.info(f"Procesando presupuesto para: {cliente_nombre}")
    
    # Simulación de solicitud
    valor_dia_maestro = 50000
    tipo_contrato = "obra_vendida"
    
    # 1. Cálculo
    if motor_global:
        resultado = motor_global.calcular_presupuesto_ceramica(
            mt2_area=m2_area,
            valor_dia_maestro=valor_dia_maestro,
            tipo_contrato=tipo_contrato,
            aplicar_iva=True
        )
    else:
        logger.error("Motor no disponible.")
        return

    resultado["Cliente_Nombre"] = cliente_nombre
    filename = f"cotizacion_{cliente_nombre.lower().replace(' ', '_')}.pdf"
    
    # 2. Persistencia en Base de Datos
    db = SessionLocal()
    try:
        maestro = db.query(MaestroUsuario).filter(MaestroUsuario.id == 1).first()
        if not maestro:
            maestro = MaestroUsuario(id=1, nombre="Maestro Demo", especialidad="Cerámica")
            db.add(maestro)
            db.commit()
            
        nueva_cotizacion = CotizacionHistorial(
            maestro_id=maestro.id,
            cliente_nombre=cliente_nombre,
            m2_superficie=m2_area,
            total_facturado=resultado["Totales_Tributarios"]["TOTAL_A_PAGAR"]
        )
        db.add(nueva_cotizacion)
        db.commit()
        db.refresh(nueva_cotizacion)
        
        # Guardar insumos
        receta = resultado["Receta_Constructiva"]
        insumos_db = [
            InsumoRecetado(cotizacion_id=nueva_cotizacion.id, tipo_insumo="Ceramicas (Cajas)", cantidad=receta["Cajas_Ceramica"]),
            InsumoRecetado(cotizacion_id=nueva_cotizacion.id, tipo_insumo="Adhesivo (Sacos 25kg)", cantidad=receta["Sacos_Adhesivo_25kg"]),
            InsumoRecetado(cotizacion_id=nueva_cotizacion.id, tipo_insumo="Frague (Kilos)", cantidad=receta["Kilos_Frague"])
        ]
        db.add_all(insumos_db)
        db.commit()
        logger.info(f"Persistencia exitosa. ID: {nueva_cotizacion.id}")

        # 3. Generación de PDF
        generador = ReportePresupuestoPDF()
        generador.generar_reporte(resultado, str(BASE_DIR / filename))
        logger.info(f"Reporte generado: {filename}")
        
    finally:
        db.close()

if __name__ == "__main__":
    # Ejecución directa para pruebas
    ejecutar_pipeline(m2_area=25.0, cliente_nombre="Obra de Prueba")
