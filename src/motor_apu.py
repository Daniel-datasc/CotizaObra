import json
import math
import logging
from pathlib import Path
from src.generador_pdf import ReportePresupuestoPDF

# Configuración de Logger
logger = logging.getLogger("MotorAPU")

class MotorAPU:
    def __init__(self, catalogo_filename="catalogo_ceramicas_poc.json"):
        # Rutas dinámicas
        self.base_dir = Path(__file__).resolve().parent.parent
        self.catalogo_path = self.base_dir / catalogo_filename
        
        # Inicialización
        self.catalogo = []
        self._cargar_catalogo()

    def _cargar_catalogo(self):
        """Carga segura del archivo JSON."""
        # Guard Clause: Validar existencia
        if not self.catalogo_path.exists():
            logger.error(f"Archivo de catálogo no encontrado en: {self.catalogo_path}")
            return

        try:
            with open(self.catalogo_path, "r", encoding="utf-8") as f:
                self.catalogo = json.load(f)
            logger.info(f"Catálogo cargado: {len(self.catalogo)} referencias.")
        except json.JSONDecodeError as e:
            logger.error(f"Error de formato en JSON: {e}")

    def obtener_precio_promedio(self, tipo_material: str) -> float:
        """Extrae el precio promedio del mercado."""
        materiales = [m for m in self.catalogo if m.get('Tipo') == tipo_material]
        
        # Guard Clause: Early return
        if not materiales:
            logger.warning(f"No se encontraron precios para: {tipo_material}")
            return 0.0
            
        return sum(m['Precio_Mercado_CLP'] for m in materiales) / len(materiales)

    def calcular_presupuesto_ceramica(self, mt2_area: float, valor_dia_maestro: int = 50000, 
                                      tipo_contrato: str = "obra_vendida", aplicar_iva: bool = True):
        
        # 1. Parámetros Técnicos (Hardcoded por ahora, podrían ir a config)
        RENDIMIENTO_CAJA_M2 = 1.5
        PORCENTAJE_MERMA = 0.10
        RENDIMIENTO_ADHESIVO_KG_M2 = 3
        PESO_SACO_ADHESIVO = 25
        RENDIMIENTO_FRAGUE_KG_M2 = 0.25
        RENDIMIENTO_MAESTRO_M2_DIA = 10

        # 2. Cálculos físicos
        area_con_merma = mt2_area * (1 + PORCENTAJE_MERMA)
        cajas_ceramica = math.ceil(area_con_merma / RENDIMIENTO_CAJA_M2)
        sacos_adhesivo = math.ceil((area_con_merma * RENDIMIENTO_ADHESIVO_KG_M2) / PESO_SACO_ADHESIVO)
        kilos_frague = math.ceil(area_con_merma * RENDIMIENTO_FRAGUE_KG_M2)
        dias_trabajo = math.ceil(mt2_area / RENDIMIENTO_MAESTRO_M2_DIA)

        # 3. Valorización Económica
        costo_total_ceramica = cajas_ceramica * self.obtener_precio_promedio("Cerámica")
        costo_total_adhesivo = sacos_adhesivo * self.obtener_precio_promedio("Adhesivo")
        costo_total_frague = kilos_frague * self.obtener_precio_promedio("Fragüe")
        
        subtotal_materiales = costo_total_ceramica + costo_total_adhesivo + costo_total_frague
        subtotal_mano_obra = dias_trabajo * valor_dia_maestro
        costos_indirectos = subtotal_mano_obra * 0.15 

        # 4. Estrategia de cálculo (Dispatch Map)
        estrategias = {
            "obra_vendida": {"neto": subtotal_materiales + subtotal_mano_obra + costos_indirectos, "mat": subtotal_materiales},
            "mano_de_obra": {"neto": subtotal_mano_obra + costos_indirectos, "mat": 0}
        }

        # Guard Clause: Validar contrato
        if tipo_contrato not in estrategias:
            raise ValueError(f"Tipo de contrato no soportado: {tipo_contrato}")

        res = estrategias[tipo_contrato]
        total_neto = res["neto"]
        
        # IVA (Dispatch Map)
        iva_monto = total_neto * (0.19 if aplicar_iva else 0.0)
        
        return {
            "Parametros_Entrada": {"Contrato": tipo_contrato.replace("_", " ").title(), "Superficie_m2": mt2_area},
            "Receta_Constructiva": {
                "Cajas_Ceramica": cajas_ceramica,
                "Sacos_Adhesivo_25kg": sacos_adhesivo,
                "Kilos_Frague": kilos_frague
            },
            "Costos_Desglosados_APU": {
                "Subtotal_Materiales": round(res["mat"]),
                "Subtotal_Mano_Obra": round(subtotal_mano_obra),
                "Desgaste_Herramientas": round(costos_indirectos)
            },
            "Totales_Tributarios": {
                "Neto": round(total_neto),
                "IVA_(19%)": round(iva_monto),
                "TOTAL_A_PAGAR": round(total_neto + iva_monto)
            }
        }
