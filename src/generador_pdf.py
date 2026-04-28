import logging
from pathlib import Path
from fpdf import FPDF
from datetime import datetime

# Configuración de Logger
logger = logging.getLogger("GeneradorPDF")

class ReportePresupuestoPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 20)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, 'PRESUPUESTO DE CONSTRUCCIÓN', 0, 1, 'C')
        self.set_font('helvetica', 'I', 10)
        self.set_text_color(128, 128, 128)
        self.cell(0, 5, 'Datavergencia - Cotizador Paramétrico B2B', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()} - Documento generado automáticamente', 0, 0, 'C')

    def generar_reporte(self, data: dict, output_path: str):
        """
        data: Diccionario con toda la info del presupuesto.
        output_path: Ruta completa donde guardar el PDF.
        """
        try:
            self.add_page()
            
            # Encabezado con fecha
            fecha_actual = datetime.now().strftime("%d/%m/%Y")
            self.set_font('helvetica', '', 10)
            self.cell(0, 6, f"Fecha: {fecha_actual}", 0, 1, 'R')
            
            # --- Aquí renderizas las secciones usando los datos del dict ---
            # Ejemplo: self.titulo_seccion("Nombre del Proyecto")
            # ... (Toda tu lógica de dibujo de celdas) ...
            
            # Guardado
            self.output(output_path)
            logger.info(f"PDF generado exitosamente en: {output_path}")
            
        except Exception as e:
            logger.error(f"Error fatal al generar PDF: {e}")
            raise e
