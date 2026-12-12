# MIVO Vision — Dashboard Gerencial (Mervis Technology C.A. / MIVO 7.2)

Última actualización: **2026-12-08**  
Este archivo centraliza el estado técnico actual del proyecto `dashboard-mysql` (**Rediseño MIVO Vision — Fases 01 a 05 COMPLETADAS**).

---

## Ubicación del Proyecto y Recursos
- **Carpeta Raíz**: `C:\Users\Windows\.gemini\antigravity\scratch\dashboard-mysql`
- **Archivo Principal**: `app.py` (Python / Streamlit 1.67)
- **Tema Corporativo**: `.streamlit/config.toml`
- **Credenciales Locales (NO subir a GitHub)**: `.streamlit/secrets.toml` (protegido en `.gitignore`; en Streamlit Cloud se configura en *Settings → Secrets*)
- **Demonio VFP de Sincronización**: `demonio_cte02.prg`
- **Esquema MySQL**: `creacion_tablas.sql`
- **Logotipos**:
  - Cliente conectado (encabezado superior discreto): `assets/logo.png` (*Grupo FarmaMivo*)
  - Producto MIVO Vision (panel lateral): `assets/mivo_logo.png` (o `.svg` / `.jpg`, carga automática si existe; fallback isotipo lineal `#6FBE95`)
- **Imágenes de Productos**: `assets/productos/` (fallback SVG y soporte URL remota `https://vantecsolser.com/fotos_productos/`)
- **Respaldos ZIP recientes**:
  - Pre-Fase 01: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_pre_fase01_20261207_142455.zip`
  - Pre-Fase 02: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_pre_fase02_20261207_155622.zip`
  - Pre-Fase 03: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_pre_fase03_20261207_161020.zip`
  - Pre-Fase 04: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_pre_fase04_20261208_072006.zip`
  - Pre-Fase 05: `C:\Users\Windows\.gemini\antigravity\scratch\_respaldos\backup_dashboard_pre_fase05_20261208_080433.zip`

---

## Correcciones Operativas y de Conexión Aplicadas
1. **Conexión MySQL resiliente (`get_db_engine`)**:
   - Usa `sqlalchemy.engine.URL.create(...)` para escapar correctamente contraseñas con caracteres especiales (`%`, `^`, `*`, `{`, etc.).
   - Pool configurado con `pool_pre_ping=True`, `pool_recycle=240`, `pool_size=5`, `max_overflow=5`, `connect_timeout=15`, `read/write_timeout=120` + `dispose()` en fallos, eliminando errores *Lost connection* tras inactividad.
2. **Rango de fechas y gráficos diarios**:
   - Rango inicial por defecto: **primer día del mes en curso → fecha actual** (`hoy.replace(day=1)` a `hoy`).
   - Función `calcular_corte_diario(...)`: si el rango cae en un solo mes, muestra el mes completo (incluyendo el día 1 en meses de 31 días); si abarca varios meses, muestra los últimos 31 días.
   - Gráfico de evolución en *Ventas* con granularidad adaptativa: **día a día** cuando el rango pertenece a un mismo mes y **mes a mes** cuando abarca varios meses.
3. **Cashea, Fotos y Finanzas**:
   - Modalidad **Cashea** integrada (KPIs, barras apiladas y `kpi_ventas_diarias`).
   - Columna de fotos de productos (`ImageColumn` local/remota/SVG).
   - Canales de cobro (`kpi_formas_pago`), cajas efectivo (`kpi_cajas_efectivo`) y saldos bancarios (`kpi_saldos_bancos`).

---

## Avance del Rediseño MIVO Vision (Enterprise BI Premium)

### Paleta Corporativa Oficial Centralizada (`MV` en `app.py`, CSS `--mv-*` y `.streamlit/config.toml`)
- Azul marino corporativo: `#323366` | Cyan tecnológico: `#0099CD` | Verde corporativo: `#6FBE95` | Púrpura IA: `#772383`
- Fondo general: `#F4F7FC` | Superficies: `#FFFFFF` | Texto principal: `#1E293B` | Secundario: `#64748B` | Bordes: `#E2E8F0`
- Fila de totales: `#EEF3FA` | Positivo: `#15803D` | Advertencia: `#D97706` | Crítico: `#DC2626`
- Tipografía: **Inter** (`baseFontSize = 14`, radios `12 px`).

### Estado de Fases
| Fase | Alcance | Estado |
|---|---|---|
| **01** | Identidad **MIVO Vision** (*Inteligencia de Negocios* / *Integrado con MIVO 7.2* / *Mervis Technology C.A.*), paleta centralizada, iconografía lineal sin emojis (100 emojis eliminados), panel lateral plegable (`240 px ↔ 72 px` con breakpoint `992 px`), encabezado superior con *Grupo FarmaMivo \| Sede*, estado real de conexión, fecha de datos y botón *Actualizar*. | **Completada y validada** |
| **02** | Eliminación de filtros del panel lateral; barra superior compacta (*Zona geográfica*, *Sede*, *Rango de fechas*, *Más filtros*); panel lateral derecho `@st.dialog(position="right")` con los 4 grupos expandibles (*Filtros generales*, *Productos e inventario*, *Proveedores y compras*, *Clientes y cuentas por cobrar*), *Limpiar/Aplicar* sin consultas redundantes, chips removibles persistentes entre módulos y *Configuración tecnológica* (selector segmentado de fuente, parámetros seguros no sensibles y aviso de control de acceso pendiente). | **Completada y validada** |
| **03** | Componente corporativo global **`MivoDataTable`** (Enterprise Data Grid: cabecera `#323366`, ícono `#6FBE95`, buscador, paginación, CSV UTF-8 BOM, vista ampliada modal, barras de participación cyan, `hide_index=True`, `row_height=44`, fila de totales `#EEF3FA` sin mezclar monedas) aplicado a las **29 tablas** de toda la plataforma. Reorganización de las 4 tablas estrechas de *Compras* y CxC/CxP de *Finanzas* en pestañas de ancho completo. Eliminado Highcharts 3D (sustituido por donut 2D Plotly), eliminados `use_container_width=True` y `st.components.v1.html` (0 advertencias en servidor). Armonizadas 30 tarjetas KPI y gráficos BI (incluyendo ranking horizontal de proveedores). | **Completada y validada** |
| **04** | Modernización de **MIVO Vision IA**: encabezado corporativo `#323366` + insignia púrpura `#772383` (*De los datos a las decisiones*), cuadrícula 2×2 y 4 pestañas (*Diagnóstico empresarial*, *Oportunidades*, *Alertas inteligentes*, *Recomendaciones*) con tarjetas semánticas, acceso discreto desde Resumen ejecutivo y transparencia del alcance actual del motor. | **Completada y validada** |
| **05** | Validación responsive integral en las 6 resoluciones obligatorias (`1920`, `1366`, `1024`, `768`, `390`, `360 px`) con `0 px` de desbordamiento horizontal, pruebas de regresión funcional (`match_baseline=True`, 0 excepciones, 0 advertencias de servidor) e inventario final completo de las 31 vistas tabulares (`30 MivoDataTable + 1 st.html`). | **Completada y validada** |

---

## Archivos a Sincronizar en GitHub / Streamlit Cloud
- **Obligatorios:** `app.py` y `.streamlit/config.toml`
- **Opcionales:** `assets/logo.png`, `assets/mivo_logo.png` (cuando se incorpore el logo oficial MIVO), `CONTEXTO_PROYECTO.md`
- **Nunca subir:** `.streamlit/secrets.toml`

---

## Reglas del Asistente
- Nombre: **Jarvis**.
- Idioma: Estrictamente en español (según `rules/idioma.md`).
- Seguridad: Nunca revelar credenciales en texto plano. No crear control de acceso ni alterar lógica de negocio/SQL sin autorización explícita.

---

## Próximo Paso
Proyecto de modernización **MIVO Vision (Fases 01–05)** finalizado y validado. Pendiente únicamente publicar `app.py` y `.streamlit/config.toml` en GitHub / Streamlit Cloud, agregar opcionalmente el archivo oficial `assets/mivo_logo.png` y definir si se incorporará autenticación/roles para *Configuración tecnológica*.
