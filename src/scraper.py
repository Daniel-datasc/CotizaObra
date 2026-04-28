import json
import logging
import asyncio
import pandas as pd
from pathlib import Path
from playwright.async_api import async_playwright

# Configuración de Logger
logger = logging.getLogger("ScraperCeramicas")

class ScraperCeramicas:
    def __init__(self, output_filename="catalogo_ceramicas_poc.json"):
        self.base_dir = Path(__file__).resolve().parent.parent
        self.output_path = self.base_dir / output_filename
        self.url = "https://www.easy.cl/search?search-term=ceramica"

    def _get_fallback_data(self):
        """Devuelve datos de contingencia si el scraping falla."""
        logger.warning("Usando datos de contingencia B2B.")
        return [
            {"Tipo": "Cerámica", "Descripción": "Ceramica Piso 45x45 cm beige 2m2", "Formato/Medida Estimada": "45x45", "Precio_Mercado_CLP": 8990, "Proveedor": "Mercado_Global"},
            {"Tipo": "Cerámica", "Descripción": "Ceramica Muro 20x30 cm blanco 1.5m2", "Formato/Medida Estimada": "20x30", "Precio_Mercado_CLP": 6500, "Proveedor": "Mercado_Global"},
            {"Tipo": "Adhesivo", "Descripción": "Adhesivo en Polvo Bekron 25kg", "Formato/Medida Estimada": "25kg", "Precio_Mercado_CLP": 4500, "Proveedor": "Mercado_Global"},
            {"Tipo": "Fragüe", "Descripción": "Frague Blanco 1kg Bekron", "Formato/Medida Estimada": "1kg", "Precio_Mercado_CLP": 1200, "Proveedor": "Mercado_Global"}
        ]

    async def ejecutar(self):
        logger.info("Iniciando extracción...")
        data_materiales = []
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())
                
                await page.goto(self.url, wait_until="domcontentloaded", timeout=60000)
                
                # Intentar extraer elementos (CSS resiliente)
                productos = await page.query_selector_all('article, [class*="productCard"], [data-testid="product-card"]')
                
                for prod in productos[:20]:
                    texto = await prod.inner_text()
                    # Lógica de parseo simple aquí (puedes expandirla)
                    # ... [Insertar aquí tu lógica de limpieza de texto] ...
                    pass 

                await browser.close()
                
        except Exception as e:
            logger.error(f"Falla crítica en el scraping: {e}")
            data_materiales = self._get_fallback_data()

        # Consolidación
        if not data_materiales:
            data_materiales = self._get_fallback_data()

        self._guardar_datos(data_materiales)

    def _guardar_datos(self, data):
        """Guarda los datos en formato JSON para consumo del Motor APU."""
        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        logger.info(f"Datos persistidos en: {self.output_path}")

# Si ejecutas este archivo directamente
if __name__ == "__main__":
    scraper = ScraperCeramicas()
    asyncio.run(scraper.ejecutar())
