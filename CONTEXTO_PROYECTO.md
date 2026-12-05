# Dashboard Gerencial Farmacias (KPIs MIVO ERP 7.1) - Contexto de Continuación

Este archivo contiene el contexto completo para continuar el desarrollo del Dashboard Gerencial en la nueva conversación dentro del proyecto `dashboard-mysql`.

---

## 📌 Ubicación del Proyecto y Recursos
- **Carpeta Raíz del Proyecto**: `C:\Users\Windows\.gemini\antigravity\scratch\dashboard-mysql`
- **Archivo Principal del Dashboard**: `app.py`
- **Demonio VFP de Sincronización**: `demonio_cte02.prg`
- **Esquema de Base de Datos**: `creacion_tablas.sql`
- **Configuración de Conexión**: `.streamlit/secrets.toml` (servidor MySQL remoto actualizado por el usuario el 2026-11-28; los datos de host/usuario/base viven solo en `secrets.toml`). Engine con `pool_pre_ping=True` y `pool_recycle=240` para evitar "Lost connection" tras inactividad.
- **Tema Visual**: `.streamlit/config.toml` con `base = "dark"` y paleta MIVO (cian `#26c6da`, azules `#0c1c38` / `#132847`). Nombre de empresa: `GRUPO FARMAMIVO`. Rango de fechas por defecto: inicio del mes en curso → hoy.
- **Carpeta de Imágenes Locales**: `assets/productos/` (con fallback SVG y soporte para URL remota `https://vantecsolser.com/fotos_productos/`)
- **Último Respaldo ZIP**: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_20261119_162757.zip`

---

## 🚀 Estado Técnico Actual

1. **Ventas & Rendimiento (`tab_ventas`)**:
   - Modalidad **Cashea** completamente integrada junto a Contado y Crédito:
     - Tabla MySQL `kpi_ventas_diarias`: columnas `ventas_cashea` y `operaciones_cashea`.
     - `demonio_cte02.prg`: clasifica `tipo_fp == "CASH"` para Cashea, `"CONT"` para contado y `"CRED"` para crédito.
     - Métricas KPI superiores (7 tarjetas destacadas, incluyendo Cashea con sparkline ámbar `#f59e0b`).
     - Gráfico de barras apiladas de facturación diaria discriminando Contado, Crédito y Cashea.
     - Detalle mensual y prescripción comercial ajustados.
   - **Columna de Fotos en Tabla Detallada**:
     - Primera columna de `st.dataframe` (`st.column_config.ImageColumn`).
     - Lógica híbrida: busca `{codigo_barra}.jpg` en `assets/productos/` localmente, o apunta a la nube `https://vantecsolser.com/fotos_productos/{codigo_barra}.jpg`, con fallback automático a SVG genérico farmacéutico si no existe foto.
   - **Vista Rápida Estilizada**:
     - Corregida para renderizarse mediante `streamlit.components.v1.html` con badges por laboratorio sin fallos de indentación.

2. **Finanzas & Tesorería (`tab_finanzas`)**:
   - Agregada tabla y análisis detallado de canales de cobro (`kpi_formas_pago` extraído desde `reng_tip` en VFP).
   - Sincronización activa de cajas efectivo (`kpi_cajas_efectivo`) y saldos bancarios (`kpi_saldos_bancos`).

3. **Inventario, Compras y Cartera**:
   - Operativas con maestros normalizados MIVO ERP 7.1.

4. **Reglas del Asistente**:
   - Nombre: "Jarvis".
   - Idioma: Estrictamente en español (según `rules/idioma.md`).
   - Seguridad: Nunca revelar credenciales en texto plano.

---

## 🎯 Próximo Paso
Continuar afinando y optimizando el dashboard según los requerimientos del usuario.
