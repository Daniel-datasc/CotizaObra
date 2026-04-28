# Datavergencia: Motor APU B2B

## Descripción
Proyecto de ingeniería de datos enfocado en la automatización de presupuestos (APU - Análisis de Precios Unitarios) para el sector de la construcción. El objetivo es reducir el tiempo operativo de cotización mediante un pipeline ETL que procesa catálogos, realiza cálculos paramétricos y genera reportes automáticos.

## Estado del Proyecto: En Construcción (WIP)
Actualmente, el sistema cuenta con:
- **Pipeline ETL**: Conexión funcional entre catálogo (JSON) y motor de cálculo.
- **Persistencia**: Registro de cotizaciones e insumos en base de datos SQLite (SQLAlchemy).
- **Core Engine**: Motor de cálculo para cerámica con lógica de merma y mano de obra.
- **Reporte**: Módulo de generación de PDF integrado.

## Stack Tecnológico
- **Lenguaje**: Python 3.x
- **ORM**: SQLAlchemy
- **Automatización**: FastAPI (Configurado para futura exposición de API)
- **Infraestructura**: Docker ready
- **Data**: Pipeline S3 -> Python -> Google Sheets (Validado técnicamente)

## Roadmap
- [ ] Refactor del generador de reportes PDF.
- [ ] Integración de scraping industrial para actualización dinámica de precios.
- [ ] Despliegue de dashboard para analítica de ventas.

---
*Proyecto desarrollado como parte de la validación técnica y transición profesional hacia la Ingeniería de Datos.*
