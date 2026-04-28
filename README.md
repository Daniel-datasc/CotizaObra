# CotizaObra — Cotizador de Presupuestos para Construcción

Herramienta de automatización de presupuestos para maestros de obra y contratistas, basada en el método APU (Análisis de Precios Unitarios). Calcula materiales, mano de obra, mermas y genera cotizaciones en PDF con pricing actualizado vía scraping de proveedores.

## ¿Qué hace?
- **Motor APU**: Cálculo automático de insumos para proyectos de construcción (cerámica, pintura, instalaciones).
- **Scraping de precios**: Captura automática de precios desde proveedores industriales.
- **Generación de reportes**: PDF de cotización profesional listo para enviar al cliente.
- **Persistencia**: Base de datos SQLite con historial de cotizaciones e insumos.

## Stack Técnico
- **Backend**: Python, SQLAlchemy, FastAPI
- **Data**: Pipeline ETL con scraping (BeautifulSoup/Selenium), procesamiento y almacenamiento
- **Reportes**: Generación de PDF automatizada
- **Infraestructura**: Docker-ready para despliegue
