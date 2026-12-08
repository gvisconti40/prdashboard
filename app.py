import streamlit as st
import streamlit.components.v1 as components
import json
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# --- Paleta corporativa MIVO Vision (tokens compartidos por Python, CSS y Plotly) ---
MV = {
    "navy": "#323366", "cyan": "#0099CD", "green": "#6FBE95", "purple": "#772383",
    "white": "#FFFFFF", "bg": "#F4F7FC", "text": "#1E293B", "text2": "#64748B",
    "border": "#E2E8F0", "amber": "#D97706", "red": "#DC2626", "green_text": "#15803D",
    "total_row": "#EEF3FA",
}
MV_COLORWAY = [MV["cyan"], MV["navy"], MV["green"], MV["amber"], MV["text2"], MV["green_text"], MV["red"], MV["purple"]]

# --- Configuración de Plantilla Visual Global para Gráficos (Tema MIVO Vision) ---
tema_farma = go.layout.Template()
tema_farma.layout.plot_bgcolor = MV["white"]
tema_farma.layout.paper_bgcolor = MV["white"]
tema_farma.layout.colorway = MV_COLORWAY
tema_farma.layout.font = dict(color=MV["text"], family="Inter, sans-serif")
tema_farma.layout.xaxis = dict(gridcolor="rgba(148, 163, 184, 0.20)", linecolor=MV["border"])
tema_farma.layout.yaxis = dict(gridcolor="rgba(148, 163, 184, 0.20)", linecolor=MV["border"])
tema_farma.layout.hoverlabel = dict(
    bgcolor=MV["text"],
    bordercolor=MV["cyan"],
    font=dict(color="#ffffff", size=13, family="Inter, sans-serif")
)

pio.templates["farma_center_theme"] = tema_farma
pio.templates.default = "farma_center_theme"

def aplicar_estilo_farma(fig):
    if fig is None:
        return fig
    fig.update_layout(
        plot_bgcolor=MV["white"],
        paper_bgcolor=MV["white"],
        font=dict(color=MV["text"], family="Inter, sans-serif"),
        hoverlabel=dict(
            bgcolor=MV["text"],
            bordercolor=MV["cyan"],
            font=dict(color="#ffffff", size=13, family="Inter, sans-serif")
        )
    )
    fig.update_layout(
        title_font=dict(color=MV["text"], size=15, family="Inter, sans-serif"),
        legend=dict(font=dict(color=MV["text"]), title_font=dict(color=MV["text2"]), bgcolor="rgba(255,255,255,0)")
    )
    fig.update_layout(autosize=True, coloraxis_showscale=False)
    fig.update_xaxes(gridcolor="rgba(148, 163, 184, 0.20)", linecolor=MV["border"],
                     tickfont=dict(color=MV["text2"]), title_font=dict(color=MV["text2"]), automargin=True)
    fig.update_yaxes(gridcolor="rgba(148, 163, 184, 0.20)", linecolor=MV["border"],
                     tickfont=dict(color=MV["text2"]), title_font=dict(color=MV["text2"]), automargin=True)
    return fig

# --- Helpers Visuales: Tarjetas KPI Blancas con Círculo de Color y Sparkline Dinámico ---
ICONOS_KPI_SVG = {
    "cart": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="21" r="1.5"/><circle cx="20" cy="21" r="1.5"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>',
    "box": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>',
    "coins": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 11v6c0 1.66 3.58 3 8 3s8-1.34 8-3v-6"/></svg>',
    "cash": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/></svg>',
    "credit": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>',
    "bolt": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "chart": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
    "ticket": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/></svg>',
    "bank": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 22 7 12 2"/><line x1="4" y1="22" x2="20" y2="22"/><line x1="6" y1="18" x2="6" y2="10"/><line x1="10" y1="18" x2="10" y2="10"/><line x1="14" y1="18" x2="14" y2="10"/><line x1="18" y1="18" x2="18" y2="10"/></svg>',
    "alert": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "trend": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "bulb": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/></svg>',
}

def generar_sparkline_svg(valores, color_hex, grad_id, tipo="linea", altura=40):
    vals = [float(v) for v in (valores or []) if pd.notna(v)]
    if tipo == "barras":
        if len(vals) < 4:
            vals = [12, 18, 24, 30, 42, 55, 68, 82, 95]
        else:
            vals = vals[-9:]
        vmax = max(vals) if max(vals) > 0 else 1.0
        n = len(vals)
        bw = 11
        gap = 5
        total_w = n * (bw + gap)
        start_x = max(4, 216 - total_w)
        rects = []
        for idx, v in enumerate(vals):
            h = max(4.0, (v / vmax) * (altura - 6))
            x = start_x + idx * (bw + gap)
            y = altura - h
            op = round(0.28 + 0.72 * ((idx + 1) / n), 2)
            rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw}" height="{h:.1f}" rx="2.5" fill="{color_hex}" fill-opacity="{op}"/>')
        return f'<svg class="kpi-spark-full" viewBox="0 0 220 {altura}" preserveAspectRatio="none">{"".join(rects)}</svg>'

    if len(vals) < 2:
        vals = [18, 26, 22, 34, 31, 44, 49, 62]
    else:
        vals = vals[-14:]
    vmin = min(vals)
    vmax = max(vals)
    rango = (vmax - vmin) if (vmax - vmin) > 0 else 1.0
    n = len(vals)
    pts = []
    for idx, v in enumerate(vals):
        x = 4 + (212.0 * idx / max(1, n - 1))
        y = (altura - 7) - ((v - vmin) / rango) * (altura - 14)
        pts.append((x, y))
    poly_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_pts = f"4,{altura} " + poly_pts + f" 216,{altura}"
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{color_hex}" stroke="#ffffff" stroke-width="0.9"/>' for x, y in pts)
    return (
        f'<svg class="kpi-spark-full" viewBox="0 0 220 {altura}" preserveAspectRatio="none">'
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{color_hex}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{color_hex}" stop-opacity="0.01"/>'
        f'</linearGradient></defs>'
        f'<polygon points="{area_pts}" fill="url(#{grad_id})"/>'
        f'<polyline points="{poly_pts}" fill="none" stroke="{color_hex}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'{dots}'
        f'</svg>'
    )

def render_kpi_card(titulo, valor, color_hex, icono_key="chart", subtexto="", subtexto_color="#15803D", valores_spark=None, tipo_spark="linea", card_id="k", compacta=False):
    ico = ICONOS_KPI_SVG.get(icono_key, ICONOS_KPI_SVG["chart"])
    spark_h = 28 if compacta else 40
    spark_svg = generar_sparkline_svg(valores_spark, color_hex, f"grad_{card_id}", tipo=tipo_spark, altura=spark_h)
    cls_extra = " kpi-modern-compact" if compacta else ""
    sub_html = f'<div class="kpi-modern-sub" style="color: {subtexto_color};">{subtexto}</div>' if subtexto else '<div class="kpi-modern-sub">&nbsp;</div>'
    return (
        f'<div class="kpi-modern-card{cls_extra}">'
        f'<div class="kpi-modern-top">'
        f'<div class="kpi-modern-circle" style="background: {color_hex};">{ico}</div>'
        f'<div class="kpi-modern-meta">'
        f'<div class="kpi-modern-title">{titulo}</div>'
        f'<div class="kpi-modern-value">{valor}</div>'
        f'{sub_html}'
        f'</div>'
        f'</div>'
        f'<div class="kpi-modern-chart">{spark_svg}</div>'
        f'</div>'
    )


# =========================================================================
# COMPONENTE CORPORATIVO GLOBAL: MivoDataTable (Enterprise Data Grid)
# =========================================================================
_MIVO_MONEY_COLS = {
    "total_facturado", "total_venta_monto", "total_venta", "total_compra_monto",
    "total_comprado", "total_vendido", "total_ingresado", "valor_total_inventario",
    "valor_total_costo", "valor_total_pvp", "saldo_disponible", "saldo_pendiente",
    "saldo_por_pagar", "ahorro_potencial_monto", "inversion_sugerida",
    "ventas_contado", "ventas_credito", "ventas_cashea",
    "compras_contado", "compras_credito", "valor_inventario",
}
_MIVO_QTY_COLS = {
    "unidades_vendidas", "unidades_compradas", "unidades", "stock_actual",
    "total_unidades", "numero_operaciones", "cantidad_operaciones",
    "sugerido_compra_30d", "faltante", "cantidad_faltante",
}
_MIVO_PROGRESS_COLS = {"participacion", "pct_participacion", "pct_individual"}
_MIVO_ICON_GRID = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" '
    'fill="none" stroke="#6FBE95" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
    'aria-hidden="true"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/></svg>'
)

def _mivo_upgrade_col_config(df, col_cfg):
    """Normaliza column_config: separadores de miles, 2 decimales monetarios y barras de participación cyan."""
    if not col_cfg:
        return None
    out = {}
    for col, cfg in col_cfg.items():
        if isinstance(cfg, dict):
            c = dict(cfg)
            type_cfg = c.get("type_config")
            if isinstance(type_cfg, dict):
                tc = dict(type_cfg)
                fmt = tc.get("format")
                if col in _MIVO_PROGRESS_COLS and col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                    lbl = c.get("label") or col
                    out[col] = st.column_config.ProgressColumn(
                        lbl, format="%.1f%%", min_value=0.0, max_value=100.0
                    )
                    continue
                if fmt in ("$%.2f", "$%.0f"):
                    tc["format"] = "dollar"
                elif fmt in ("%d", "%.2f"):
                    tc["format"] = "localized"
                c["type_config"] = tc
            out[col] = c
        else:
            out[col] = cfg
    return out

def _mivo_calc_totals(df, col_cfg, totals_opt):
    """Calcula totales seguros sin mezclar monedas ni sumar promedios o porcentajes."""
    if totals_opt is None or totals_opt is False or df is None or df.empty:
        return []
    if isinstance(totals_opt, list):
        return totals_opt
    # No sumar saldos si la tabla mezcla monedas distintas (ej. USD + VES)
    if "moneda" in df.columns and df["moneda"].dropna().nunique() > 1:
        return []
    items = []
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]):
            continue
        lbl = col
        if isinstance(col_cfg, dict) and col in col_cfg:
            c = col_cfg[col]
            lbl = c if isinstance(c, str) else (c.get("label") if isinstance(c, dict) else col) or col
        if col in _MIVO_MONEY_COLS:
            val = float(df[col].fillna(0).sum())
            items.append((lbl, f"${val:,.2f}", True))
        elif col in _MIVO_QTY_COLS:
            val = int(round(float(df[col].fillna(0).sum())))
            items.append((lbl, f"{val:,}", False))
    return items[:4]

def _mivo_render_totals_bar(totals_items):
    if not totals_items:
        return
    pills = []
    for lbl, val, is_money in totals_items:
        cls = "mv-dt-tot-val mv-dt-tot-money" if is_money else "mv-dt-tot-val"
        pills.append(
            f'<div class="mv-dt-tot-item"><span class="mv-dt-tot-lbl">{lbl}</span>'
            f'<span class="{cls}">{val}</span></div>'
        )
    st.markdown(
        f'<div class="mv-dt-totals"><span class="mv-dt-tot-tag">Total</span>'
        f'<div class="mv-dt-tot-items">{"".join(pills)}</div></div>',
        unsafe_allow_html=True,
    )

@st.dialog("Vista ampliada", width="large", icon=":material/table_chart:")
def _mivo_table_expand_dialog(titulo, df_full, col_cfg, col_order, totals_opt):
    st.markdown(f"#### {titulo}")
    q_dlg = st.text_input("Buscar registros...", key="_mv_dlg_tbl_q", label_visibility="collapsed", placeholder="Buscar registros...")
    df_v = df_full
    if q_dlg and q_dlg.strip():
        pat = q_dlg.strip().lower()
        str_cols = [c for c in df_v.columns if not pd.api.types.is_numeric_dtype(df_v[c])]
        if str_cols:
            mask = df_v[str_cols].astype(str).apply(lambda col: col.str.lower().str.contains(pat, regex=False, na=False)).any(axis=1)
            df_v = df_v[mask]
    c_i, c_d = st.columns([3, 1], vertical_alignment="center")
    with c_i:
        st.caption(f"{len(df_v):,} de {len(df_full):,} registros")
    with c_d:
        csv_bytes = df_v.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Exportar CSV", data=csv_bytes, file_name="mivo_tabla.csv", mime="text/csv",
                           icon=":material/download:", width="stretch", key="_mv_dlg_tbl_csv")
    st.dataframe(df_v, width="stretch", hide_index=True, column_config=col_cfg, column_order=col_order,
                 height=520, row_height=44, alt=titulo)
    _mivo_render_totals_bar(_mivo_calc_totals(df_v, col_cfg, totals_opt))

def MivoDataTable(
    df,
    *,
    key,
    title=None,
    column_config=None,
    column_order=None,
    height="auto",
    searchable="auto",
    paginate="auto",
    page_size=15,
    exportable=True,
    expandable=True,
    totals="auto",
    alt=None,
    empty_msg="Sin registros para la selección actual.",
):
    """Componente corporativo Enterprise Data Grid para toda la plataforma MIVO Vision."""
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        st.info(empty_msg)
        return

    df_src = df.copy()
    n_total = len(df_src)
    cfg_norm = _mivo_upgrade_col_config(df_src, column_config)

    # Detectar si tiene ImageColumn (para evitar exportarla como data-uri gigante en CSV)
    has_img = False
    if isinstance(cfg_norm, dict):
        for _c, _v in cfg_norm.items():
            if isinstance(_v, dict) and isinstance(_v.get("type_config"), dict) and _v["type_config"].get("type") == "image":
                has_img = True

    show_search = (searchable is True) or (searchable == "auto" and n_total >= 8)
    show_expand = expandable and (n_total >= 5)
    show_export = exportable and (n_total >= 1)

    with st.container(key=f"mv_grid_{key}"):
        # 1. Encabezado corporativo (#323366) cuando se provee título
        if title:
            st.markdown(
                f'<div class="mv-dt-header"><div class="mv-dt-title">{_MIVO_ICON_GRID}<span>{title}</span></div>'
                f'<span class="mv-dt-badge">{n_total:,} {"registro" if n_total == 1 else "registros"}</span></div>',
                unsafe_allow_html=True,
            )

        # 2. Barra de herramientas compacta (solo si hay búsqueda o acciones útiles)
        df_view = df_src
        if show_search or show_expand or (show_export and n_total >= 5):
            if show_search:
                c_q, c_exp, c_csv = st.columns([3.6, 0.9, 0.9], vertical_alignment="center", gap="small", wrap=False)
                with c_q:
                    q_txt = st.text_input(
                        "Buscar registros",
                        key=f"mv_q_{key}",
                        placeholder="Buscar registros...",
                        label_visibility="collapsed",
                    )
                if q_txt and q_txt.strip():
                    pat = q_txt.strip().lower()
                    str_cols = [c for c in df_view.columns if not pd.api.types.is_numeric_dtype(df_view[c]) and c != "foto_url"]
                    if str_cols:
                        mask = df_view[str_cols].astype(str).apply(
                            lambda col: col.str.lower().str.contains(pat, regex=False, na=False)
                        ).any(axis=1)
                        df_view = df_view[mask]
            else:
                c_sp, c_exp, c_csv = st.columns([3.6, 0.9, 0.9], vertical_alignment="center", gap="small", wrap=False)
                with c_sp:
                    if not title:
                        st.markdown(f'<span class="mv-dt-count-inline">{n_total:,} registros</span>', unsafe_allow_html=True)

            with c_exp:
                if show_expand:
                    if st.button("", key=f"mv_exp_{key}", icon=":material/open_in_full:", width="stretch", help="Ver tabla ampliada"):
                        _mivo_table_expand_dialog(title or "Detalle de registros", df_view, cfg_norm, column_order, totals)
            with c_csv:
                if show_export:
                    df_csv = df_view.drop(columns=["foto_url"], errors="ignore") if has_img else df_view
                    csv_data = df_csv.to_csv(index=False).encode("utf-8-sig")
                    fname = re.sub(r"[^a-zA-Z0-9_-]+", "_", (title or key).lower()).strip("_") or "tabla"
                    st.download_button(
                        "",
                        data=csv_data,
                        file_name=f"mivo_{fname}.csv",
                        mime="text/csv",
                        icon=":material/download:",
                        key=f"mv_csv_{key}",
                        width="stretch",
                        help="Exportar CSV",
                    )

        n_filtered = len(df_view)
        if n_filtered == 0:
            st.info("No se encontraron registros que coincidan con la búsqueda.")
            return

        # 3. Paginación para tablas extensas
        use_pag = (paginate is True) or (paginate == "auto" and n_filtered > page_size)
        df_page = df_view
        if use_pag:
            ps_key = f"mv_ps_{key}"
            pg_key = f"mv_pg_{key}"
            if ps_key not in st.session_state:
                st.session_state[ps_key] = page_size
            cur_ps = st.session_state[ps_key]
            tot_pages = 1 if cur_ps == "Todos" else max(1, (n_filtered + int(cur_ps) - 1) // int(cur_ps))
            cur_pg = max(1, min(st.session_state.get(pg_key, 1), tot_pages))
            st.session_state[pg_key] = cur_pg
            if cur_ps != "Todos":
                ini_idx = (cur_pg - 1) * int(cur_ps)
                fin_idx = min(n_filtered, ini_idx + int(cur_ps))
                df_page = df_view.iloc[ini_idx:fin_idx]
            else:
                ini_idx, fin_idx = 0, n_filtered

        # 4. Grid principal (sin índice técnico, altura de fila 44 px, ancho completo)
        st.dataframe(
            df_page,
            width="stretch",
            hide_index=True,
            height=height,
            column_config=cfg_norm,
            column_order=column_order,
            row_height=44,
            alt=alt or title or "Tabla analítica MIVO Vision",
        )

        # 5. Fila de totales corporativa (#EEF3FA) sobre el conjunto filtrado completo
        _mivo_render_totals_bar(_mivo_calc_totals(df_view, cfg_norm, totals))

        # 6. Controles de paginación al pie
        if use_pag:
            c_cnt, c_ps, c_prev, c_pg, c_next = st.columns([3.2, 1.3, 0.55, 1.1, 0.55], vertical_alignment="center", gap="small")
            with c_cnt:
                if n_filtered != n_total:
                    st.caption(f"Mostrando {ini_idx + 1:,}–{fin_idx:,} de {n_filtered:,} filtrados ({n_total:,} totales)")
                else:
                    st.caption(f"Mostrando {ini_idx + 1:,}–{fin_idx:,} de {n_filtered:,} registros")
            with c_ps:
                st.selectbox(
                    "Registros por página",
                    options=[10, 15, 25, 50, "Todos"],
                    key=ps_key,
                    label_visibility="collapsed",
                )
            with c_prev:
                if st.button("", key=f"mv_prev_{key}", icon=":material/chevron_left:", disabled=(cur_pg <= 1), width="stretch", help="Página anterior"):
                    st.session_state[pg_key] = cur_pg - 1
                    st.rerun()
            with c_pg:
                st.markdown(f'<div class="mv-dt-page-ind">{cur_pg} / {tot_pages}</div>', unsafe_allow_html=True)
            with c_next:
                if st.button("", key=f"mv_next_{key}", icon=":material/chevron_right:", disabled=(cur_pg >= tot_pages), width="stretch", help="Página siguiente"):
                    st.session_state[pg_key] = cur_pg + 1
                    st.rerun()

import re
from sqlalchemy import create_engine, text
from datetime import datetime, timedelta
import random
import os
import io

# --- Identidad del Producto (MIVO Vision) y del Cliente Conectado ---
PRODUCTO_NOMBRE     = "MIVO Vision"
PRODUCTO_SUBTITULO  = "Inteligencia de Negocios"
PRODUCTO_INTEGRADO  = "Integrado con MIVO 7.2"
PRODUCTO_FABRICANTE = "Mervis Technology C.A."

NOMBRE_EMPRESA = "Grupo FarmaMivo"   # Cliente / grupo empresarial conectado (encabezado superior)
SLOGAN_EMPRESA = f"{PRODUCTO_NOMBRE} · {PRODUCTO_SUBTITULO}"
ICONO_PAGINA   = ":material/monitoring:"

# Rutas de logotipos
#   - Logotipo oficial MIVO (panel lateral): coloque assets/mivo_logo.png (o .svg / .jpg)
#   - Logotipo del cliente (encabezado superior, discreto): assets/logo.png
RUTA_ASSETS   = os.path.join(os.path.dirname(__file__), "assets")
RUTA_LOGO     = os.path.join(RUTA_ASSETS, "logo.png")
RUTAS_LOGO_MIVO = [os.path.join(RUTA_ASSETS, n) for n in ("mivo_logo.svg", "mivo_logo.png", "mivo_logo.jpg", "mivo_logo.jpeg")]

# --- Configuración visual de la aplicación ---
st.set_page_config(
    page_title=f"{PRODUCTO_NOMBRE} | {NOMBRE_EMPRESA}",
    page_icon=ICONO_PAGINA,
    layout="wide",
    initial_sidebar_state="auto"
)

# --- Inyección de Estilos: Sistema de Diseño MIVO Vision (tokens centralizados) ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* =====================================================================
   0. TOKENS DE DISEÑO MIVO VISION (paleta, tipografía, espaciado)
   ===================================================================== */
:root {
    --mv-navy: #323366;          /* Azul marino corporativo: panel y navegación */
    --mv-navy-soft: #3d3e75;
    --mv-cyan: #0099CD;          /* Cyan tecnológico: acciones y navegación activa */
    --mv-green: #6FBE95;         /* Verde corporativo: indicadores positivos */
    --mv-purple: #772383;        /* Púrpura corporativo: Inteligencia Artificial */
    --mv-white: #FFFFFF;         /* Tarjetas y superficies */
    --mv-bg: #F4F7FC;            /* Fondo general */
    --mv-text: #1E293B;          /* Texto principal */
    --mv-text-2: #64748B;        /* Texto secundario */
    --mv-border: #E2E8F0;        /* Bordes y divisores */
    --mv-amber: #D97706;         /* Alertas preventivas */
    --mv-red: #DC2626;           /* Alertas críticas */
    --mv-green-text: #15803D;    /* Texto positivo */
    --mv-total-row: #EEF3FA;     /* Fila de totales */

    --mv-font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --mv-radius: 12px;
    --mv-gap: 16px;
    --mv-shadow: 0 1px 2px rgba(30, 41, 59, 0.04), 0 2px 8px rgba(30, 41, 59, 0.05);
    --mv-shadow-hover: 0 4px 14px rgba(30, 41, 59, 0.08);
    --mv-sidebar-w: 240px;
}

/* =====================================================================
   1. BASE: fondo, tipografía y jerarquía
   ===================================================================== */
.stApp {
    background: var(--mv-bg) !important;
    color: var(--mv-text);
    font-family: var(--mv-font);
}
html, body, .stApp, .stMain, [data-testid="stSidebar"], button, input, textarea, select {
    font-family: var(--mv-font) !important;
}
.stMain [data-testid="stMarkdownContainer"] p { font-size: 14px; }
.stMain h1 { font-size: 27px !important; }
.stMain h2 { font-size: 23px !important; }
.stMain h3 { font-size: 19px !important; }
.stMain h4 { font-size: 16px !important; }
.stMain h5, .stMain h6 { font-size: 15px !important; }
.stMain h1, .stMain h2, .stMain h3, .stMain h4, .stMain h5, .stMain h6 {
    color: var(--mv-text) !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em;
}
.stMain [data-testid="stWidgetLabel"] p,
.stMain [data-testid="stWidgetLabel"] label,
.stMain .stRadio label p,
.stMain .stCheckbox label p {
    color: var(--mv-text) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}
[data-testid="stCaptionContainer"], .stCaption { color: var(--mv-text-2) !important; font-size: 12.5px !important; }
.stMain hr { border-color: var(--mv-border) !important; }

/* Contenedor principal: márgenes consistentes */
.stMainBlockContainer, [data-testid="stMainBlockContainer"] {
    padding-top: 3.2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 100% !important;
}

/* Barra nativa de Streamlit: discreta (conserva el botón de abrir menú) */
[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
}
[data-testid="stAppDeployButton"] { display: none !important; }
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"] button {
    background: var(--mv-navy) !important;
    color: #ffffff !important;
    border-radius: 10px !important;
}
[data-testid="stExpandSidebarButton"] *,
[data-testid="stSidebarCollapsedControl"] button * { color: #ffffff !important; }

/* =====================================================================
   2. PANEL LATERAL CORPORATIVO MIVO VISION
   ===================================================================== */
section[data-testid="stSidebar"] {
    background: var(--mv-navy) !important;
    border-right: none !important;
    transition: width 0.22s ease, min-width 0.22s ease, max-width 0.22s ease, flex-basis 0.22s ease !important;
}
@media (min-width: 992px) {
    section[data-testid="stSidebar"]:not([aria-expanded="false"]) {
        width: var(--mv-sidebar-w) !important;
        min-width: var(--mv-sidebar-w) !important;
        max-width: var(--mv-sidebar-w) !important;
        flex: 0 0 var(--mv-sidebar-w) !important;
    }
    section[data-testid="stSidebar"]:not([aria-expanded="false"]) > div:first-child {
        width: var(--mv-sidebar-w) !important;
    }
    [data-testid="stSidebarCollapseButton"] { display: none !important; }
}
section[data-testid="stSidebar"] > div:first-child { background: var(--mv-navy) !important; }
[data-testid="stSidebarHeader"] {
    padding: 0.5rem 0.75rem 0 0.75rem !important;
    min-height: 1.2rem !important;
    height: auto !important;
}
[data-testid="stSidebarCollapseButton"] button { color: rgba(255, 255, 255, 0.75) !important; }
[data-testid="stSidebarCollapseButton"] button:hover { color: #ffffff !important; background: rgba(255,255,255,0.08) !important; }
[data-testid="stSidebarUserContent"] {
    padding: 0 0.9rem 1.2rem 0.9rem !important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.55rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: rgba(255, 255, 255, 0.86) !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.12) !important; margin: 0.4rem 0 !important; }

/* Identidad del producto */
.mv-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    padding: 2px 4px 14px 4px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    margin-bottom: 4px;
}
.mv-brand-mark {
    width: 38px; height: 38px; min-width: 38px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.08);
    display: flex; align-items: center; justify-content: center;
}
.mv-brand-logo { max-height: 38px; max-width: 120px; display: block; }
.mv-brand-name { color: #ffffff; font-size: 17px; font-weight: 700; line-height: 1.15; letter-spacing: -0.01em; white-space: nowrap; }
.mv-brand-sub { color: rgba(255, 255, 255, 0.70); font-size: 11.5px; font-weight: 500; margin-top: 2px; white-space: nowrap; }

/* Rótulos de sección del menú */
.mv-nav-section {
    color: rgba(255, 255, 255, 0.55);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 10px 6px 2px 6px;
}

/* Opciones del menú (botones nativos con iconografía lineal) */
.st-key-sb_menu [data-testid="stVerticalBlock"],
.st-key-sb_admin [data-testid="stVerticalBlock"] { gap: 3px !important; }
[data-testid="stSidebar"] [class*="st-key-menu_"] button {
    width: 100% !important;
    justify-content: flex-start !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: rgba(255, 255, 255, 0.84) !important;
    min-height: 40px !important;
    padding: 8px 12px !important;
    border-radius: 10px !important;
    transition: background 0.18s ease, color 0.18s ease !important;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button > div {
    justify-content: flex-start !important;
    width: 100%;
    gap: 10px;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button p {
    color: inherit !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    margin: 0 !important;
    white-space: nowrap;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button [data-testid="stIconMaterial"] {
    font-size: 20px !important;
    color: inherit !important;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button:hover {
    background: rgba(255, 255, 255, 0.08) !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button:focus-visible {
    outline: 2px solid rgba(255, 255, 255, 0.55) !important;
    outline-offset: 1px;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button[kind="primary"] {
    background: var(--mv-cyan) !important;
    color: #ffffff !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] [class*="st-key-menu_"] button[kind="primary"] p { font-weight: 600 !important; }
/* Inteligencia IA conserva su identidad púrpura en el ícono */
[data-testid="stSidebar"] .st-key-menu_sugerencias button:not([kind="primary"]) [data-testid="stIconMaterial"] { color: #c58bd0 !important; }

/* Pie del panel */
.mv-sb-footer {
    margin-top: auto;
    padding: 16px 6px 0 6px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    color: rgba(255, 255, 255, 0.72);
    font-size: 12px;
    line-height: 1.5;
}
.mv-sb-footer b { color: #ffffff; font-weight: 600; }

/* =====================================================================
   2b. BARRA DE FILTROS GENERALES, CHIPS ACTIVOS Y PANEL DERECHO
   ===================================================================== */
.st-key-mv_filterbar {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-radius: var(--mv-radius);
    box-shadow: var(--mv-shadow);
    padding: 12px 16px 14px 16px;
    margin: 6px 0 8px 0;
}
.st-key-mv_filterbar [data-testid="stWidgetLabel"] p {
    font-size: 12px !important;
    color: var(--mv-text-2) !important;
    font-weight: 600 !important;
    margin-bottom: 2px !important;
}
.st-key-mv_btn_more_filters button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 40px !important;
    box-shadow: none !important;
}
.st-key-mv_btn_more_filters button[kind="secondary"] {
    background: var(--mv-white) !important;
    color: var(--mv-navy) !important;
    border: 1px solid var(--mv-border) !important;
}
.st-key-mv_btn_more_filters button[kind="secondary"]:hover {
    border-color: var(--mv-cyan) !important;
    color: var(--mv-cyan) !important;
    background: #f0f9fd !important;
}
.st-key-mv_btn_more_filters button[kind="primary"] {
    background: var(--mv-navy) !important;
    color: #ffffff !important;
    border: 1px solid var(--mv-navy) !important;
}
.st-key-mv_btn_more_filters button p { color: inherit !important; font-size: 13px !important; }

/* Chips de filtros activos (etiquetas removibles) */
.st-key-mv_filter_chips {
    margin: 2px 0 10px 0;
    gap: 6px !important;
}
.st-key-mv_filter_chips [class*="st-key-chip_"] button {
    background: #e6f5fb !important;
    color: #0b5d7a !important;
    border: 1px solid #bae6fd !important;
    border-radius: 999px !important;
    min-height: 28px !important;
    padding: 2px 10px !important;
    box-shadow: none !important;
}
.st-key-mv_filter_chips [class*="st-key-chip_"] button:hover {
    background: #d0eef9 !important;
    border-color: var(--mv-cyan) !important;
}
.st-key-mv_filter_chips [class*="st-key-chip_"] button p {
    color: inherit !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}
.st-key-mv_filter_chips [class*="st-key-chip_"] button [data-testid="stIconMaterial"] {
    font-size: 15px !important;
}
.st-key-mv_btn_clear_bar button {
    background: transparent !important;
    color: var(--mv-text-2) !important;
    border: 1px dashed var(--mv-border) !important;
    border-radius: 999px !important;
    min-height: 28px !important;
    padding: 2px 10px !important;
    box-shadow: none !important;
}
.st-key-mv_btn_clear_bar button:hover {
    color: var(--mv-red) !important;
    border-color: var(--mv-red) !important;
    background: #fef2f2 !important;
}
.st-key-mv_btn_clear_bar button p { color: inherit !important; font-size: 12px !important; font-weight: 600 !important; }
.mv-chips-count {
    font-size: 12px; font-weight: 600; color: var(--mv-text-2);
    display: inline-flex; align-items: center; gap: 6px; padding: 4px 2px;
}

/* Panel desplegable derecho de Filtros Maestros */
[data-testid="stDialog"] [data-testid="stExpander"] details {
    background: var(--mv-white) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: var(--mv-radius) !important;
}
[data-testid="stDialog"] [data-testid="stExpander"] summary [data-testid="stIconMaterial"] {
    color: var(--mv-cyan) !important;
}
[data-testid="stDialog"] .st-key-dlg_btn_apply button {
    background: var(--mv-navy) !important;
    color: #ffffff !important;
    border: 1px solid var(--mv-navy) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
[data-testid="stDialog"] .st-key-dlg_btn_apply button:hover {
    background: var(--mv-navy-soft) !important;
}
[data-testid="stDialog"] .st-key-dlg_btn_apply button p { color: #ffffff !important; }
[data-testid="stDialog"] .st-key-dlg_btn_clear button {
    background: var(--mv-white) !important;
    color: var(--mv-text) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
.mv-cfg-kv {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 0; border-bottom: 1px solid var(--mv-border); font-size: 13px;
}
.mv-cfg-kv:last-child { border-bottom: none; }
.mv-cfg-k { color: var(--mv-text-2); font-weight: 500; }
.mv-cfg-v { color: var(--mv-text); font-weight: 600; }

/* =====================================================================
   3. ENCABEZADO SUPERIOR
   ===================================================================== */
.st-key-mv_topbar {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-radius: var(--mv-radius);
    box-shadow: var(--mv-shadow);
    padding: 10px 16px;
    margin-bottom: 8px;
}
.mv-top-company {
    display: flex; align-items: center; gap: 10px;
    color: var(--mv-text); font-size: 15px; font-weight: 600;
    min-width: 0;
}
.mv-top-company .mv-sep { color: var(--mv-border); font-weight: 400; }
.mv-top-company .mv-sede { color: var(--mv-text-2); font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mv-client-logo { height: 30px; width: auto; border-radius: 6px; display: block; }
.mv-top-meta {
    display: flex; align-items: center; justify-content: flex-end; gap: 14px; flex-wrap: wrap;
    font-size: 12.5px; color: var(--mv-text-2);
}
.mv-pill {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 10px; border-radius: 999px;
    font-size: 12px; font-weight: 600; white-space: nowrap;
}
.mv-pill .mv-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.mv-pill-ok { background: #ecfdf3; color: var(--mv-green-text); }
.mv-pill-ok .mv-dot { background: var(--mv-green-text); }
.mv-pill-warn { background: #fff7ed; color: var(--mv-amber); }
.mv-pill-warn .mv-dot { background: var(--mv-amber); }
.mv-pill-crit { background: #fef2f2; color: var(--mv-red); }
.mv-pill-crit .mv-dot { background: var(--mv-red); }
.mv-meta-item { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }
.st-key-mv_btn_refresh button {
    background: var(--mv-white) !important;
    color: var(--mv-cyan) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 36px !important;
    min-width: 110px !important;
    white-space: nowrap !important;
    box-shadow: none !important;
}
.st-key-mv_btn_refresh button:hover { border-color: var(--mv-cyan) !important; background: #f0f9fd !important; }
.st-key-mv_btn_refresh button p { color: inherit !important; font-size: 13px !important; }
.st-key-mv_btn_toggle_sb button {
    background: var(--mv-white) !important;
    color: var(--mv-navy) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: 10px !important;
    min-height: 36px !important;
    min-width: 38px !important;
    padding: 0 8px !important;
    box-shadow: none !important;
}
.st-key-mv_btn_toggle_sb button:hover { border-color: var(--mv-cyan) !important; color: var(--mv-cyan) !important; background: #f0f9fd !important; }
.mv-ia-banner {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-left: 4px solid var(--mv-purple);
    border-radius: var(--mv-radius);
    padding: 14px 18px;
    box-shadow: var(--mv-shadow);
    display: flex;
    align-items: center;
    gap: 14px;
}
.mv-ia-banner-ico {
    width: 40px; height: 40px; min-width: 40px; border-radius: 10px;
    background: #f3e8f5;
    display: flex; align-items: center; justify-content: center;
}
.mv-ia-banner-title { color: var(--mv-text); font-size: 15px; font-weight: 700; line-height: 1.25; }
.mv-ia-banner-sub { color: var(--mv-text-2); font-size: 13px; margin-top: 2px; }
.st-key-mv_btn_go_ia button {
    background: var(--mv-purple) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    min-height: 38px !important;
}
.st-key-mv_btn_go_ia button:hover { filter: brightness(1.08); }
.st-key-mv_btn_go_ia button p { color: #ffffff !important; font-size: 13px !important; }

/* =====================================================================
   3b. MIVO VISION IA (Identidad púrpura #772383 + 4 categorías)
   ===================================================================== */
.mv-ia-hero {
    background: var(--mv-navy);
    border-radius: var(--mv-radius);
    padding: 20px 24px;
    margin: 10px 0 8px 0;
    color: #ffffff;
    box-shadow: var(--mv-shadow);
}
.mv-ia-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 14px;
}
.mv-ia-hero-brand {
    display: flex;
    align-items: center;
    gap: 14px;
}
.mv-ia-hero-badge {
    width: 48px; height: 48px; min-width: 48px;
    border-radius: 12px;
    background: var(--mv-purple);
    display: flex; align-items: center; justify-content: center;
}
.mv-ia-hero-title { font-size: 24px; font-weight: 700; color: #ffffff; line-height: 1.18; letter-spacing: -0.01em; }
.mv-ia-hero-sub { font-size: 13.5px; color: rgba(255, 255, 255, 0.78); margin-top: 2px; }
.mv-ia-hero-foot {
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12.5px;
    color: rgba(255, 255, 255, 0.80);
}
.mv-ia-period-pill {
    background: rgba(119, 35, 131, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.22);
    color: #ffffff;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
}
.mv-ia-cat-card {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-radius: var(--mv-radius);
    padding: 18px 20px;
    box-shadow: var(--mv-shadow);
    min-height: 136px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 12px;
}
.mv-ia-cat-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}
.mv-ia-cat-ico {
    width: 40px; height: 40px; min-width: 40px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
}
.mv-ia-cat-metric {
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    white-space: nowrap;
}
.mv-ia-cat-title { font-size: 16px; font-weight: 700; color: var(--mv-navy); line-height: 1.25; }
.mv-ia-cat-desc { font-size: 13px; color: var(--mv-text-2); line-height: 1.4; }
.mv-ia-insight {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-left: 4px solid var(--mv-purple);
    border-radius: var(--mv-radius);
    padding: 16px 18px;
    box-shadow: var(--mv-shadow);
    margin-bottom: 12px;
}
.mv-ia-insight-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 8px;
}
.mv-ia-insight-left {
    display: flex;
    align-items: center;
    gap: 10px;
}
.mv-ia-insight-ico {
    width: 34px; height: 34px; min-width: 34px;
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
}
.mv-ia-insight-title { font-size: 15px; font-weight: 700; color: var(--mv-text); line-height: 1.25; }
.mv-ia-insight-meta {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
}
.mv-ia-tag {
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 999px;
    white-space: nowrap;
}
.mv-ia-tag-mod { background: #f1f5f9; color: var(--mv-navy); border: 1px solid var(--mv-border); }
.mv-ia-tag-date { background: #f8fafc; color: var(--mv-text-2); border: 1px solid var(--mv-border); }
.mv-ia-insight-body { font-size: 13.5px; color: var(--mv-text); line-height: 1.5; }
.mv-ia-insight-body b { color: var(--mv-navy); }
.st-key-mv_ia_section .stTabs [data-baseweb="tab"] {
    padding: 7px 14px !important;
    border-radius: 8px !important;
}
.st-key-mv_ia_section .stTabs [aria-selected="true"] {
    background: var(--mv-purple) !important;
    color: #ffffff !important;
    border-radius: 8px !important;
}

/* Título de módulo */
.mv-module-head { display: flex; align-items: center; gap: 12px; margin: 14px 0 6px 0; }
.mv-module-icon {
    width: 40px; height: 40px; min-width: 40px; border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
}
.mv-module-title { color: var(--mv-text); font-size: 23px; font-weight: 700; line-height: 1.2; letter-spacing: -0.01em; }
.mv-module-desc { color: var(--mv-text-2); font-size: 13px; margin-top: 2px; }

/* =====================================================================
   4. TARJETAS KPI (estructura existente, estilo corporativo sobrio)
   ===================================================================== */
.kpi-modern-card {
    background: var(--mv-white);
    border-radius: var(--mv-radius);
    border: 1px solid var(--mv-border);
    padding: 16px 16px 4px 16px;
    box-shadow: var(--mv-shadow);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 150px;
    overflow: hidden;
    transition: box-shadow 0.2s ease;
    margin-bottom: 6px;
}
.kpi-modern-card:hover { box-shadow: var(--mv-shadow-hover); }
.kpi-modern-top { display: flex; align-items: center; gap: 13px; }
.kpi-modern-circle {
    width: 46px; height: 46px; min-width: 46px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    box-shadow: none !important;
}
.kpi-modern-meta { display: flex; flex-direction: column; min-width: 0; }
.kpi-modern-title { font-size: 14px; font-weight: 600; color: var(--mv-text-2); line-height: 1.25; }
.kpi-modern-value { font-size: clamp(1.15rem, 1.7vw, 1.6rem); font-weight: 700; color: var(--mv-text); line-height: 1.2; letter-spacing: -0.02em; }
.kpi-modern-sub { font-size: 12px; font-weight: 600; margin-top: 2px; line-height: 1.25; }
.kpi-modern-chart { margin: 8px -16px 0 -16px; line-height: 0; }
.kpi-spark-full { width: 100%; height: 40px; display: block; }

.kpi-modern-compact { padding: 12px 12px 4px 12px; min-height: 122px; }
.kpi-modern-compact .kpi-modern-top { gap: 9px; }
.kpi-modern-compact .kpi-modern-circle { width: 36px; height: 36px; min-width: 36px; border-radius: 10px; }
.kpi-modern-compact .kpi-modern-circle svg { width: 19px; height: 19px; }
.kpi-modern-compact .kpi-modern-title { font-size: 12.5px; }
.kpi-modern-compact .kpi-modern-value { font-size: clamp(1rem, 1.3vw, 1.25rem); }
.kpi-modern-compact .kpi-modern-sub { font-size: 11.5px; }
.kpi-modern-compact .kpi-modern-chart { margin: 6px -12px 0 -12px; }
.kpi-modern-compact .kpi-spark-full { height: 28px; }

/* Métricas nativas */
[data-testid="stMetric"] {
    background: var(--mv-white) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: var(--mv-radius) !important;
    padding: 14px 16px !important;
    box-shadow: var(--mv-shadow) !important;
}
[data-testid="stMetricLabel"] p { color: var(--mv-text-2) !important; font-weight: 600 !important; }
[data-testid="stMetricValue"] { color: var(--mv-text) !important; font-weight: 700 !important; }

/* =====================================================================
   5. COMPONENTES: pestañas, botones, tablas, gráficos, alertas
   ===================================================================== */
.stTabs [data-baseweb="tab-list"] {
    background: var(--mv-white) !important;
    border-radius: var(--mv-radius) !important;
    padding: 4px !important;
    gap: 4px !important;
    border: 1px solid var(--mv-border) !important;
    box-shadow: none !important;
}
.stTabs [data-baseweb="tab"] {
    color: var(--mv-text-2) !important;
    border-radius: 8px !important;
    padding: 7px 14px !important;
    font-weight: 600 !important;
    border: none !important;
    transition: background 0.18s ease, color 0.18s ease !important;
}
.stTabs [data-baseweb="tab"] p { color: inherit !important; font-size: 13.5px !important; }
.stTabs [data-baseweb="tab"]:hover { color: var(--mv-text) !important; background: var(--mv-bg) !important; }
.stTabs [aria-selected="true"] {
    background: var(--mv-cyan) !important;
    color: #ffffff !important;
    box-shadow: none !important;
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

.stMain .stButton > button[kind="primary"] {
    background: var(--mv-cyan) !important;
    border-color: var(--mv-cyan) !important;
    color: #ffffff !important;
}

[data-testid="stDataFrame"] {
    background: var(--mv-white) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: var(--mv-radius) !important;
    box-shadow: var(--mv-shadow) !important;
    overflow: hidden !important;
}
[data-testid="stPlotlyChart"] {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-radius: var(--mv-radius);
    padding: 8px;
    box-shadow: var(--mv-shadow);
}
.stMain [data-testid="stExpander"] details {
    background: var(--mv-white);
    border: 1px solid var(--mv-border) !important;
    border-radius: var(--mv-radius) !important;
}
[data-testid="stAlert"] { border-radius: var(--mv-radius) !important; }


/* =====================================================================
   5b. ENTERPRISE DATA GRID (MivoDataTable)
   ===================================================================== */
[class*="st-key-mv_grid_"] {
    background: var(--mv-white);
    border: 1px solid var(--mv-border);
    border-radius: var(--mv-radius);
    box-shadow: var(--mv-shadow);
    padding: 0 0 8px 0;
    margin-bottom: 14px;
    overflow: hidden;
}
[class*="st-key-mv_grid_"] > [data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}
[class*="st-key-mv_grid_"] [data-testid="stHorizontalBlock"] {
    padding: 4px 12px 0 12px;
}
[class*="st-key-mv_grid_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
[class*="st-key-mv_grid_"] [data-testid="stHorizontalBlock"] > [data-testid="column"] {
    min-width: 0 !important;
}
[class*="st-key-mv_grid_"] [data-testid="stDataFrame"] {
    border: none !important;
    border-top: 1px solid var(--mv-border) !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    overflow-x: auto !important;
}
.mv-dt-header {
    background: var(--mv-navy);
    color: #ffffff;
    padding: 11px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}
.mv-dt-title {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    font-size: 14.5px;
    font-weight: 600;
    color: #ffffff;
    letter-spacing: -0.01em;
}
.mv-dt-badge {
    background: rgba(255, 255, 255, 0.14);
    color: #ffffff;
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
    white-space: nowrap;
}
.mv-dt-count-inline {
    font-size: 12px;
    font-weight: 600;
    color: var(--mv-text-2);
}
[class*="st-key-mv_grid_"] [class*="st-key-mv_exp_"] button,
[class*="st-key-mv_grid_"] [class*="st-key-mv_csv_"] button,
[class*="st-key-mv_grid_"] [class*="st-key-mv_prev_"] button,
[class*="st-key-mv_grid_"] [class*="st-key-mv_next_"] button {
    background: var(--mv-white) !important;
    color: var(--mv-cyan) !important;
    border: 1px solid var(--mv-border) !important;
    border-radius: 8px !important;
    min-height: 36px !important;
    padding: 0 6px !important;
    box-shadow: none !important;
}
[class*="st-key-mv_grid_"] [class*="st-key-mv_exp_"] button:hover,
[class*="st-key-mv_grid_"] [class*="st-key-mv_csv_"] button:hover,
[class*="st-key-mv_grid_"] [class*="st-key-mv_prev_"] button:hover,
[class*="st-key-mv_grid_"] [class*="st-key-mv_next_"] button:hover {
    border-color: var(--mv-cyan) !important;
    background: #f0f9fd !important;
}
.mv-dt-totals {
    background: var(--mv-total-row);
    border-top: 1px solid var(--mv-border);
    padding: 9px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
}
.mv-dt-tot-tag {
    font-size: 12.5px;
    font-weight: 700;
    color: var(--mv-navy);
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.mv-dt-tot-items {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 18px;
}
.mv-dt-tot-item {
    display: inline-flex;
    align-items: baseline;
    gap: 6px;
}
.mv-dt-tot-lbl { font-size: 12px; color: var(--mv-text-2); font-weight: 500; }
.mv-dt-tot-val { font-size: 13.5px; color: var(--mv-text); font-weight: 700; }
.mv-dt-tot-money { color: var(--mv-cyan); }
.mv-dt-page-ind {
    background: var(--mv-navy);
    color: #ffffff;
    font-size: 12px;
    font-weight: 600;
    border-radius: 8px;
    padding: 6px 10px;
    text-align: center;
    white-space: nowrap;
}

/* Etiquetas / badges */
.badge-lab {
    display: inline-block; padding: 3px 10px; border-radius: 9999px;
    font-size: 12px; font-weight: 600; letter-spacing: 0.02em;
}
.badge-pfizer { background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }
.badge-novartis { background: #f3e8f5; color: var(--mv-purple); border: 1px solid #e4cbe8; }
.badge-leti { background: #ecfdf3; color: var(--mv-green-text); border: 1px solid #c7ecd7; }
.badge-calox { background: #fff7ed; color: var(--mv-amber); border: 1px solid #fed7aa; }
.badge-other { background: #f1f5f9; color: var(--mv-text-2); border: 1px solid var(--mv-border); }

/* =====================================================================
   6. DISEÑO ADAPTABLE (1920 / 1366 / 1024 / 768 / 390 / 360 px)
   ===================================================================== */
/* Filas de tarjetas KPI: se reorganizan en varias líneas en vez de comprimirse */
[data-testid="stHorizontalBlock"]:has(.kpi-modern-card) { flex-wrap: wrap !important; row-gap: 12px !important; }
[data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="column"] {
    flex: 1 1 215px !important; min-width: 215px !important;
}
[data-testid="stHorizontalBlock"]:has(.kpi-modern-compact) > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"]:has(.kpi-modern-compact) > [data-testid="column"] {
    flex: 1 1 165px !important; min-width: 165px !important;
}

/* Laptops medianas y tablets (481–1200 px): cuadrícula 2x2 simétrica y sin recortes de botones/fechas */
@media (min-width: 481px) and (max-width: 1200px) {
    .stMainBlockContainer, [data-testid="stMainBlockContainer"] {
        padding-left: 1.2rem !important; padding-right: 1.2rem !important;
    }
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: 8px !important; }
    .st-key-mv_filterbar [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: 10px !important; }
    .st-key-mv_filterbar [data-testid="stColumn"], .st-key-mv_filterbar [data-testid="column"] {
        flex: 1 1 calc(50% - 8px) !important; min-width: calc(50% - 8px) !important;
    }
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card):not(:has(.kpi-modern-compact)) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card):not(:has(.kpi-modern-compact)) > [data-testid="column"] {
        flex: 1 1 calc(50% - 10px) !important; min-width: calc(50% - 10px) !important;
    }
}
@media (min-width: 769px) and (max-width: 1120px) {
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2),
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) {
        flex: 1 1 55% !important; min-width: 240px !important;
    }
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3),
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(3) {
        flex: 1 1 55% !important; min-width: 220px !important;
    }
    .mv-top-meta { justify-content: flex-start; }
}
@media (max-width: 991px) {
    .st-key-mv_topbar [data-testid="stColumn"]:has(.st-key-mv_btn_toggle_sb),
    .st-key-mv_topbar [data-testid="column"]:has(.st-key-mv_btn_toggle_sb) { display: none !important; }
}
@media (max-width: 768px) {
    .stMainBlockContainer, [data-testid="stMainBlockContainer"] {
        padding-top: 3.4rem !important; padding-left: 0.75rem !important; padding-right: 0.75rem !important;
    }
    [data-testid="stSidebar"][aria-expanded="true"] {
        width: min(280px, 86vw) !important; min-width: min(280px, 86vw) !important; max-width: min(280px, 86vw) !important;
    }
    .st-key-mv_topbar { padding: 10px 12px; }
    .st-key-mv_topbar [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 8px !important; }
    .st-key-mv_topbar [data-testid="stColumn"]:has(.st-key-mv_btn_toggle_sb),
    .st-key-mv_topbar [data-testid="column"]:has(.st-key-mv_btn_toggle_sb) { display: none !important; }
    .st-key-mv_topbar [data-testid="stColumn"], .st-key-mv_topbar [data-testid="column"] {
        flex: 1 1 100% !important; min-width: 100% !important;
    }
    .st-key-mv_filterbar { padding: 10px 12px 12px 12px; }
    .st-key-mv_filterbar [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 8px !important; }
    .st-key-mv_filterbar [data-testid="stColumn"], .st-key-mv_filterbar [data-testid="column"] {
        flex: 1 1 100% !important; min-width: 100% !important;
    }
    .mv-top-meta { justify-content: flex-start; margin-bottom: 4px; }
    .mv-module-title { font-size: 21px; }
    .mv-ia-hero { padding: 16px 16px; }
    .mv-ia-hero-title { font-size: 20px; }
    .mv-dt-header { flex-wrap: wrap; padding: 10px 12px; }
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="column"] {
        flex: 1 1 calc(50% - 8px) !important; min-width: calc(50% - 8px) !important;
    }
}
@media (max-width: 480px) {
    .stMainBlockContainer, [data-testid="stMainBlockContainer"] {
        padding-left: 0.6rem !important; padding-right: 0.6rem !important;
    }
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-card) > [data-testid="column"],
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-compact) > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"]:has(.kpi-modern-compact) > [data-testid="column"] {
        flex: 1 1 100% !important; min-width: 100% !important; max-width: 100% !important;
    }
    .mv-top-company { font-size: 13.5px; }
    .mv-dt-totals { padding: 8px 12px; gap: 8px; }
}
</style>
""", unsafe_allow_html=True)

# --- Ventana de días para los gráficos diarios ---
def calcular_corte_diario(serie_fechas, dias=31):
    """Devuelve la fecha mínima a mostrar en gráficos diarios.
    - Si todas las fechas están en un mismo mes: desde la primera fecha (mes completo, incluye el día 1).
    - Si abarcan varios meses: los últimos `dias` días incluyendo la fecha máxima."""
    fechas = pd.to_datetime(serie_fechas)
    if fechas.dt.to_period("M").nunique() <= 1:
        return fechas.min()
    return fechas.max() - pd.Timedelta(days=dias - 1)

# --- Conexión a MySQL en vivo ---
@st.cache_resource
def get_db_engine():
    if "mysql" in st.secrets:
        cfg = st.secrets["mysql"]
        # URL.create escapa correctamente contraseñas con caracteres especiales (%, ^, *, {, etc.)
        from sqlalchemy.engine import URL
        url = URL.create(
            "mysql+pymysql",
            username=cfg["user"],
            password=cfg["password"],
            host=cfg["host"],
            port=int(cfg["port"]),
            database=cfg["database"],
        )
        # pool_pre_ping: verifica la conexión antes de usarla y reconecta si el servidor la cerró por inactividad.
        # pool_recycle: renueva conexiones cada 4 min (por debajo del wait_timeout típico de hosting compartido).
        return create_engine(
            url,
            pool_pre_ping=True,
            pool_recycle=240,
            pool_size=5,
            max_overflow=5,
            pool_timeout=30,
            connect_args={"connect_timeout": 15, "read_timeout": 120, "write_timeout": 120},
        )
    return None

# --- Generador de Datos Mock de Simulación Normalizado ---
@st.cache_data
def generar_datos_prueba():
    hoy = datetime.now().date()
    
    # 1. Maestro Sucursales (con Zona y Código de 4 chars) - Grupo Farmamivo / Farmacia La Corina
    sucursales = [
        {"id_sucursal": 1, "codigo_sucursal": "F001", "nombre": "Farmacia La Corina (Sede Principal)", "ciudad": "Puerto Cabello", "zona": "Carabobo"},
        {"id_sucursal": 2, "codigo_sucursal": "F002", "nombre": "Farmacia La corina 2", "ciudad": "Puerto Cabello", "zona": "Carabobo"},
        {"id_sucursal": 3, "codigo_sucursal": "F003", "nombre": "Farmacia Morillo", "ciudad": "Valencia", "zona": "Carabobo"},
        {"id_sucursal": 4, "codigo_sucursal": "F004", "nombre": "Farmacia farmavital", "ciudad": "Guacara", "zona": "Carabobo"},
        {"id_sucursal": 5, "codigo_sucursal": "F005", "nombre": "Farmacia Descuento a su salud", "ciudad": "San Diego", "zona": "Carabobo"}
    ]
    df_suc = pd.DataFrame(sucursales)

    # 2. Maestro Líneas Homologadas MIVO 7.1 (13 Líneas Maestras Oficiales)
    lineas = [
        {"id_linea": 1, "codigo_linea": "LIN001", "descripcion_linea": "01 Especialidades farmacéuticas"},
        {"id_linea": 2, "codigo_linea": "LIN002", "descripcion_linea": "02 Sueros y soluciones"},
        {"id_linea": 3, "codigo_linea": "LIN003", "descripcion_linea": "03 Productos naturales y bienestar"},
        {"id_linea": 4, "codigo_linea": "LIN004", "descripcion_linea": "04 Cuidado personal e higiene"},
        {"id_linea": 5, "codigo_linea": "LIN005", "descripcion_linea": "05 Dermocosmética y belleza"},
        {"id_linea": 6, "codigo_linea": "LIN006", "descripcion_linea": "06 Productos infantiles y maternidad"},
        {"id_linea": 7, "codigo_linea": "LIN007", "descripcion_linea": "07 Dispositivos médicos y rehabilitación"},
        {"id_linea": 8, "codigo_linea": "LIN008", "descripcion_linea": "08 Material médico y primeros auxilios"},
        {"id_linea": 9, "codigo_linea": "LIN009", "descripcion_linea": "09 Alimentos y bebidas"},
        {"id_linea": 10, "codigo_linea": "LIN010", "descripcion_linea": "10 Productos veterinarios"},
        {"id_linea": 11, "codigo_linea": "LIN011", "descripcion_linea": "11 Hogar y uso doméstico"},
        {"id_linea": 12, "codigo_linea": "LIN012", "descripcion_linea": "12 Accesorios y otros productos"},
        {"id_linea": 13, "codigo_linea": "LIN013", "descripcion_linea": "13 Servicios"}
    ]
    df_lineas = pd.DataFrame(lineas)

    # 3. Maestro Sublíneas Homologadas MIVO 7.1 (Catálogo Estándar Farma Center)
    sublineas = [
        # Línea 01: Especialidades Farmacéuticas
        {"id_sublinea": 1, "codigo_sublinea": "0101", "descripcion_sublinea": "Analgésicos y antipiréticos", "id_linea": 1},
        {"id_sublinea": 2, "codigo_sublinea": "0102", "descripcion_sublinea": "Antiinflamatorios", "id_linea": 1},
        {"id_sublinea": 3, "codigo_sublinea": "0103", "descripcion_sublinea": "Cardiovasculares", "id_linea": 1},
        {"id_sublinea": 4, "codigo_sublinea": "0104", "descripcion_sublinea": "Respiratorios", "id_linea": 1},
        {"id_sublinea": 5, "codigo_sublinea": "0105", "descripcion_sublinea": "Gastrointestinales", "id_linea": 1},
        {"id_sublinea": 6, "codigo_sublinea": "0106", "descripcion_sublinea": "Antialérgicos", "id_linea": 1},
        {"id_sublinea": 7, "codigo_sublinea": "0107", "descripcion_sublinea": "Dermatológicos", "id_linea": 1},
        {"id_sublinea": 8, "codigo_sublinea": "0108", "descripcion_sublinea": "Oftálmicos y óticos", "id_linea": 1},
        {"id_sublinea": 9, "codigo_sublinea": "0109", "descripcion_sublinea": "Preparados hormonales", "id_linea": 1},
        {"id_sublinea": 10, "codigo_sublinea": "0110", "descripcion_sublinea": "Antidiabéticos", "id_linea": 1},
        {"id_sublinea": 11, "codigo_sublinea": "0111", "descripcion_sublinea": "Vitaminas y minerales", "id_linea": 1},
        {"id_sublinea": 12, "codigo_sublinea": "0112", "descripcion_sublinea": "Sistema nervioso", "id_linea": 1},
        {"id_sublinea": 13, "codigo_sublinea": "0113", "descripcion_sublinea": "Antifúngicos", "id_linea": 1},
        {"id_sublinea": 14, "codigo_sublinea": "0114", "descripcion_sublinea": "Otros preparados farmacéuticos", "id_linea": 1},
        # Línea 02: Sueros y soluciones
        {"id_sublinea": 15, "codigo_sublinea": "0201", "descripcion_sublinea": "Soluciones fisiológicas", "id_linea": 2},
        {"id_sublinea": 16, "codigo_sublinea": "0202", "descripcion_sublinea": "Soluciones intravenosas", "id_linea": 2},
        {"id_sublinea": 17, "codigo_sublinea": "0203", "descripcion_sublinea": "Soluciones de rehidratación", "id_linea": 2},
        {"id_sublinea": 18, "codigo_sublinea": "0204", "descripcion_sublinea": "Otras soluciones", "id_linea": 2},
        # Línea 03: Productos naturales y bienestar
        {"id_sublinea": 19, "codigo_sublinea": "0301", "descripcion_sublinea": "Productos naturales", "id_linea": 3},
        {"id_sublinea": 20, "codigo_sublinea": "0302", "descripcion_sublinea": "Suplementos y complementos nutricionales", "id_linea": 3},
        {"id_sublinea": 21, "codigo_sublinea": "0303", "descripcion_sublinea": "Productos de bienestar", "id_linea": 3},
        # Línea 04: Cuidado personal e higiene
        {"id_sublinea": 22, "codigo_sublinea": "0401", "descripcion_sublinea": "Cuidado del cabello", "id_linea": 4},
        {"id_sublinea": 23, "codigo_sublinea": "0402", "descripcion_sublinea": "Higiene bucal", "id_linea": 4},
        {"id_sublinea": 24, "codigo_sublinea": "0403", "descripcion_sublinea": "Jabones y limpieza personal", "id_linea": 4},
        {"id_sublinea": 25, "codigo_sublinea": "0404", "descripcion_sublinea": "Desodorantes", "id_linea": 4},
        {"id_sublinea": 26, "codigo_sublinea": "0405", "descripcion_sublinea": "Cuidado femenino", "id_linea": 4},
        {"id_sublinea": 27, "codigo_sublinea": "0406", "descripcion_sublinea": "Higiene íntima y preservativos", "id_linea": 4},
        {"id_sublinea": 28, "codigo_sublinea": "0407", "descripcion_sublinea": "Repelentes", "id_linea": 4},
        {"id_sublinea": 29, "codigo_sublinea": "0408", "descripcion_sublinea": "Cuidado de las uñas", "id_linea": 4},
        # Línea 05: Dermocosmética y belleza
        {"id_sublinea": 30, "codigo_sublinea": "0501", "descripcion_sublinea": "Cuidado de la piel", "id_linea": 5},
        {"id_sublinea": 31, "codigo_sublinea": "0502", "descripcion_sublinea": "Cosmética dermatológica", "id_linea": 5},
        {"id_sublinea": 32, "codigo_sublinea": "0503", "descripcion_sublinea": "Maquillaje", "id_linea": 5},
        {"id_sublinea": 33, "codigo_sublinea": "0504", "descripcion_sublinea": "Tratamientos cosméticos", "id_linea": 5},
        # Línea 06: Productos infantiles y maternidad
        {"id_sublinea": 34, "codigo_sublinea": "0601", "descripcion_sublinea": "Pañales", "id_linea": 6},
        {"id_sublinea": 35, "codigo_sublinea": "0602", "descripcion_sublinea": "Higiene infantil", "id_linea": 6},
        {"id_sublinea": 36, "codigo_sublinea": "0603", "descripcion_sublinea": "Accesorios infantiles", "id_linea": 6},
        {"id_sublinea": 37, "codigo_sublinea": "0604", "descripcion_sublinea": "Leches infantiles", "id_linea": 6},
        {"id_sublinea": 38, "codigo_sublinea": "0605", "descripcion_sublinea": "Productos de maternidad", "id_linea": 6},
        # Línea 07: Dispositivos médicos y rehabilitación
        {"id_sublinea": 39, "codigo_sublinea": "0701", "descripcion_sublinea": "Accesorios de rehabilitación", "id_linea": 7},
        {"id_sublinea": 40, "codigo_sublinea": "0702", "descripcion_sublinea": "Productos para incontinencia", "id_linea": 7},
        {"id_sublinea": 41, "codigo_sublinea": "0703", "descripcion_sublinea": "Dispositivos de medición y diagnóstico", "id_linea": 7},
        {"id_sublinea": 42, "codigo_sublinea": "0704", "descripcion_sublinea": "Accesorios médicos", "id_linea": 7},
        {"id_sublinea": 43, "codigo_sublinea": "0705", "descripcion_sublinea": "Productos oftálmicos no medicinales", "id_linea": 7},
        # Línea 08: Material médico y primeros auxilios
        {"id_sublinea": 44, "codigo_sublinea": "0801", "descripcion_sublinea": "Material de curación", "id_linea": 8},
        {"id_sublinea": 45, "codigo_sublinea": "0802", "descripcion_sublinea": "Primeros auxilios", "id_linea": 8},
        {"id_sublinea": 46, "codigo_sublinea": "0803", "descripcion_sublinea": "Material médico desechable", "id_linea": 8},
        {"id_sublinea": 47, "codigo_sublinea": "0804", "descripcion_sublinea": "Envases y frascos de uso médico", "id_linea": 8},
        # Línea 09: Alimentos y bebidas
        {"id_sublinea": 48, "codigo_sublinea": "0901", "descripcion_sublinea": "Alimentos", "id_linea": 9},
        {"id_sublinea": 49, "codigo_sublinea": "0902", "descripcion_sublinea": "Leches y productos nutricionales", "id_linea": 9},
        {"id_sublinea": 50, "codigo_sublinea": "0903", "descripcion_sublinea": "Bebidas", "id_linea": 9},
        {"id_sublinea": 51, "codigo_sublinea": "0904", "descripcion_sublinea": "Bebidas energéticas y nutritivas", "id_linea": 9},
        {"id_sublinea": 52, "codigo_sublinea": "0905", "descripcion_sublinea": "Golosinas", "id_linea": 9},
        {"id_sublinea": 53, "codigo_sublinea": "0906", "descripcion_sublinea": "Helados", "id_linea": 9},
        # Línea 10: Productos veterinarios
        {"id_sublinea": 54, "codigo_sublinea": "1001", "descripcion_sublinea": "Productos para mascotas", "id_linea": 10},
        {"id_sublinea": 55, "codigo_sublinea": "1002", "descripcion_sublinea": "Productos veterinarios", "id_linea": 10},
        # Línea 11: Hogar y uso doméstico
        {"id_sublinea": 56, "codigo_sublinea": "1101", "descripcion_sublinea": "Productos para el hogar", "id_linea": 11},
        {"id_sublinea": 57, "codigo_sublinea": "1102", "descripcion_sublinea": "Productos para el calzado", "id_linea": 11},
        # Línea 12: Accesorios y otros productos
        {"id_sublinea": 58, "codigo_sublinea": "1201", "descripcion_sublinea": "Pilas y baterías", "id_linea": 12},
        {"id_sublinea": 59, "codigo_sublinea": "1202", "descripcion_sublinea": "Útiles escolares", "id_linea": 12},
        {"id_sublinea": 60, "codigo_sublinea": "1203", "descripcion_sublinea": "Cámaras y rollos", "id_linea": 12},
        {"id_sublinea": 61, "codigo_sublinea": "1204", "descripcion_sublinea": "Tarjetas y papeletas", "id_linea": 12},
        {"id_sublinea": 62, "codigo_sublinea": "1205", "descripcion_sublinea": "Accesorios diversos", "id_linea": 12},
        # Línea 13: Servicios
        {"id_sublinea": 63, "codigo_sublinea": "1301", "descripcion_sublinea": "Servicios telefónicos", "id_linea": 13},
        {"id_sublinea": 64, "codigo_sublinea": "1302", "descripcion_sublinea": "Otros servicios", "id_linea": 13}
    ]
    df_sublineas = pd.DataFrame(sublineas)

    # 4. Maestro Laboratorios (Código de 6 chars)
    laboratorios = [
        {"id_laboratorio": 1, "codigo_laboratorio": "LAB001", "nombre_laboratorio": "Pfizer"},
        {"id_laboratorio": 2, "codigo_laboratorio": "LAB002", "nombre_laboratorio": "Bayer"},
        {"id_laboratorio": 3, "codigo_laboratorio": "LAB003", "nombre_laboratorio": "Calox"},
        {"id_laboratorio": 4, "codigo_laboratorio": "LAB004", "nombre_laboratorio": "Leti"},
        {"id_laboratorio": 5, "codigo_laboratorio": "LAB005", "nombre_laboratorio": "Genven"},
        {"id_laboratorio": 6, "codigo_laboratorio": "LAB006", "nombre_laboratorio": "Merck"},
        {"id_laboratorio": 7, "codigo_laboratorio": "LAB007", "nombre_laboratorio": "Novartis"},
        {"id_laboratorio": 8, "codigo_laboratorio": "LAB008", "nombre_laboratorio": "Sanofi"}
    ]
    df_labs = pd.DataFrame(laboratorios)

    # 4. Maestro Tipos de Proveedor Oficial MIVO 7.1 (Naturaleza Principal)
    tipos_proveedor = [
        {"id_tipo_proveedor": 1, "codigo_tipo_proveedor": "01", "descripcion": "Mercancía"},
        {"id_tipo_proveedor": 2, "codigo_tipo_proveedor": "02", "descripcion": "Servicios"},
        {"id_tipo_proveedor": 3, "codigo_tipo_proveedor": "03", "descripcion": "Activos y Equipos"},
        {"id_tipo_proveedor": 4, "codigo_tipo_proveedor": "04", "descripcion": "Tecnología"},
        {"id_tipo_proveedor": 5, "codigo_tipo_proveedor": "05", "descripcion": "Logística y Transporte"},
        {"id_tipo_proveedor": 6, "codigo_tipo_proveedor": "06", "descripcion": "Servicios Profesionales"},
        {"id_tipo_proveedor": 7, "codigo_tipo_proveedor": "07", "descripcion": "Servicios Públicos"},
        {"id_tipo_proveedor": 8, "codigo_tipo_proveedor": "08", "descripcion": "Arrendamiento"},
        {"id_tipo_proveedor": 9, "codigo_tipo_proveedor": "09", "descripcion": "Seguros"},
        {"id_tipo_proveedor": 10, "codigo_tipo_proveedor": "10", "descripcion": "Telecomunicaciones"},
        {"id_tipo_proveedor": 99, "codigo_tipo_proveedor": "99", "descripcion": "Otros Proveedores"}
    ]
    df_tipos_prov = pd.DataFrame(tipos_proveedor)

    # 5. Maestro Segmentos de Proveedor Oficial MIVO 7.1 (Especialización Comercial)
    segmentos_proveedor = [
        # Comercialización y Distribución
        {"id_segmento": 1, "codigo_segmento": "P0101", "descripcion": "Droguerías Estratégicas"},
        {"id_segmento": 2, "codigo_segmento": "P0102", "descripcion": "Droguerías Habituales"},
        {"id_segmento": 3, "codigo_segmento": "P0103", "descripcion": "Droguerías Ocasionales"},
        {"id_segmento": 4, "codigo_segmento": "P0104", "descripcion": "Laboratorios Farmacéuticos"},
        {"id_segmento": 5, "codigo_segmento": "P0105", "descripcion": "Farmacia Intercompañía"},
        {"id_segmento": 6, "codigo_segmento": "P0106", "descripcion": "Otros Distribuidores de Mercancía"},
        # Insumos, Bienes y Mantenimiento
        {"id_segmento": 7, "codigo_segmento": "P0107", "descripcion": "Alimentos y Bebidas"},
        {"id_segmento": 8, "codigo_segmento": "P0108", "descripcion": "Higiene y Cuidado Personal"},
        {"id_segmento": 9, "codigo_segmento": "P0109", "descripcion": "Productos de Limpieza"},
        {"id_segmento": 10, "codigo_segmento": "P0110", "descripcion": "Material Médico y Sanitario"},
        {"id_segmento": 11, "codigo_segmento": "P0111", "descripcion": "Papelería y Suministros"},
        {"id_segmento": 12, "codigo_segmento": "P0201", "descripcion": "Mantenimiento"},
        {"id_segmento": 13, "codigo_segmento": "P0202", "descripcion": "Limpieza"},
        {"id_segmento": 14, "codigo_segmento": "P0203", "descripcion": "Vigilancia y Seguridad"},
        # Corporativo, Servicios y Tecnología
        {"id_segmento": 15, "codigo_segmento": "P0204", "descripcion": "Reparaciones"},
        {"id_segmento": 16, "codigo_segmento": "P0205", "descripcion": "Servicios Generales"},
        {"id_segmento": 17, "codigo_segmento": "P0301", "descripcion": "Equipos Computación"},
        {"id_segmento": 18, "codigo_segmento": "P0401", "descripcion": "Software y Licencias"},
        {"id_segmento": 19, "codigo_segmento": "P0501", "descripcion": "Transporte Mercancías"},
        {"id_segmento": 20, "codigo_segmento": "P0601", "descripcion": "Contabilidad / Auditoría"},
        {"id_segmento": 21, "codigo_segmento": "P0801", "descripcion": "Alquiler Locales"},
        {"id_segmento": 99, "codigo_segmento": "P9999", "descripcion": "Otros Proveedores"}
    ]
    df_segmentos_prov = pd.DataFrame(segmentos_proveedor)

    # 6. Maestro Proveedores (Código correlativo de 6 dígitos según estándar MIVO 7.1)
    proveedores = [
        {"id_proveedor": 1, "codigo_proveedor": "000001", "nombre_proveedor": "Droguería Cobeca", "rif_proveedor": "J-00012345-1", "tipo_proveedor": "01", "segmento": "P0101"},
        {"id_proveedor": 2, "codigo_proveedor": "000002", "nombre_proveedor": "Droguería Nena", "rif_proveedor": "J-00045678-2", "tipo_proveedor": "01", "segmento": "P0101"},
        {"id_proveedor": 3, "codigo_proveedor": "000003", "nombre_proveedor": "Drolanca", "rif_proveedor": "J-00089123-3", "tipo_proveedor": "01", "segmento": "P0102"},
        {"id_proveedor": 4, "codigo_proveedor": "000004", "nombre_proveedor": "Grupo Farvenca", "rif_proveedor": "J-00078945-4", "tipo_proveedor": "01", "segmento": "P0102"},
        {"id_proveedor": 5, "codigo_proveedor": "000005", "nombre_proveedor": "Laboratorios Leti Directo", "rif_proveedor": "J-00032165-5", "tipo_proveedor": "01", "segmento": "P0104"},
        {"id_proveedor": 6, "codigo_proveedor": "000006", "nombre_proveedor": "Mervis Technology C.A. (MIVO)", "rif_proveedor": "J-40981234-9", "tipo_proveedor": "04", "segmento": "P0401"},
        {"id_proveedor": 7, "codigo_proveedor": "000007", "nombre_proveedor": "Transfarma Logística Express", "rif_proveedor": "J-31456789-2", "tipo_proveedor": "05", "segmento": "P0501"}
    ]
    df_provs = pd.DataFrame(proveedores)

    # 7. Maestro Clientes (Cédula de 10 dígitos o RIF, Tipos A01/A02 y Segmentos C01-C05 según MIVO 7.1)
    clientes = [
        {"id_cliente": 1, "codigo_cliente": "0014238901", "nombre_cliente": "Roberto Méndez", "tipo_cliente": "A01", "segmento_cliente": "C01", "identificacion": "V-14238901"},
        {"id_cliente": 2, "codigo_cliente": "0018765432", "nombre_cliente": "Elena Salazar", "tipo_cliente": "A01", "segmento_cliente": "C01", "identificacion": "V-18765432"},
        {"id_cliente": 3, "codigo_cliente": "J304918231", "nombre_cliente": "Seguros Caracas", "tipo_cliente": "A02", "segmento_cliente": "C02", "identificacion": "J-30491823-1"},
        {"id_cliente": 4, "codigo_cliente": "J000123450", "nombre_cliente": "Mercantil Seguros", "tipo_cliente": "A02", "segmento_cliente": "C02", "identificacion": "J-00012345-0"},
        {"id_cliente": 5, "codigo_cliente": "J000456789", "nombre_cliente": "Empresas Polar (Convenio)", "tipo_cliente": "A02", "segmento_cliente": "C04", "identificacion": "J-00045678-9"},
        {"id_cliente": 6, "codigo_cliente": "0025987654", "nombre_cliente": "Carlos Martínez (Empleado)", "tipo_cliente": "A01", "segmento_cliente": "C05", "identificacion": "V-25987654"}
    ]
    df_clientes = pd.DataFrame(clientes)

    # 8. Maestro Productos (SKU de 6 dígitos según estándar MIVO 7.1 y atributos regulatorios)
    # Formato: (id, sku_6d, codigo_barras, nombre, id_linea, id_sublinea, id_lab, categoria_mivo, es_regulado)
    productos = [
        # Línea 01: Especialidades Farmacéuticas
        (1, "000101", "759100100000015", "Atorvastatina 20mg x 30 Tab", 1, 3, 1, "Medicinas", False),
        (2, "000102", "759100200000025", "Losartán Potásico 50mg x 30 Comp", 1, 3, 3, "Medicinas", True),
        (3, "000103", "759100300000035", "Amoxicilina + Ác. Clavulánico 875mg", 1, 14, 5, "Antibióticos", True),
        (4, "000104", "759100400000045", "Ibuprofeno 400mg x 20 Cáps", 1, 2, 2, "Medicinas", False),
        (5, "000105", "759100500000055", "Paracetamol 500mg x 20 Tab", 1, 1, 3, "Medicinas", False),
        (6, "000106", "759100600000065", "Omeprazol 20mg x 28 Cáps", 1, 5, 4, "Medicinas", True),
        (7, "000107", "759100700000075", "Vitamina C 1000mg Efervescente", 1, 11, 2, "Medicinas", False),
        (8, "000108", "759100800000085", "Metformina 850mg x 30 Tab", 1, 10, 6, "Medicinas", True),
        (9, "000109", "759100900000095", "Loratadina 10mg x 10 Tab", 1, 6, 4, "Medicinas", False),
        (10, "000110", "759101000000105", "Cetirizina 10mg x 10 Tab", 1, 6, 5, "Medicinas", False),
        (11, "000111", "759101100000115", "Diclofenac Sódico 50mg x 20 Tab", 1, 2, 7, "Medicinas", False),
        (12, "000112", "759101200000125", "Enalapril 20mg x 30 Tab", 1, 3, 3, "Medicinas", True),
        (13, "000113", "759101300000135", "Azitromicina 500mg x 3 Tab", 1, 14, 1, "Antibióticos", True),
        (14, "000114", "759101400000145", "Clonazepam 2mg x 30 Tab", 1, 12, 6, "Psicotrópicos controlados", True),
        (15, "000115", "759101500000155", "Ciprofloxacina 500mg x 10 Tab", 1, 14, 5, "Antibióticos", True),
        (16, "000116", "759101600000165", "Alprazolam 0.5mg x 30 Tab", 1, 12, 7, "Psicotrópicos controlados", True),
        (17, "000117", "759101700000175", "Levotiroxina 100mcg x 50 Tab", 1, 9, 6, "Medicinas", True),
        (18, "000118", "759101800000185", "Salbutamol Inhalador 100mcg", 1, 4, 8, "Medicinas", True),
        (19, "000119", "759101900000195", "Clopidogrel 75mg x 28 Tab", 1, 3, 8, "Medicinas", False),
        (20, "000120", "759102000000205", "Ketoprofeno 100mg x 24 Cáps", 1, 2, 4, "Medicinas", False),
        # Línea 02: Sueros y Soluciones
        (21, "000201", "759102100000215", "Solución Fisiológica 0.9% 500ml", 2, 15, 5, "Medicinas", True),
        (22, "000202", "759102200000225", "Solución Ringer Lactato 500ml", 2, 16, 5, "Medicinas", True),
        (23, "000203", "759102300000235", "Suero Oral Rehidratante Polvo", 2, 17, 3, "Medicinas", False),
        # Línea 04: Cuidado personal e higiene
        (24, "000401", "759102400000245", "Jabón Antibacterial Dermocuidado 120g", 4, 24, 2, "Misceláneos", False),
        (25, "000402", "759102500000255", "Crema Dental Protección Total 100ml", 4, 23, 2, "Misceláneos", False),
        (26, "000403", "759102600000265", "Desodorante Antitranspirante Roll-On", 4, 25, 4, "Misceláneos", False),
        # Línea 06: Productos infantiles y maternidad
        (27, "000601", "759102700000275", "Pañales Desechables Etapa 3 x 40", 6, 34, 2, "Misceláneos", False),
        (28, "000602", "759102800000285", "Fórmula Infantil Nan Pro 1 400g", 6, 37, 8, "Misceláneos", True),
        # Línea 07: Dispositivos médicos y rehabilitación
        (29, "000701", "759102900000295", "Tensiómetro Digital de Brazo", 7, 41, 1, "Misceláneos", False),
        (30, "000702", "759103000000305", "Glucómetro Digital + 10 Tiras", 7, 41, 6, "Misceláneos", False),
        # Línea 08: Material médico y primeros auxilios
        (31, "000801", "759103100000315", "Alcohol Antiséptico 70% 500ml", 8, 45, 3, "Misceláneos", False),
        (32, "000802", "759103200000325", "Gasa Estéril 10x10cm x 10 Uds", 8, 44, 4, "Misceláneos", False),
        # Línea 09: Alimentos y bebidas
        (33, "000901", "759103300000335", "Agua Mineral sin Gas 500ml", 9, 50, 7, "Misceláneos", False),
        (34, "000902", "759103400000345", "Bebida Hidratante Gatorade 500ml", 9, 51, 7, "Misceláneos", False)
    ]
    df_prod = pd.DataFrame(productos, columns=[
        "id_producto", "codigo_articulo", "codigo_barras", "nombre_producto", 
        "id_linea", "id_sublinea", "id_laboratorio", "categoria_mivo", "es_regulado"
    ])
    df_prod = df_prod.merge(df_lineas[["id_linea", "codigo_linea", "descripcion_linea"]], on="id_linea")
    df_prod = df_prod.merge(df_sublineas[["id_sublinea", "codigo_sublinea", "descripcion_sublinea"]], on="id_sublinea")
    df_prod = df_prod.merge(df_labs[["id_laboratorio", "codigo_laboratorio", "nombre_laboratorio"]], on="id_laboratorio")

    # Generar histórico de 6 meses (aprox 180 días) para análisis mensual
    fechas = [hoy - timedelta(days=i) for i in range(180, -1, -1)]

    # 7. Ventas Diarias Globales por Farmacia (Contado vs Crédito y Operaciones)
    filas_vta = []
    for suc in sucursales:
        for f in fechas:
            ops = random.randint(45, 160)
            fact = round(ops * random.uniform(18.5, 38.0), 2)
            pct_cred = random.uniform(0.12, 0.25)   # Entre 12% y 25% crédito tradicional
            pct_cash = random.uniform(0.08, 0.20)   # Entre 8% y 20% modalidad Cashea
            v_cred = round(fact * pct_cred, 2)
            v_cash = round(fact * pct_cash, 2)
            v_cont = round(fact - v_cred - v_cash, 2)
            
            # Reparto de operaciones contado, crédito y Cashea
            ops_cred = max(1, int(round(ops * random.uniform(0.10, 0.22))))
            ops_cash = max(1, int(round(ops * random.uniform(0.08, 0.18))))
            ops_cont = max(1, ops - ops_cred - ops_cash)
            
            filas_vta.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": f,
                "total_facturado": fact,
                "ventas_contado": v_cont,
                "ventas_credito": v_cred,
                "ventas_cashea": v_cash,
                "numero_operaciones": ops,
                "operaciones_contado": ops_cont,
                "operaciones_credito": ops_cred,
                "operaciones_cashea": ops_cash
            })
    df_vta_dia = pd.DataFrame(filas_vta)

    # 8. Ventas por Producto
    filas_prod_vta = []
    for suc in sucursales:
        for f in fechas:
            for _, p in df_prod.iterrows():
                uds = random.randint(2, 22)
                monto = round(uds * random.uniform(4.5, 18.0), 2)
                filas_prod_vta.append({
                    "id_sucursal": suc["id_sucursal"],
                    "fecha": f,
                    "id_producto": p["id_producto"],
                    "unidades_vendidas": uds,
                    "total_venta_monto": monto
                })
    df_vta_prod = pd.DataFrame(filas_prod_vta)

    # 9. Inventario (con costo unitario y precio unitario de venta)
    costos_base = {1: 8.50, 2: 4.20, 3: 12.00, 4: 3.80, 5: 2.10, 6: 5.60, 7: 6.90, 8: 4.50, 9: 2.80, 10: 3.10}
    precios_base = {1: 15.00, 2: 8.00, 3: 25.00, 4: 8.00, 5: 5.00, 6: 12.00, 7: 15.00, 8: 10.00, 9: 6.00, 10: 7.50}
    filas_inv = []
    for suc in sucursales:
        for _, p in df_prod.iterrows():
            min_stk = random.randint(15, 40)
            act_stk = random.choice([0, random.randint(1, min_stk - 1), random.randint(min_stk, 120)])
            c_unit = costos_base.get(p["id_producto"], round(random.uniform(2.5, 11.0), 2))
            p_unit = precios_base.get(p["id_producto"], round(c_unit * random.uniform(1.35, 1.70), 2))
            filas_inv.append({
                "id_sucursal": suc["id_sucursal"],
                "id_producto": p["id_producto"],
                "stock_actual": act_stk,
                "stock_minimo": min_stk,
                "costo_unitario": c_unit,
                "precio_unitario": p_unit,
                "valor_total_inventario": round(act_stk * c_unit, 2),
                "valor_venta_inventario": round(act_stk * p_unit, 2)
            })
    df_inv = pd.DataFrame(filas_inv)

    # 9.1. Histórico Mensual de Inventario (Últimos 6 meses)
    meses_hist = [
        (hoy - timedelta(days=30*i)).strftime("%Y-%m")
        for i in range(5, -1, -1)
    ]
    filas_inv_mes = []
    for suc in sucursales:
        base_cst = random.uniform(85000.0, 160000.0)
        for idx_m, m in enumerate(meses_hist):
            # Tendencia de evolución
            cst_mes = round(base_cst * (1 + (idx_m * 0.035) + random.uniform(-0.02, 0.02)), 2)
            pvp_mes = round(cst_mes * random.uniform(1.60, 1.72), 2)
            uds_mes = int(round(cst_mes / random.uniform(4.5, 5.5)))
            filas_inv_mes.append({
                "id_sucursal": suc["id_sucursal"],
                "periodo_mes": m,
                "fecha_cierre": f"{m}-28",
                "total_unidades": uds_mes,
                "valor_total_costo": cst_mes,
                "valor_total_pvp": pvp_mes,
                "margen_potencial_pct": round((pvp_mes - cst_mes) / pvp_mes * 100, 2)
            })
    df_inv_mes = pd.DataFrame(filas_inv_mes)

    # 10. Compras (enlace a id_proveedor)
    filas_comp = []
    filas_comp_dia = []
    for suc in sucursales:
        for f in fechas[::2]:
            uds_tot_dia = 0
            mto_tot_dia = 0.0
            for _, p in df_prod.sample(6).iterrows():
                prv = random.choice(proveedores)
                uds_c = random.randint(20, 90)
                costo = round(uds_c * random.uniform(2.5, 12.0), 2)
                uds_tot_dia += uds_c
                mto_tot_dia += costo
                filas_comp.append({
                    "id_sucursal": suc["id_sucursal"],
                    "fecha": f,
                    "id_producto": p["id_producto"],
                    "id_proveedor": prv["id_proveedor"],
                    "unidades_compradas": uds_c,
                    "total_compra_monto": costo
                })
            facs = random.randint(2, 6)
            c_cred = round(mto_tot_dia * random.uniform(0.60, 0.85), 2)
            c_cont = round(mto_tot_dia - c_cred, 2)
            filas_comp_dia.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": f,
                "total_comprado": mto_tot_dia,
                "unidades_compradas": uds_tot_dia,
                "numero_facturas_compra": facs,
                "compras_contado": c_cont,
                "compras_credito": c_cred
            })
    df_compras = pd.DataFrame(filas_comp)
    df_compras_dia = pd.DataFrame(filas_comp_dia)

    # 11. Vendedores
    vendedores = ["María Gómez", "Carlos Pérez", "Ana Rodríguez", "José Morales", "Laura Silva"]
    filas_vend = []
    for suc in sucursales:
        for f in fechas:
            for v in random.sample(vendedores, 3):
                ops = random.randint(15, 50)
                mto = round(ops * random.uniform(15.0, 32.0), 2)
                filas_vend.append({
                    "id_sucursal": suc["id_sucursal"],
                    "fecha": f,
                    "nombre_vendedor": v,
                    "total_vendido": mto,
                    "cantidad_operaciones": ops
                })
    df_vend = pd.DataFrame(filas_vend)

    # 12. Formas de Pago
    formas = ['Efectivo', 'Tarjeta Crédito', 'Tarjeta Débito', 'Pago Móvil', 'Transferencia']
    filas_pago = []
    for suc in sucursales:
        for f in fechas:
            for fp in formas:
                filas_pago.append({
                    "id_sucursal": suc["id_sucursal"],
                    "fecha": f,
                    "forma_pago": fp,
                    "total_ingresado": round(random.uniform(150.0, 950.0), 2)
                })
    df_formas_pago = pd.DataFrame(filas_pago)

    # 13. Bancos y Cajas
    bancos = [("Banesco", "4521"), ("Banco Mercantil", "9012"), ("BBVA Provincial", "3341"), ("Banco de Venezuela", "7890")]
    filas_bancos = []
    for suc in sucursales:
        for b_nom, b_cta in bancos:
            filas_bancos.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": hoy,
                "nombre_banco": b_nom,
                "numero_cuenta_oculto": b_cta,
                "saldo_disponible": round(random.uniform(2500.0, 18400.0), 2)
            })
    df_bancos = pd.DataFrame(filas_bancos)

    cajas_tipos = [
        ("Caja Principal / Bóveda", "USD", 1200.0, 6500.0),
        ("Caja Principal / Bóveda", "VES", 45000.0, 180000.0),
        ("Caja Chica", "USD", 100.0, 450.0),
        ("Caja Punto de Venta", "USD", 350.0, 1800.0)
    ]
    filas_cajas = []
    for suc in sucursales:
        for tipo_c, mon, min_s, max_s in cajas_tipos:
            filas_cajas.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": hoy,
                "tipo_caja": tipo_c,
                "moneda": mon,
                "saldo_efectivo": round(random.uniform(min_s, max_s), 2)
            })
    df_cajas = pd.DataFrame(filas_cajas)

    # 14. CxC (enlazadas a maestro_clientes) y CxP (enlazadas a maestro_proveedores)
    filas_cxc = []
    for suc in sucursales:
        for cl in clientes:
            filas_cxc.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": hoy,
                "id_cliente": cl["id_cliente"],
                "saldo_pendiente": round(random.uniform(250.0, 5200.0), 2)
            })
    df_cxc = pd.DataFrame(filas_cxc)

    filas_cxp = []
    for suc in sucursales:
        for pr in proveedores:
            filas_cxp.append({
                "id_sucursal": suc["id_sucursal"],
                "fecha": hoy,
                "id_proveedor": pr["id_proveedor"],
                "saldo_por_pagar": round(random.uniform(2200.0, 14500.0), 2)
            })
    df_cxp = pd.DataFrame(filas_cxp)

    return {
        "sucursales": df_suc,
        "lineas": df_lineas,
        "sublineas": df_sublineas,
        "laboratorios": df_labs,
        "tipos_proveedor": df_tipos_prov,
        "segmentos_proveedor": df_segmentos_prov,
        "proveedores": df_provs,
        "clientes": df_clientes,
        "productos": df_prod,
        "ventas_diarias": df_vta_dia,
        "ventas_producto": df_vta_prod,
        "inventario": df_inv,
        "inventario_mensual": df_inv_mes,
        "compras": df_compras,
        "compras_diarias": df_compras_dia,
        "vendedores": df_vend,
        "formas_pago": df_formas_pago,
        "bancos": df_bancos,
        "cajas": df_cajas,
        "cxc": df_cxc,
        "cxp": df_cxp
    }

# =========================================================================
# ICONOGRAFÍA LINEAL (Lucide, MIT) PARA COMPONENTES HTML
# =========================================================================
_LUCIDE_PATHS = {
    "chart_line": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
    "layout_dashboard": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    "shopping_cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "shopping_bag": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "package": '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/><path d="M20 3v4"/><path d="M22 5h-4"/><path d="M4 17v2"/><path d="M5 18H3"/>',
    "settings": '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    "building_2": '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "trending_up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "shield_alert": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
    "lightbulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
}

def icono_lucide(nombre, color="currentColor", size=20, stroke=1.9):
    paths = _LUCIDE_PATHS.get(nombre, "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


@st.cache_resource(show_spinner=False)
def cargar_logo_b64(ruta, alto_px=96):
    """Devuelve (mime, base64) de un logotipo reducido una sola vez (evita enviar archivos de varios MB en cada recarga)."""
    import base64
    if not ruta or not os.path.exists(ruta):
        return None
    if ruta.lower().endswith(".svg"):
        with open(ruta, "rb") as f:
            return ("image/svg+xml", base64.b64encode(f.read()).decode("utf-8"))
    try:
        from PIL import Image
        img = Image.open(ruta)
        img.load()
        if img.height > alto_px:
            img = img.resize((max(1, int(img.width * alto_px / img.height)), alto_px), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return ("image/png", base64.b64encode(buf.getvalue()).decode("utf-8"))
    except Exception:
        with open(ruta, "rb") as f:
            return ("image/png", base64.b64encode(f.read()).decode("utf-8"))


# =========================================================================
# ESTADO DE NAVEGACIÓN Y MÓDULOS
# =========================================================================
MODULOS_ANALISIS = [
    # (id, etiqueta del menú, icono Material para el botón, icono Lucide HTML, título, descripción)
    ("resumen",     "Resumen ejecutivo", ":material/dashboard:",             "layout_dashboard", "Resumen ejecutivo", "Visión integral de tu negocio."),
    ("ventas",      "Ventas",            ":material/shopping_cart:",         "shopping_cart",    "Ventas",            "Facturación, modalidades de cobro, productos y sedes."),
    ("compras",     "Compras",           ":material/shopping_bag:",          "shopping_bag",     "Compras",           "Abastecimiento, proveedores y condiciones de compra."),
    ("finanzas",    "Finanzas",          ":material/account_balance_wallet:", "wallet",           "Finanzas",          "Cobros, tesorería y cuentas por cobrar y por pagar."),
    ("inventario",  "Inventario",        ":material/inventory_2:",           "package",          "Inventario",        "Existencias, valorización y rotación de productos."),
    ("vendedores",  "Equipo de ventas",  ":material/group:",                 "users",            "Equipo de ventas",  "Desempeño comercial del equipo de ventas."),
    ("sugerencias", "Inteligencia IA",   ":material/auto_awesome:",          "sparkles",         "MIVO Vision IA",    "De los datos a las decisiones."),
]
MODULOS_ADMIN = [
    ("configuracion", "Configuración", ":material/settings:", "settings", "Configuración tecnológica", "Fuente de datos, estado de conexión y parámetros técnicos."),
]
MODULOS_INFO = {m[0]: m for m in MODULOS_ANALISIS + MODULOS_ADMIN}

if "modulo_activo" not in st.session_state or st.session_state["modulo_activo"] not in MODULOS_INFO:
    st.session_state["modulo_activo"] = "resumen"
if "sidebar_contraido" not in st.session_state:
    st.session_state["sidebar_contraido"] = False

if st.session_state["sidebar_contraido"]:
    st.markdown("""
    <style>
    @media (min-width: 992px) {
        :root { --mv-sidebar-w: 72px; }
        section[data-testid="stSidebar"]:not([aria-expanded="false"]) {
            width: 72px !important;
            min-width: 72px !important;
            max-width: 72px !important;
            flex: 0 0 72px !important;
        }
        section[data-testid="stSidebar"]:not([aria-expanded="false"]) > div:first-child {
            width: 72px !important;
        }
        [data-testid="stSidebarUserContent"] { padding: 0 10px 12px 10px !important; }
        .mv-brand { justify-content: center; padding: 2px 0 12px 0; gap: 0; }
        .mv-brand-text, .mv-nav-section, .mv-sb-footer { display: none !important; }
        [data-testid="stSidebar"] [class*="st-key-menu_"] button {
            justify-content: center !important;
            padding: 8px 0 !important;
            width: 48px !important;
            margin: 0 auto !important;
        }
        [data-testid="stSidebar"] [class*="st-key-menu_"] button > div {
            justify-content: center !important;
            gap: 0 !important;
        }
        [data-testid="stSidebar"] [class*="st-key-menu_"] button p { display: none !important; }
    }
    </style>
    """, unsafe_allow_html=True)

# Fuente de datos: se gestiona desde el módulo Configuración y persiste en la sesión
OPCIONES_FUENTE = ["Simulación (Datos de Prueba)", "Conexión MySQL en Vivo"]
if st.session_state.get("modo_datos") not in OPCIONES_FUENTE:
    st.session_state["modo_datos"] = OPCIONES_FUENTE[0]
modo_datos = st.session_state["modo_datos"]
modo_datos_solicitado = modo_datos
error_conexion_mysql = None

# Espacios reservados en orden visual: 1) Encabezado + título de módulo, 2) Barra de filtros generales y chips
slot_encabezado = st.container()
slot_filtros = st.container()

# =========================================================================
# PANEL LATERAL CORPORATIVO MIVO VISION
# =========================================================================
def _ir_a_modulo(mod_id):
    st.session_state["modulo_activo"] = mod_id

def _alternar_sidebar():
    st.session_state["sidebar_contraido"] = not st.session_state.get("sidebar_contraido", False)

with st.sidebar:
    _logo_mivo = next((cargar_logo_b64(r) for r in RUTAS_LOGO_MIVO if os.path.exists(r)), None)
    if _logo_mivo:
        _marca_html = f'<img class="mv-brand-logo" src="data:{_logo_mivo[0]};base64,{_logo_mivo[1]}" alt="MIVO" />'
    else:
        _marca_html = f'<div class="mv-brand-mark">{icono_lucide("chart_line", MV["green"], 22, 2)}</div>'
    st.markdown(
        f'<div class="mv-brand">{_marca_html}<div class="mv-brand-text">'
        f'<div class="mv-brand-name">{PRODUCTO_NOMBRE}</div>'
        f'<div class="mv-brand-sub">{PRODUCTO_SUBTITULO}</div>'
        f'</div></div>',
        unsafe_allow_html=True
    )

    def _boton_menu(mod):
        mod_id, etiqueta, icono = mod[0], mod[1], mod[2]
        st.button(
            etiqueta,
            key=f"menu_{mod_id}",
            icon=icono,
            type="primary" if st.session_state["modulo_activo"] == mod_id else "secondary",
            width="stretch",
            help=etiqueta if st.session_state.get("sidebar_contraido", False) else None,
            on_click=_ir_a_modulo,
            args=(mod_id,),
        )

    st.markdown('<div class="mv-nav-section">Análisis empresarial</div>', unsafe_allow_html=True)
    with st.container(key="sb_menu"):
        for _m in MODULOS_ANALISIS:
            _boton_menu(_m)

    st.markdown('<div class="mv-nav-section">Administración</div>', unsafe_allow_html=True)
    with st.container(key="sb_admin"):
        for _m in MODULOS_ADMIN:
            _boton_menu(_m)

    st.markdown(
        f'<div class="mv-sb-footer"><b>{PRODUCTO_INTEGRADO}</b><br>{PRODUCTO_FABRICANTE}</div>',
        unsafe_allow_html=True
    )

modulo_activo = st.session_state["modulo_activo"]

# Carga de catálogos base
if modo_datos == "Simulación (Datos de Prueba)":
    datos = generar_datos_prueba()
    df_sucursales = datos["sucursales"]
    df_lineas_cat = datos["lineas"]
    df_sublineas_cat = datos["sublineas"]
    df_labs_cat = datos["laboratorios"]
    df_tipos_prov_cat = datos["tipos_proveedor"]
    df_segs_prov_cat = datos["segmentos_proveedor"]
    df_provs_cat = datos["proveedores"]
    df_clientes_cat = datos["clientes"]
    df_catalogo_prod = datos["productos"]
else:
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            df_sucursales = pd.read_sql(text("SELECT id_sucursal, codigo_sucursal, nombre, ciudad, zona FROM sucursales ORDER BY nombre"), conn)
            df_lineas_cat = pd.read_sql(text("SELECT id_linea, codigo_linea, descripcion_linea FROM maestro_lineas ORDER BY descripcion_linea"), conn)
            try:
                df_sublineas_cat = pd.read_sql(text("SELECT id_sublinea, codigo_sublinea, descripcion_sublinea, id_linea FROM maestro_sublineas ORDER BY descripcion_sublinea"), conn)
            except Exception:
                df_sublineas_cat = pd.DataFrame(columns=["id_sublinea", "codigo_sublinea", "descripcion_sublinea", "id_linea"])
            df_labs_cat = pd.read_sql(text("SELECT id_laboratorio, codigo_laboratorio, nombre_laboratorio FROM maestro_laboratorios ORDER BY nombre_laboratorio"), conn)
            try:
                df_tipos_prov_cat = pd.read_sql(text("SELECT id_tipo_proveedor, codigo_tipo_proveedor, descripcion FROM maestro_tipos_proveedor ORDER BY codigo_tipo_proveedor"), conn)
            except Exception:
                df_tipos_prov_cat = pd.DataFrame(columns=["id_tipo_proveedor", "codigo_tipo_proveedor", "descripcion"])
            try:
                df_segs_prov_cat = pd.read_sql(text("SELECT id_segmento, codigo_segmento, descripcion FROM maestro_segmentos_proveedor ORDER BY codigo_segmento"), conn)
            except Exception:
                df_segs_prov_cat = pd.DataFrame(columns=["id_segmento", "codigo_segmento", "descripcion"])
            df_provs_cat = pd.read_sql(text("SELECT id_proveedor, codigo_proveedor, nombre_proveedor, rif_proveedor, COALESCE(tipo_proveedor, 'DROGUE') AS tipo_proveedor, COALESCE(segmento, 'MEDICA') AS segmento FROM maestro_proveedores ORDER BY nombre_proveedor"), conn)
            df_clientes_cat = pd.read_sql(text("SELECT id_cliente, codigo_cliente, nombre_cliente, tipo_cliente, identificacion FROM maestro_clientes ORDER BY nombre_cliente"), conn)
            sql_p = """
                SELECT p.id_producto, p.codigo_articulo, p.codigo_barras, p.nombre_producto, 
                       l.codigo_linea, l.descripcion_linea,
                       COALESCE(sl.codigo_sublinea, 'SL000') AS codigo_sublinea,
                       COALESCE(sl.descripcion_sublinea, 'Sublínea General') AS descripcion_sublinea,
                       lb.codigo_laboratorio, lb.nombre_laboratorio
                FROM maestro_productos p
                JOIN maestro_lineas l ON p.id_linea = l.id_linea
                LEFT JOIN maestro_sublineas sl ON p.id_sublinea = sl.id_sublinea
                JOIN maestro_laboratorios lb ON p.id_laboratorio = lb.id_laboratorio
            """
            df_catalogo_prod = pd.read_sql(text(sql_p), conn)
    except Exception as e:
        # Descartar conexiones rotas para que el siguiente intento abra conexiones nuevas
        try:
            get_db_engine().dispose()
        except Exception:
            pass
        error_conexion_mysql = str(e)
        st.warning("No se pudo conectar a MySQL en vivo. Se muestran datos de prueba. Revise el detalle en Configuración.", icon=":material/database_off:")
        datos = generar_datos_prueba()
        df_sucursales = datos["sucursales"]
        df_lineas_cat = datos["lineas"]
        df_sublineas_cat = datos["sublineas"]
        df_labs_cat = datos["laboratorios"]
        df_tipos_prov_cat = datos["tipos_proveedor"]
        df_segs_prov_cat = datos["segmentos_proveedor"]
        df_provs_cat = datos["proveedores"]
        df_clientes_cat = datos["clientes"]
        df_catalogo_prod = datos["productos"]
        modo_datos = "Simulación (Datos de Prueba)"

# =========================================================================
# FILTROS MAESTROS SINCRONIZADOS (Barra superior compacta + Panel derecho)
# =========================================================================
hoy = datetime.now().date()
inicio_mes = hoy.replace(day=1)

def _filtros_default():
    return {
        "zona": "Todas las zonas",
        "id_sucursal": None,
        "rango_fecha": (inicio_mes, hoy),
        "id_linea": None,
        "id_sublinea": None,
        "id_lab": None,
        "id_articulo": None,
        "tipo_prov": "Todos los tipos",
        "seg_prov": "Todos los segmentos",
        "id_prov": None,
        "id_cliente": None,
    }

if "filtros" not in st.session_state:
    st.session_state["filtros"] = _filtros_default()
if "filtros_rev" not in st.session_state:
    st.session_state["filtros_rev"] = 0

def _label_por_valor(opciones_dict, valor):
    for k, v in opciones_dict.items():
        if v == valor:
            return k
    return next(iter(opciones_dict.keys()))

def _opt_sucursales(zona_sel):
    df_f = df_sucursales.copy()
    if zona_sel != "Todas las zonas" and "zona" in df_f.columns:
        df_f = df_f[df_f["zona"] == zona_sel]
    opts = {"Todas las sucursales de la zona" if zona_sel != "Todas las zonas" else "Todas las sucursales": None}
    for _, row in df_f.iterrows():
        cod_txt = f"[{row['codigo_sucursal']}] " if "codigo_sucursal" in row and pd.notna(row['codigo_sucursal']) else ""
        ciudad_txt = f" - {row['ciudad']}" if pd.notna(row['ciudad']) else ""
        zona_txt = f" ({row['zona']})" if pd.notna(row.get('zona')) and zona_sel == "Todas las zonas" else ""
        opts[f"{cod_txt}{row['nombre']}{ciudad_txt}{zona_txt}"] = int(row['id_sucursal'])
    return opts, df_f

def _opt_lineas():
    opts = {"Todas las líneas": None}
    for _, row in df_lineas_cat.iterrows():
        opts[f"[{row['codigo_linea']}] {row['descripcion_linea']}"] = int(row['id_linea'])
    return opts

def _opt_sublineas(id_lin):
    df_f = df_sublineas_cat.copy()
    if id_lin is not None and "id_linea" in df_f.columns:
        df_f = df_f[(df_f["id_linea"] == id_lin) | (df_f["id_linea"].isna())]
    opts = {"Todas las sublíneas": None}
    for _, row in df_f.iterrows():
        opts[f"[{row['codigo_sublinea']}] {row['descripcion_sublinea']}"] = int(row['id_sublinea'])
    return opts, df_f

def _opt_labs():
    opts = {"Todos los laboratorios": None}
    for _, row in df_labs_cat.iterrows():
        opts[f"[{row['codigo_laboratorio']}] {row['nombre_laboratorio']}"] = int(row['id_laboratorio'])
    return opts

def _opt_articulos(id_lin, id_sub, id_lb):
    df_f = df_catalogo_prod.copy()
    if id_lin is not None and "id_linea" in df_f.columns:
        df_f = df_f[df_f["id_linea"] == id_lin]
    if id_sub is not None and "id_sublinea" in df_f.columns:
        df_f = df_f[df_f["id_sublinea"] == id_sub]
    if id_lb is not None and "id_laboratorio" in df_f.columns:
        df_f = df_f[df_f["id_laboratorio"] == id_lb]
    opts = {"Todos los artículos": None}
    for _, row in df_f.iterrows():
        sku_txt = f"[{row['codigo_articulo']}] " if pd.notna(row.get('codigo_articulo')) else ""
        opts[f"{sku_txt}{row['nombre_producto']}"] = int(row['id_producto'])
    return opts, df_f

def _opt_tipos_prov():
    map_desc = {}
    if not df_tipos_prov_cat.empty:
        for _, r_tp in df_tipos_prov_cat.iterrows():
            map_desc[r_tp["codigo_tipo_proveedor"]] = r_tp["descripcion"]
    disp = sorted([str(t).strip().upper() for t in df_provs_cat["tipo_proveedor"].dropna().unique().tolist() if str(t).strip()]) if "tipo_proveedor" in df_provs_cat else []
    opts = {"Todos los tipos": "Todos los tipos"}
    for t_cod in disp:
        desc_t = f" - {map_desc[t_cod]}" if t_cod in map_desc else ""
        opts[f"[{t_cod}]{desc_t}"] = t_cod
    return opts

def _opt_segs_prov():
    map_desc = {}
    if not df_segs_prov_cat.empty:
        for _, r_sg in df_segs_prov_cat.iterrows():
            map_desc[r_sg["codigo_segmento"]] = r_sg["descripcion"]
    disp = sorted([str(s).strip().upper() for s in df_provs_cat["segmento"].dropna().unique().tolist() if str(s).strip()]) if "segmento" in df_provs_cat else []
    opts = {"Todos los segmentos": "Todos los segmentos"}
    for s_cod in disp:
        desc_s = f" - {map_desc[s_cod]}" if s_cod in map_desc else ""
        opts[f"[{s_cod}]{desc_s}"] = s_cod
    return opts

def _opt_provs(t_sel, s_sel):
    df_f = df_provs_cat.copy()
    if t_sel != "Todos los tipos" and "tipo_proveedor" in df_f.columns:
        df_f = df_f[df_f["tipo_proveedor"].str.upper() == t_sel]
    if s_sel != "Todos los segmentos" and "segmento" in df_f.columns:
        df_f = df_f[df_f["segmento"].str.upper() == s_sel]
    opts = {"Todos los proveedores": None}
    for _, row in df_f.iterrows():
        tipo_tag = f" ({row['tipo_proveedor']})" if pd.notna(row.get('tipo_proveedor')) else ""
        seg_tag = f" [{row['segmento']}]" if pd.notna(row.get('segmento')) else ""
        opts[f"[{row['codigo_proveedor']}] {row['nombre_proveedor']}{tipo_tag}{seg_tag}"] = int(row['id_proveedor'])
    return opts, df_f

def _opt_clientes():
    opts = {"Todos los clientes": None}
    for _, row in df_clientes_cat.iterrows():
        tipo_t = f" ({row['tipo_cliente']})" if pd.notna(row.get('tipo_cliente')) else ""
        opts[f"[{row['codigo_cliente']}] {row['nombre_cliente']}{tipo_t}"] = int(row['id_cliente'])
    return opts

# Catálogo de zonas y saneamiento del estado actual ante cambios de fuente de datos
zonas_disponibles = sorted([z for z in df_sucursales["zona"].dropna().unique().tolist() if str(z).strip()]) if "zona" in df_sucursales else []
zonas_opciones = ["Todas las zonas"] + zonas_disponibles

flt = st.session_state["filtros"]
if flt["zona"] not in zonas_opciones:
    flt["zona"] = "Todas las zonas"

opciones_sucursales, df_sucursales_filtradas = _opt_sucursales(flt["zona"])
if flt["id_sucursal"] not in opciones_sucursales.values():
    flt["id_sucursal"] = None

lineas_opciones = _opt_lineas()
if flt["id_linea"] not in lineas_opciones.values():
    flt["id_linea"] = None

sublineas_opciones, df_sublineas_filtradas = _opt_sublineas(flt["id_linea"])
if flt["id_sublinea"] not in sublineas_opciones.values():
    flt["id_sublinea"] = None

labs_opciones = _opt_labs()
if flt["id_lab"] not in labs_opciones.values():
    flt["id_lab"] = None

articulos_opciones, df_articulos_disponibles = _opt_articulos(flt["id_linea"], flt["id_sublinea"], flt["id_lab"])
if flt["id_articulo"] not in articulos_opciones.values():
    flt["id_articulo"] = None

opciones_tipo_prov_dict = _opt_tipos_prov()
if flt["tipo_prov"] not in opciones_tipo_prov_dict.values():
    flt["tipo_prov"] = "Todos los tipos"

opciones_seg_prov_dict = _opt_segs_prov()
if flt["seg_prov"] not in opciones_seg_prov_dict.values():
    flt["seg_prov"] = "Todos los segmentos"

provs_opciones, df_provs_filtrados = _opt_provs(flt["tipo_prov"], flt["seg_prov"])
if flt["id_prov"] not in provs_opciones.values():
    flt["id_prov"] = None

clientes_opciones = _opt_clientes()
if flt["id_cliente"] not in clientes_opciones.values():
    flt["id_cliente"] = None

# Callbacks de la barra superior y chips removibles
def _limpiar_todos_filtros():
    st.session_state["filtros"] = _filtros_default()
    st.session_state["filtros_rev"] += 1

def _quitar_filtro(campo):
    f = st.session_state["filtros"]
    if campo == "zona":
        f["zona"] = "Todas las zonas"
        f["id_sucursal"] = None
    elif campo == "id_sucursal":
        f["id_sucursal"] = None
    elif campo == "rango_fecha":
        f["rango_fecha"] = (inicio_mes, hoy)
    elif campo == "id_linea":
        f["id_linea"] = None
        f["id_sublinea"] = None
        f["id_articulo"] = None
    elif campo == "id_sublinea":
        f["id_sublinea"] = None
        f["id_articulo"] = None
    elif campo == "id_lab":
        f["id_lab"] = None
        f["id_articulo"] = None
    elif campo == "id_articulo":
        f["id_articulo"] = None
    elif campo == "tipo_prov":
        f["tipo_prov"] = "Todos los tipos"
        f["id_prov"] = None
    elif campo == "seg_prov":
        f["seg_prov"] = "Todos los segmentos"
        f["id_prov"] = None
    elif campo == "id_prov":
        f["id_prov"] = None
    elif campo == "id_cliente":
        f["id_cliente"] = None
    st.session_state["filtros_rev"] += 1

def _sync_bar_zona(rev_val):
    z = st.session_state.get(f"bar_zona_{rev_val}", "Todas las zonas")
    f = st.session_state["filtros"]
    f["zona"] = z
    opts_s, _ = _opt_sucursales(z)
    if f["id_sucursal"] not in opts_s.values():
        f["id_sucursal"] = None
    st.session_state["filtros_rev"] += 1

def _sync_bar_sede(rev_val, opts_map):
    lbl = st.session_state.get(f"bar_sede_{rev_val}")
    st.session_state["filtros"]["id_sucursal"] = opts_map.get(lbl, None)

def _sync_bar_fecha(rev_val):
    val = st.session_state.get(f"bar_fecha_{rev_val}")
    if isinstance(val, (tuple, list)) and len(val) >= 1:
        st.session_state["filtros"]["rango_fecha"] = tuple(val)

# Panel lateral derecho desplegable de Filtros Maestros (ejecuta como fragmento: sin consultas redundantes hasta Aplicar)
@st.dialog("Filtros maestros", width=480, position="right", icon=":material/tune:")
def _abrir_panel_filtros():
    st.caption("Personaliza el alcance de tu análisis")

    # Grupo 1: Filtros generales (sincronizados con la barra superior)
    with st.expander("Filtros generales", expanded=True, icon=":material/apartment:"):
        d_zona = st.selectbox("Zona geográfica", options=zonas_opciones, key="dlg_zona")
        d_suc_opts, _ = _opt_sucursales(d_zona)
        d_suc_keys = list(d_suc_opts.keys())
        if st.session_state.get("dlg_sede") not in d_suc_opts:
            st.session_state["dlg_sede"] = d_suc_keys[0]
        d_sede_lbl = st.selectbox("Sede", options=d_suc_keys, key="dlg_sede")
        d_id_suc = d_suc_opts[d_sede_lbl]
        d_fecha = st.date_input("Rango de fechas", max_value=hoy, key="dlg_fecha")

    # Grupo 2: Productos e inventario
    _exp_prod = any(flt[k] is not None for k in ("id_linea", "id_sublinea", "id_lab", "id_articulo"))
    with st.expander("Productos e inventario", expanded=_exp_prod, icon=":material/inventory_2:"):
        d_lin_keys = list(lineas_opciones.keys())
        if st.session_state.get("dlg_linea") not in lineas_opciones:
            st.session_state["dlg_linea"] = d_lin_keys[0]
        d_lin_lbl = st.selectbox("Línea de producto", options=d_lin_keys, key="dlg_linea")
        d_id_lin = lineas_opciones[d_lin_lbl]

        d_sub_opts, _ = _opt_sublineas(d_id_lin)
        d_sub_keys = list(d_sub_opts.keys())
        if st.session_state.get("dlg_sublinea") not in d_sub_opts:
            st.session_state["dlg_sublinea"] = d_sub_keys[0]
        d_sub_lbl = st.selectbox("Sublínea de producto", options=d_sub_keys, key="dlg_sublinea")
        d_id_sub = d_sub_opts[d_sub_lbl]

        d_lab_keys = list(labs_opciones.keys())
        if st.session_state.get("dlg_lab") not in labs_opciones:
            st.session_state["dlg_lab"] = d_lab_keys[0]
        d_lab_lbl = st.selectbox("Laboratorio / Marca", options=d_lab_keys, key="dlg_lab")
        d_id_lab = labs_opciones[d_lab_lbl]

        d_art_opts, _ = _opt_articulos(d_id_lin, d_id_sub, d_id_lab)
        d_art_keys = list(d_art_opts.keys())
        if st.session_state.get("dlg_articulo") not in d_art_opts:
            st.session_state["dlg_articulo"] = d_art_keys[0]
        d_art_lbl = st.selectbox("Artículo / Producto", options=d_art_keys, key="dlg_articulo")
        d_id_art = d_art_opts[d_art_lbl]

    # Grupo 3: Proveedores y compras
    _exp_prov = (flt["tipo_prov"] != "Todos los tipos") or (flt["seg_prov"] != "Todos los segmentos") or (flt["id_prov"] is not None)
    with st.expander("Proveedores y compras", expanded=_exp_prov, icon=":material/local_shipping:"):
        d_tp_keys = list(opciones_tipo_prov_dict.keys())
        if st.session_state.get("dlg_tipo_prov") not in opciones_tipo_prov_dict:
            st.session_state["dlg_tipo_prov"] = d_tp_keys[0]
        d_tp_lbl = st.selectbox("Tipo de proveedor", options=d_tp_keys, key="dlg_tipo_prov")
        d_tp_val = opciones_tipo_prov_dict[d_tp_lbl]

        d_sg_keys = list(opciones_seg_prov_dict.keys())
        if st.session_state.get("dlg_seg_prov") not in opciones_seg_prov_dict:
            st.session_state["dlg_seg_prov"] = d_sg_keys[0]
        d_sg_lbl = st.selectbox("Segmento de proveedor", options=d_sg_keys, key="dlg_seg_prov")
        d_sg_val = opciones_seg_prov_dict[d_sg_lbl]

        d_pr_opts, _ = _opt_provs(d_tp_val, d_sg_val)
        d_pr_keys = list(d_pr_opts.keys())
        if st.session_state.get("dlg_prov") not in d_pr_opts:
            st.session_state["dlg_prov"] = d_pr_keys[0]
        d_pr_lbl = st.selectbox("Proveedor / Droguería", options=d_pr_keys, key="dlg_prov")
        d_id_pr = d_pr_opts[d_pr_lbl]

    # Grupo 4: Clientes y cuentas por cobrar
    _exp_cli = (flt["id_cliente"] is not None)
    with st.expander("Clientes y cuentas por cobrar", expanded=_exp_cli, icon=":material/group:"):
        d_cl_keys = list(clientes_opciones.keys())
        if st.session_state.get("dlg_cliente") not in clientes_opciones:
            st.session_state["dlg_cliente"] = d_cl_keys[0]
        d_cl_lbl = st.selectbox("Cliente (CxC)", options=d_cl_keys, key="dlg_cliente")
        d_id_cl = clientes_opciones[d_cl_lbl]

    st.write("")
    c_clr, c_app = st.columns(2, gap="small")
    with c_clr:
        if st.button("Limpiar filtros", key="dlg_btn_clear", width="stretch"):
            st.session_state["filtros"] = _filtros_default()
            st.session_state["filtros_rev"] += 1
            st.rerun()
    with c_app:
        if st.button("Aplicar filtros", key="dlg_btn_apply", type="primary", width="stretch"):
            if isinstance(d_fecha, (tuple, list)) and len(d_fecha) == 2:
                _rf_apply = (d_fecha[0], d_fecha[1])
            elif isinstance(d_fecha, (tuple, list)) and len(d_fecha) == 1:
                _rf_apply = (d_fecha[0], d_fecha[0])
            else:
                _rf_apply = (inicio_mes, hoy)
            st.session_state["filtros"] = {
                "zona": d_zona,
                "id_sucursal": d_id_suc,
                "rango_fecha": _rf_apply,
                "id_linea": d_id_lin,
                "id_sublinea": d_id_sub,
                "id_lab": d_id_lab,
                "id_articulo": d_id_art,
                "tipo_prov": d_tp_val,
                "seg_prov": d_sg_val,
                "id_prov": d_id_pr,
                "id_cliente": d_id_cl,
            }
            st.session_state["filtros_rev"] += 1
            st.rerun()

# Resolver variables activas y etiquetas (100% compatibles con la lógica existente)
zona_seleccionada = flt["zona"]
sucursal_label = _label_por_valor(opciones_sucursales, flt["id_sucursal"])
id_sucursal = flt["id_sucursal"]
ids_sucursales_zona = df_sucursales_filtradas["id_sucursal"].tolist()

rango_fecha = flt["rango_fecha"]
if isinstance(rango_fecha, (tuple, list)) and len(rango_fecha) == 2:
    f_ini, f_fin = rango_fecha
elif isinstance(rango_fecha, (tuple, list)) and len(rango_fecha) == 1:
    f_ini = f_fin = rango_fecha[0]
else:
    f_ini, f_fin = inicio_mes, hoy

linea_label = _label_por_valor(lineas_opciones, flt["id_linea"])
id_linea_sel = flt["id_linea"]
sublinea_label = _label_por_valor(sublineas_opciones, flt["id_sublinea"])
id_sublinea_sel = flt["id_sublinea"]
lab_label = _label_por_valor(labs_opciones, flt["id_lab"])
id_lab_sel = flt["id_lab"]
articulo_label = _label_por_valor(articulos_opciones, flt["id_articulo"])
id_articulo_sel = flt["id_articulo"]
tipo_prov_label = _label_por_valor(opciones_tipo_prov_dict, flt["tipo_prov"])
tipo_prov_sel = flt["tipo_prov"]
seg_prov_label = _label_por_valor(opciones_seg_prov_dict, flt["seg_prov"])
seg_prov_sel = flt["seg_prov"]
prov_label = _label_por_valor(provs_opciones, flt["id_prov"])
id_prov_sel = flt["id_prov"]
cliente_label = _label_por_valor(clientes_opciones, flt["id_cliente"])
id_cliente_sel = flt["id_cliente"]

# Conteo y lista de etiquetas activas removibles
def _acortar(txt, n=28):
    return (txt[:n - 1] + "…") if len(txt) > n else txt

chips_activos = []
if zona_seleccionada != "Todas las zonas":
    chips_activos.append(("zona", f"Zona: {_acortar(zona_seleccionada, 20)}"))
if id_sucursal is not None:
    chips_activos.append(("id_sucursal", f"Sede: {_acortar(sucursal_label, 24)}"))
if (f_ini, f_fin) != (inicio_mes, hoy):
    chips_activos.append(("rango_fecha", f"Período: {f_ini:%d/%m/%y}–{f_fin:%d/%m/%y}"))
if id_linea_sel is not None:
    chips_activos.append(("id_linea", f"Línea: {_acortar(linea_label, 24)}"))
if id_sublinea_sel is not None:
    chips_activos.append(("id_sublinea", f"Sublínea: {_acortar(sublinea_label, 24)}"))
if id_lab_sel is not None:
    chips_activos.append(("id_lab", f"Lab.: {_acortar(lab_label, 22)}"))
if id_articulo_sel is not None:
    chips_activos.append(("id_articulo", f"Art.: {_acortar(articulo_label, 24)}"))
if tipo_prov_sel != "Todos los tipos":
    chips_activos.append(("tipo_prov", f"Tipo prov.: {tipo_prov_sel}"))
if seg_prov_sel != "Todos los segmentos":
    chips_activos.append(("seg_prov", f"Seg. prov.: {seg_prov_sel}"))
if id_prov_sel is not None:
    chips_activos.append(("id_prov", f"Prov.: {_acortar(prov_label, 24)}"))
if id_cliente_sel is not None:
    chips_activos.append(("id_cliente", f"Cliente: {_acortar(cliente_label, 22)}"))

n_filtros_avanzados = sum(1 for k, _ in chips_activos if k not in ("zona", "id_sucursal", "rango_fecha"))
n_filtros_activos = len(chips_activos)

# Renderizar barra compacta de filtros generales debajo del encabezado (en módulos analíticos)
if modulo_activo != "configuracion":
    _rev = st.session_state["filtros_rev"]
    with slot_filtros:
        with st.container(key="mv_filterbar"):
            _cf1, _cf2, _cf3, _cf4 = st.columns([1.25, 1.85, 1.45, 1.05], vertical_alignment="bottom", gap="small")
            with _cf1:
                st.selectbox(
                    "Zona geográfica",
                    options=zonas_opciones,
                    index=zonas_opciones.index(zona_seleccionada),
                    key=f"bar_zona_{_rev}",
                    on_change=_sync_bar_zona,
                    args=(_rev,),
                )
            with _cf2:
                _suc_keys = list(opciones_sucursales.keys())
                st.selectbox(
                    "Sede",
                    options=_suc_keys,
                    index=_suc_keys.index(sucursal_label) if sucursal_label in _suc_keys else 0,
                    key=f"bar_sede_{_rev}",
                    on_change=_sync_bar_sede,
                    args=(_rev, opciones_sucursales),
                )
            with _cf3:
                st.date_input(
                    "Rango de fechas",
                    value=rango_fecha,
                    max_value=hoy,
                    key=f"bar_fecha_{_rev}",
                    on_change=_sync_bar_fecha,
                    args=(_rev,),
                )
            with _cf4:
                _lbl_mas = f"Más filtros ({n_filtros_activos})" if n_filtros_activos > 0 else "Más filtros"
                if st.button(
                    _lbl_mas,
                    key="mv_btn_more_filters",
                    icon=":material/tune:",
                    type="primary" if n_filtros_avanzados > 0 else "secondary",
                    width="stretch",
                    help="Abrir filtros avanzados por producto, proveedor y cliente",
                ):
                    # Sembrar borrador del panel con los filtros actuales
                    st.session_state["dlg_zona"] = zona_seleccionada
                    st.session_state["dlg_sede"] = sucursal_label
                    st.session_state["dlg_fecha"] = (f_ini, f_fin)
                    st.session_state["dlg_linea"] = linea_label
                    st.session_state["dlg_sublinea"] = sublinea_label
                    st.session_state["dlg_lab"] = lab_label
                    st.session_state["dlg_articulo"] = articulo_label
                    st.session_state["dlg_tipo_prov"] = tipo_prov_label
                    st.session_state["dlg_seg_prov"] = seg_prov_label
                    st.session_state["dlg_prov"] = prov_label
                    st.session_state["dlg_cliente"] = cliente_label
                    _abrir_panel_filtros()

        if chips_activos:
            with st.container(key="mv_filter_chips", horizontal=True, vertical_alignment="center"):
                st.markdown(f'<span class="mv-chips-count">Filtros activos ({n_filtros_activos}):</span>', unsafe_allow_html=True)
                for _campo, _etq in chips_activos:
                    st.button(
                        _etq,
                        key=f"chip_{_campo}",
                        icon=":material/close:",
                        on_click=_quitar_filtro,
                        args=(_campo,),
                        help=f"Quitar filtro ({_etq})",
                    )
                st.button(
                    "Limpiar filtros",
                    key="mv_btn_clear_bar",
                    icon=":material/filter_alt_off:",
                    on_click=_limpiar_todos_filtros,
                )


# =========================================================================
# FILTRADO DE DATOS (SIMULACIÓN / MYSQL)
# =========================================================================
filtro_linea_activo = (id_linea_sel is not None)
filtro_sublinea_activo = (id_sublinea_sel is not None)
filtro_lab_activo = (id_lab_sel is not None)
filtro_articulo_activo = (id_articulo_sel is not None)
filtro_prov_activo = (id_prov_sel is not None)
filtro_tipo_prov_activo = (tipo_prov_sel != "Todos los tipos")
filtro_seg_prov_activo = (seg_prov_sel != "Todos los segmentos")
filtro_cliente_activo = (id_cliente_sel is not None)

if modo_datos == "Simulación (Datos de Prueba)":
    # 1. Ventas por Producto
    df_v_prod = datos["ventas_producto"].merge(datos["productos"], on="id_producto")
    df_v_prod = df_v_prod[(df_v_prod["fecha"] >= f_ini) & (df_v_prod["fecha"] <= f_fin)]
    if id_sucursal:
        df_v_prod = df_v_prod[df_v_prod["id_sucursal"] == id_sucursal]
    else:
        df_v_prod = df_v_prod[df_v_prod["id_sucursal"].isin(ids_sucursales_zona)]
    if filtro_linea_activo:
        df_v_prod = df_v_prod[df_v_prod["id_linea"] == id_linea_sel]
    if filtro_sublinea_activo:
        df_v_prod = df_v_prod[df_v_prod["id_sublinea"] == id_sublinea_sel]
    if filtro_lab_activo:
        df_v_prod = df_v_prod[df_v_prod["id_laboratorio"] == id_lab_sel]
    if filtro_articulo_activo:
        df_v_prod = df_v_prod[df_v_prod["id_producto"] == id_articulo_sel]

    # 2. Ventas Diarias Globales
    if filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo or filtro_articulo_activo:
        df_v_dia = df_v_prod.groupby(["fecha"]).agg(
            total_facturado=("total_venta_monto", "sum"),
            numero_operaciones=("unidades_vendidas", "count")
        ).reset_index()
        df_v_dia["ventas_contado"] = df_v_dia["total_facturado"] * 0.65
        df_v_dia["ventas_credito"] = df_v_dia["total_facturado"] * 0.20
        df_v_dia["ventas_cashea"] = df_v_dia["total_facturado"] * 0.15
        df_v_dia["operaciones_contado"] = (df_v_dia["numero_operaciones"] * 0.65).astype(int)
        df_v_dia["operaciones_credito"] = (df_v_dia["numero_operaciones"] * 0.20).astype(int)
        df_v_dia["operaciones_cashea"] = df_v_dia["numero_operaciones"] - df_v_dia["operaciones_contado"] - df_v_dia["operaciones_credito"]
    else:
        df_v_dia = datos["ventas_diarias"]
        df_v_dia = df_v_dia[(df_v_dia["fecha"] >= f_ini) & (df_v_dia["fecha"] <= f_fin)]
        if id_sucursal:
            df_v_dia = df_v_dia[df_v_dia["id_sucursal"] == id_sucursal]
        else:
            df_v_dia = df_v_dia[df_v_dia["id_sucursal"].isin(ids_sucursales_zona)]

    # 3. Compras por Producto y Proveedor
    df_comp = datos["compras"].merge(datos["productos"], on="id_producto").merge(datos["proveedores"], on="id_proveedor")
    df_comp = df_comp[(df_comp["fecha"] >= f_ini) & (df_comp["fecha"] <= f_fin)]
    if id_sucursal:
        df_comp = df_comp[df_comp["id_sucursal"] == id_sucursal]
    else:
        df_comp = df_comp[df_comp["id_sucursal"].isin(ids_sucursales_zona)]
    if filtro_linea_activo:
        df_comp = df_comp[df_comp["id_linea"] == id_linea_sel]
    if filtro_sublinea_activo:
        df_comp = df_comp[df_comp["id_sublinea"] == id_sublinea_sel]
    if filtro_lab_activo:
        df_comp = df_comp[df_comp["id_laboratorio"] == id_lab_sel]
    if filtro_articulo_activo:
        df_comp = df_comp[df_comp["id_producto"] == id_articulo_sel]
    if filtro_tipo_prov_activo:
        df_comp = df_comp[df_comp["tipo_proveedor"].astype(str).str.upper() == tipo_prov_sel]
    if filtro_seg_prov_activo:
        df_comp = df_comp[df_comp["segmento"].astype(str).str.upper() == seg_prov_sel]
    if filtro_prov_activo:
        df_comp = df_comp[df_comp["id_proveedor"] == id_prov_sel]

    # Compras Diarias Globales
    if filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo or filtro_articulo_activo or filtro_prov_activo or filtro_tipo_prov_activo or filtro_seg_prov_activo:
        if not df_comp.empty:
            df_c_dia = df_comp.groupby(["fecha"]).agg(
                total_comprado=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index()
            df_c_dia["numero_facturas_compra"] = df_c_dia["unidades_compradas"].apply(lambda x: max(1, x // 40))
            df_c_dia["compras_contado"] = df_c_dia["total_comprado"] * 0.25
            df_c_dia["compras_credito"] = df_c_dia["total_comprado"] * 0.75
        else:
            df_c_dia = pd.DataFrame(columns=["fecha", "total_comprado", "unidades_compradas", "numero_facturas_compra", "compras_contado", "compras_credito"])
    else:
        df_c_dia = datos["compras_diarias"]
        df_c_dia = df_c_dia[(df_c_dia["fecha"] >= f_ini) & (df_c_dia["fecha"] <= f_fin)]
        if id_sucursal:
            df_c_dia = df_c_dia[df_c_dia["id_sucursal"] == id_sucursal]
        else:
            df_c_dia = df_c_dia[df_c_dia["id_sucursal"].isin(ids_sucursales_zona)]

    # 4. Inventario
    df_inv = datos["inventario"].merge(datos["productos"], on="id_producto").merge(datos["sucursales"], on="id_sucursal")
    if id_sucursal:
        df_inv = df_inv[df_inv["id_sucursal"] == id_sucursal]
    else:
        df_inv = df_inv[df_inv["id_sucursal"].isin(ids_sucursales_zona)]
    if filtro_linea_activo:
        df_inv = df_inv[df_inv["id_linea"] == id_linea_sel]
    if filtro_sublinea_activo:
        df_inv = df_inv[df_inv["id_sublinea"] == id_sublinea_sel]
    if filtro_lab_activo:
        df_inv = df_inv[df_inv["id_laboratorio"] == id_lab_sel]
    if filtro_articulo_activo:
        df_inv = df_inv[df_inv["id_producto"] == id_articulo_sel]

    # Histórico de Inventario Mensual
    df_inv_mes = datos["inventario_mensual"].merge(datos["sucursales"], on="id_sucursal")
    if id_sucursal:
        df_inv_mes = df_inv_mes[df_inv_mes["id_sucursal"] == id_sucursal]
    else:
        df_inv_mes = df_inv_mes[df_inv_mes["id_sucursal"].isin(ids_sucursales_zona)]

    # 5. Vendedores
    df_vend = datos["vendedores"][(datos["vendedores"]["fecha"] >= f_ini) & (datos["vendedores"]["fecha"] <= f_fin)]
    if id_sucursal:
        df_vend = df_vend[df_vend["id_sucursal"] == id_sucursal]
    else:
        df_vend = df_vend[df_vend["id_sucursal"].isin(ids_sucursales_zona)]

    # 6. Formas de Pago
    df_pagos = datos["formas_pago"][(datos["formas_pago"]["fecha"] >= f_ini) & (datos["formas_pago"]["fecha"] <= f_fin)]
    if id_sucursal:
        df_pagos = df_pagos[df_pagos["id_sucursal"] == id_sucursal]
    else:
        df_pagos = df_pagos[df_pagos["id_sucursal"].isin(ids_sucursales_zona)]

    # 7. Bancos y Cajas
    df_bancos = datos["bancos"]
    if id_sucursal:
        df_bancos = df_bancos[df_bancos["id_sucursal"] == id_sucursal]
    else:
        df_bancos = df_bancos[df_bancos["id_sucursal"].isin(ids_sucursales_zona)]

    df_cajas = datos["cajas"]
    if id_sucursal:
        df_cajas = df_cajas[df_cajas["id_sucursal"] == id_sucursal]
    else:
        df_cajas = df_cajas[df_cajas["id_sucursal"].isin(ids_sucursales_zona)]

    # 8. CxC y CxP
    df_cxc = datos["cxc"].merge(datos["clientes"], on="id_cliente")
    if id_sucursal:
        df_cxc = df_cxc[df_cxc["id_sucursal"] == id_sucursal]
    else:
        df_cxc = df_cxc[df_cxc["id_sucursal"].isin(ids_sucursales_zona)]
    if filtro_cliente_activo:
        df_cxc = df_cxc[df_cxc["id_cliente"] == id_cliente_sel]

    df_cxp = datos["cxp"].merge(datos["proveedores"], on="id_proveedor")
    if id_sucursal:
        df_cxp = df_cxp[df_cxp["id_sucursal"] == id_sucursal]
    else:
        df_cxp = df_cxp[df_cxp["id_sucursal"].isin(ids_sucursales_zona)]
    if filtro_prov_activo:
        df_cxp = df_cxp[df_cxp["id_proveedor"] == id_prov_sel]

else:
    # MODO CONEXIÓN MYSQL EN VIVO
    engine = get_db_engine()
    with engine.connect() as conn:
        # Construcción de cláusula de sucursales
        if id_sucursal:
            cond_suc = f"= {id_sucursal}"
        else:
            suc_str = ",".join(map(str, ids_sucursales_zona)) if ids_sucursales_zona else "0"
            cond_suc = f"IN ({suc_str})"

        f_ini_str = str(f_ini)
        f_fin_str = str(f_fin)

        # 1. Ventas por Producto
        q_v_prod = f"""
            SELECT vp.id_sucursal, vp.fecha, vp.id_producto, vp.unidades_vendidas, vp.total_venta_monto,
                   p.codigo_articulo, p.codigo_barras, p.nombre_producto,
                   l.id_linea, l.codigo_linea, l.descripcion_linea,
                   COALESCE(sl.id_sublinea, 0) AS id_sublinea,
                   COALESCE(sl.codigo_sublinea, 'SL000') AS codigo_sublinea,
                   COALESCE(sl.descripcion_sublinea, 'Sublínea General') AS descripcion_sublinea,
                   lb.id_laboratorio, lb.codigo_laboratorio, lb.nombre_laboratorio
            FROM kpi_ventas_por_producto vp
            JOIN maestro_productos p ON vp.id_producto = p.id_producto
            JOIN maestro_lineas l ON p.id_linea = l.id_linea
            LEFT JOIN maestro_sublineas sl ON p.id_sublinea = sl.id_sublinea
            JOIN maestro_laboratorios lb ON p.id_laboratorio = lb.id_laboratorio
            WHERE vp.id_sucursal {cond_suc}
              AND vp.fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
        """
        if filtro_linea_activo:
            q_v_prod += f" AND p.id_linea = {id_linea_sel}"
        if filtro_sublinea_activo:
            q_v_prod += f" AND p.id_sublinea = {id_sublinea_sel}"
        if filtro_lab_activo:
            q_v_prod += f" AND p.id_laboratorio = {id_lab_sel}"
        if filtro_articulo_activo:
            q_v_prod += f" AND p.id_producto = {id_articulo_sel}"

        df_v_prod = pd.read_sql(text(q_v_prod), conn)

        # 2. Ventas Diarias Globales
        if filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo or filtro_articulo_activo:
            if not df_v_prod.empty:
                df_v_dia = df_v_prod.groupby(["fecha"]).agg(
                    total_facturado=("total_venta_monto", "sum"),
                    numero_operaciones=("unidades_vendidas", "count")
                ).reset_index()
                df_v_dia["ventas_contado"] = df_v_dia["total_facturado"] * 0.65
                df_v_dia["ventas_credito"] = df_v_dia["total_facturado"] * 0.20
                df_v_dia["ventas_cashea"] = df_v_dia["total_facturado"] * 0.15
                df_v_dia["operaciones_contado"] = (df_v_dia["numero_operaciones"] * 0.65).astype(int)
                df_v_dia["operaciones_credito"] = (df_v_dia["numero_operaciones"] * 0.20).astype(int)
                df_v_dia["operaciones_cashea"] = df_v_dia["numero_operaciones"] - df_v_dia["operaciones_contado"] - df_v_dia["operaciones_credito"]
            else:
                df_v_dia = pd.DataFrame(columns=["fecha", "total_facturado", "numero_operaciones", "ventas_contado", "ventas_credito", "ventas_cashea", "operaciones_contado", "operaciones_credito", "operaciones_cashea"])
        else:
            q_v_dia = f"""
                SELECT id_sucursal, fecha, total_facturado,
                       COALESCE(ventas_contado, 0.00) AS ventas_contado,
                       COALESCE(ventas_credito, 0.00) AS ventas_credito,
                       COALESCE(ventas_cashea, 0.00) AS ventas_cashea,
                       numero_operaciones,
                       COALESCE(operaciones_contado, 0) AS operaciones_contado,
                       COALESCE(operaciones_credito, 0) AS operaciones_credito,
                       COALESCE(operaciones_cashea, 0) AS operaciones_cashea
                FROM kpi_ventas_diarias
                WHERE id_sucursal {cond_suc}
                  AND fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
                ORDER BY fecha
            """
            df_v_dia = pd.read_sql(text(q_v_dia), conn)

        # 3. Compras por Producto y Proveedor
        q_comp = f"""
            SELECT cp.id_sucursal, cp.fecha, cp.id_producto, cp.id_proveedor, cp.unidades_compradas, cp.total_compra_monto,
                   p.codigo_articulo, p.codigo_barras, p.nombre_producto,
                   l.id_linea, l.codigo_linea, l.descripcion_linea,
                   COALESCE(sl.id_sublinea, 0) AS id_sublinea,
                   COALESCE(sl.codigo_sublinea, 'SL000') AS codigo_sublinea,
                   COALESCE(sl.descripcion_sublinea, 'Sublínea General') AS descripcion_sublinea,
                   lb.id_laboratorio, lb.codigo_laboratorio, lb.nombre_laboratorio,
                   pr.codigo_proveedor, pr.nombre_proveedor,
                   COALESCE(pr.tipo_proveedor, 'DROGUE') AS tipo_proveedor,
                   COALESCE(pr.segmento, 'MEDICA') AS segmento
            FROM kpi_compras_por_producto cp
            JOIN maestro_productos p ON cp.id_producto = p.id_producto
            JOIN maestro_lineas l ON p.id_linea = l.id_linea
            LEFT JOIN maestro_sublineas sl ON p.id_sublinea = sl.id_sublinea
            JOIN maestro_laboratorios lb ON p.id_laboratorio = lb.id_laboratorio
            JOIN maestro_proveedores pr ON cp.id_proveedor = pr.id_proveedor
            WHERE cp.id_sucursal {cond_suc}
              AND cp.fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
        """
        if filtro_linea_activo:
            q_comp += f" AND p.id_linea = {id_linea_sel}"
        if filtro_sublinea_activo:
            q_comp += f" AND p.id_sublinea = {id_sublinea_sel}"
        if filtro_lab_activo:
            q_comp += f" AND p.id_laboratorio = {id_lab_sel}"
        if filtro_articulo_activo:
            q_comp += f" AND p.id_producto = {id_articulo_sel}"
        if filtro_tipo_prov_activo:
            q_comp += f" AND UPPER(pr.tipo_proveedor) = '{tipo_prov_sel}'"
        if filtro_seg_prov_activo:
            q_comp += f" AND UPPER(pr.segmento) = '{seg_prov_sel}'"
        if filtro_prov_activo:
            q_comp += f" AND cp.id_proveedor = {id_prov_sel}"

        df_comp = pd.read_sql(text(q_comp), conn)

        # Compras Diarias Globales
        if filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo or filtro_articulo_activo or filtro_prov_activo or filtro_tipo_prov_activo or filtro_seg_prov_activo:
            if not df_comp.empty:
                df_c_dia = df_comp.groupby(["fecha"]).agg(
                    total_comprado=("total_compra_monto", "sum"),
                    unidades_compradas=("unidades_compradas", "sum")
                ).reset_index()
                df_c_dia["numero_facturas_compra"] = df_c_dia["unidades_compradas"].apply(lambda x: max(1, x // 40))
                df_c_dia["compras_contado"] = df_c_dia["total_comprado"] * 0.25
                df_c_dia["compras_credito"] = df_c_dia["total_comprado"] * 0.75
            else:
                df_c_dia = pd.DataFrame(columns=["fecha", "total_comprado", "unidades_compradas", "numero_facturas_compra", "compras_contado", "compras_credito"])
        else:
            try:
                q_c_dia = f"""
                    SELECT id_sucursal, fecha, total_comprado, unidades_compradas,
                           COALESCE(numero_facturas_compra, 0) AS numero_facturas_compra,
                           COALESCE(compras_contado, 0.00) AS compras_contado,
                           COALESCE(compras_credito, 0.00) AS compras_credito
                    FROM kpi_compras_diarias
                    WHERE id_sucursal {cond_suc}
                      AND fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
                    ORDER BY fecha
                """
                df_c_dia = pd.read_sql(text(q_c_dia), conn)
            except Exception:
                # Si la tabla kpi_compras_diarias aún no fue creada en MySQL, agrupar desde df_comp
                if not df_comp.empty:
                    df_c_dia = df_comp.groupby(["fecha"]).agg(
                        total_comprado=("total_compra_monto", "sum"),
                        unidades_compradas=("unidades_compradas", "sum")
                    ).reset_index()
                    df_c_dia["numero_facturas_compra"] = df_c_dia["unidades_compradas"].apply(lambda x: max(1, x // 40))
                    df_c_dia["compras_contado"] = df_c_dia["total_comprado"] * 0.25
                    df_c_dia["compras_credito"] = df_c_dia["total_comprado"] * 0.75
                else:
                    df_c_dia = pd.DataFrame(columns=["fecha", "total_comprado", "unidades_compradas", "numero_facturas_compra", "compras_contado", "compras_credito"])

        # 4. Inventario
        q_inv = f"""
            SELECT inv.id_inventario, inv.id_sucursal, inv.id_producto, inv.stock_actual, inv.stock_minimo,
                   inv.costo_unitario, inv.precio_unitario, inv.valor_total_inventario, inv.valor_venta_inventario,
                   s.codigo_sucursal, s.nombre, s.ciudad, s.zona,
                   p.codigo_articulo, p.codigo_barras, p.nombre_producto,
                   l.id_linea, l.codigo_linea, l.descripcion_linea,
                   COALESCE(sl.id_sublinea, 0) AS id_sublinea,
                   COALESCE(sl.codigo_sublinea, 'SL000') AS codigo_sublinea,
                   COALESCE(sl.descripcion_sublinea, 'Sublínea General') AS descripcion_sublinea,
                   lb.id_laboratorio, lb.codigo_laboratorio, lb.nombre_laboratorio
            FROM kpi_inventario_sucursal inv
            JOIN sucursales s ON inv.id_sucursal = s.id_sucursal
            JOIN maestro_productos p ON inv.id_producto = p.id_producto
            JOIN maestro_lineas l ON p.id_linea = l.id_linea
            LEFT JOIN maestro_sublineas sl ON p.id_sublinea = sl.id_sublinea
            JOIN maestro_laboratorios lb ON p.id_laboratorio = lb.id_laboratorio
            WHERE inv.id_sucursal {cond_suc}
        """
        if filtro_linea_activo:
            q_inv += f" AND p.id_linea = {id_linea_sel}"
        if filtro_sublinea_activo:
            q_inv += f" AND p.id_sublinea = {id_sublinea_sel}"
        if filtro_lab_activo:
            q_inv += f" AND p.id_laboratorio = {id_lab_sel}"
        if filtro_articulo_activo:
            q_inv += f" AND p.id_producto = {id_articulo_sel}"

        df_inv = pd.read_sql(text(q_inv), conn)

        # Histórico de Inventario Mensual
        try:
            q_inv_mes = f"""
                SELECT im.id_sucursal, im.periodo_mes, im.fecha_cierre, im.total_unidades,
                       im.valor_total_costo, im.valor_total_pvp, im.margen_potencial_pct,
                       s.codigo_sucursal, s.nombre, s.ciudad, s.zona
                FROM kpi_inventario_mensual im
                JOIN sucursales s ON im.id_sucursal = s.id_sucursal
                WHERE im.id_sucursal {cond_suc}
                ORDER BY im.periodo_mes
            """
            df_inv_mes = pd.read_sql(text(q_inv_mes), conn)
        except Exception:
            # Fallback en caso de que la tabla aún no exista en el MySQL en vivo
            df_inv_mes = pd.DataFrame(columns=["id_sucursal", "periodo_mes", "fecha_cierre", "total_unidades", "valor_total_costo", "valor_total_pvp", "margen_potencial_pct", "codigo_sucursal", "nombre", "ciudad", "zona"])

        # 5. Vendedores
        q_vend = f"""
            SELECT id_sucursal, fecha, nombre_vendedor, total_vendido, cantidad_operaciones
            FROM kpi_ventas_vendedor
            WHERE id_sucursal {cond_suc}
              AND fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
        """
        df_vend = pd.read_sql(text(q_vend), conn)

        # 6. Formas de Pago
        q_pagos = f"""
            SELECT id_sucursal, fecha, forma_pago, total_ingresado
            FROM kpi_formas_pago
            WHERE id_sucursal {cond_suc}
              AND fecha BETWEEN '{f_ini_str}' AND '{f_fin_str}'
        """
        df_pagos = pd.read_sql(text(q_pagos), conn)

        # 7. Bancos y Cajas
        q_bancos = f"""
            SELECT id_sucursal, fecha, nombre_banco, numero_cuenta_oculto, saldo_disponible
            FROM kpi_saldos_bancos
            WHERE id_sucursal {cond_suc}
        """
        df_bancos = pd.read_sql(text(q_bancos), conn)

        q_cajas = f"""
            SELECT id_sucursal, fecha, tipo_caja, moneda, saldo_efectivo
            FROM kpi_cajas_efectivo
            WHERE id_sucursal {cond_suc}
        """
        df_cajas = pd.read_sql(text(q_cajas), conn)

        # 8. CxC y CxP
        q_cxc = f"""
            SELECT cxc.id_sucursal, cxc.fecha, cxc.id_cliente, cxc.saldo_pendiente,
                   cxc.monto_otorgado_hoy, cxc.monto_recuperado_hoy,
                   cl.codigo_cliente, cl.nombre_cliente, cl.tipo_cliente, cl.identificacion
            FROM kpi_cxc_diario cxc
            JOIN maestro_clientes cl ON cxc.id_cliente = cl.id_cliente
            WHERE cxc.id_sucursal {cond_suc}
        """
        if filtro_cliente_activo:
            q_cxc += f" AND cxc.id_cliente = {id_cliente_sel}"
        df_cxc = pd.read_sql(text(q_cxc), conn)

        q_cxp = f"""
            SELECT cxp.id_sucursal, cxp.fecha, cxp.id_proveedor, cxp.saldo_por_pagar,
                   pr.codigo_proveedor, pr.nombre_proveedor, pr.rif_proveedor
            FROM kpi_cxp_diario cxp
            JOIN maestro_proveedores pr ON cxp.id_proveedor = pr.id_proveedor
            WHERE cxp.id_sucursal {cond_suc}
        """
        if filtro_prov_activo:
            q_cxp += f" AND cxp.id_proveedor = {id_prov_sel}"
        df_cxp = pd.read_sql(text(q_cxp), conn)

# =========================================================================
# ENCABEZADO SUPERIOR: CLIENTE CONECTADO, ESTADO DE CONEXIÓN Y ACTUALIZACIÓN
# =========================================================================
if id_sucursal is not None:
    _sede_txt = sucursal_label
elif zona_seleccionada != "Todas las zonas":
    _sede_txt = f"Todas las sedes · {zona_seleccionada}"
else:
    _sede_txt = "Todas las sedes"

if modo_datos_solicitado == "Conexión MySQL en Vivo" and error_conexion_mysql is None:
    _pill_html = f'<span class="mv-pill mv-pill-ok"><span class="mv-dot"></span>MySQL en vivo</span>'
elif modo_datos_solicitado == "Conexión MySQL en Vivo":
    _pill_html = f'<span class="mv-pill mv-pill-crit"><span class="mv-dot"></span>Sin conexión MySQL · datos de prueba</span>'
else:
    _pill_html = f'<span class="mv-pill mv-pill-warn"><span class="mv-dot"></span>Datos de simulación</span>'

_fecha_datos_html = ""
try:
    if not df_v_dia.empty:
        _f_max = pd.to_datetime(df_v_dia["fecha"]).max()
        if pd.notna(_f_max):
            _fecha_datos_html = (f'<span class="mv-meta-item" title="Fecha más reciente con ventas registradas en la selección">'
                                 f'{icono_lucide("calendar", MV["text2"], 15)}Datos al {_f_max:%d/%m/%Y}</span>')
except Exception:
    _fecha_datos_html = ""

_logo_cliente = cargar_logo_b64(RUTA_LOGO, 64)
_logo_cliente_html = (f'<img class="mv-client-logo" src="data:{_logo_cliente[0]};base64,{_logo_cliente[1]}" alt="{NOMBRE_EMPRESA}" />'
                      if _logo_cliente else icono_lucide("building_2", MV["navy"], 20))

with slot_encabezado:
    with st.container(key="mv_topbar"):
        _c_tog, _c_emp, _c_meta, _c_btn = st.columns([0.55, 4.6, 3.85, 1.4], vertical_alignment="center", gap="small")
        with _c_tog:
            _sb_col = st.session_state.get("sidebar_contraido", False)
            st.button(
                "",
                key="mv_btn_toggle_sb",
                icon=":material/left_panel_open:" if _sb_col else ":material/left_panel_close:",
                help="Expandir menú lateral" if _sb_col else "Contraer menú lateral",
                on_click=_alternar_sidebar,
            )
        with _c_emp:
            st.markdown(
                f'<div class="mv-top-company">{_logo_cliente_html}<span>{NOMBRE_EMPRESA}</span>'
                f'<span class="mv-sep">|</span><span class="mv-sede" title="{_sede_txt}">{_sede_txt}</span></div>',
                unsafe_allow_html=True
            )
        with _c_meta:
            st.markdown(
                f'<div class="mv-top-meta"><span class="mv-meta-item">{icono_lucide("database", MV["text2"], 15)}</span>'
                f'{_pill_html}{_fecha_datos_html}</div>',
                unsafe_allow_html=True
            )
        with _c_btn:
            if st.button("Actualizar", key="mv_btn_refresh", icon=":material/refresh:", width="stretch",
                         help="Vuelve a consultar los datos de la fuente activa"):
                st.cache_data.clear()
                st.cache_resource.clear()
                st.rerun()

    _info_mod = MODULOS_INFO[modulo_activo]
    if modulo_activo == "sugerencias":
        _dias_hdr = max((f_fin - f_ini).days, 1)
        st.markdown(
            f'<div class="mv-ia-hero">'
            f'<div class="mv-ia-hero-top">'
            f'<div class="mv-ia-hero-brand">'
            f'<div class="mv-ia-hero-badge">{icono_lucide("sparkles", "#FFFFFF", 24)}</div>'
            f'<div><div class="mv-ia-hero-title">MIVO Vision IA</div>'
            f'<div class="mv-ia-hero-sub">De los datos a las decisiones</div></div>'
            f'</div>'
            f'<span class="mv-ia-period-pill">Análisis: {f_ini:%d/%m/%Y} – {f_fin:%d/%m/%Y} ({_dias_hdr} d)</span>'
            f'</div>'
            f'<div class="mv-ia-hero-foot"><span>Centro de inteligencia empresarial</span>'
            f'<span>Basado exclusivamente en los datos del período filtrado</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        _color_mod = MV["text2"] if modulo_activo == "configuracion" else MV["cyan"]
        _fondo_mod = "#eef2f7" if modulo_activo == "configuracion" else "#e6f5fb"
        st.markdown(
            f'<div class="mv-module-head"><div class="mv-module-icon" style="background:{_fondo_mod};">'
            f'{icono_lucide(_info_mod[3], _color_mod, 22)}</div>'
            f'<div><div class="mv-module-title">{_info_mod[4]}</div><div class="mv-module-desc">{_info_mod[5]}</div></div></div>',
            unsafe_allow_html=True
        )

# --- Cálculos Globales para las 4 Tarjetas Ejecutivas ---
def _calc_tendencia_pct(serie_vals):
    vals = [float(v) for v in serie_vals if pd.notna(v)]
    if len(vals) < 2:
        return None
    mitad = max(1, len(vals) // 2)
    ant = sum(vals[:mitad])
    rec = sum(vals[mitad:])
    if ant <= 0:
        return None
    return ((rec - ant) / ant) * 100.0

# 1. Ventas globales y serie diaria
g_vta_tot = df_v_prod["total_venta_monto"].sum() if (filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo or filtro_articulo_activo) else (df_v_dia["total_facturado"].sum() if not df_v_dia.empty else 0.0)
g_vta_serie = df_v_dia.groupby("fecha")["total_facturado"].sum().sort_index().tolist() if not df_v_dia.empty else []
g_vta_var = _calc_tendencia_pct(g_vta_serie)
if g_vta_var is not None:
    g_vta_sub = f"{'↑ +' if g_vta_var >= 0 else '↓ '}{g_vta_var:.1f}% tendencia"
    g_vta_sub_col = MV["green_text"] if g_vta_var >= 0 else MV["red"]
else:
    g_vta_ops = int(df_v_dia["numero_operaciones"].sum()) if not df_v_dia.empty else 0
    g_vta_sub = f"{g_vta_ops:,} operaciones"
    g_vta_sub_col = MV["cyan"]

# 2. Compras globales y serie diaria
g_cmp_tot = df_comp["total_compra_monto"].sum() if not df_comp.empty else (df_c_dia["total_comprado"].sum() if not df_c_dia.empty else 0.0)
g_cmp_serie = df_c_dia.groupby("fecha")["total_comprado"].sum().sort_index().tolist() if not df_c_dia.empty else (df_comp.groupby("fecha")["total_compra_monto"].sum().sort_index().tolist() if not df_comp.empty else [])
g_cmp_var = _calc_tendencia_pct(g_cmp_serie)
if g_cmp_var is not None:
    g_cmp_sub = f"{'↑ +' if g_cmp_var >= 0 else '↓ '}{g_cmp_var:.1f}% tendencia"
    g_cmp_sub_col = MV["green_text"] if g_cmp_var >= 0 else MV["red"]
else:
    g_cmp_fac = int(df_c_dia["numero_facturas_compra"].sum()) if ("numero_facturas_compra" in df_c_dia and not df_c_dia.empty) else 0
    g_cmp_sub = f"{g_cmp_fac:,} facturas"
    g_cmp_sub_col = MV["green_text"]

# 3. Cobros / Tesorería del período y serie diaria
g_cob_tot = df_pagos["total_ingresado"].sum() if not df_pagos.empty else 0.0
g_cob_serie = df_pagos.groupby("fecha")["total_ingresado"].sum().sort_index().tolist() if not df_pagos.empty else []
g_cob_var = _calc_tendencia_pct(g_cob_serie)
if g_cob_var is not None:
    g_cob_sub = f"{'↑ +' if g_cob_var >= 0 else '↓ '}{g_cob_var:.1f}% tendencia"
    g_cob_sub_col = MV["green_text"] if g_cob_var >= 0 else MV["red"]
else:
    g_cob_can = int(df_pagos["forma_pago"].nunique()) if not df_pagos.empty else 0
    g_cob_sub = f"{g_cob_can} canales de cobro"
    g_cob_sub_col = MV["navy"]

# 4. Inventario total y barras por línea/mes
g_inv_arts = int(df_inv["id_producto"].nunique()) if not df_inv.empty else 0
g_inv_val = df_inv["valor_total_inventario"].sum() if not df_inv.empty else 0.0
g_inv_uds = int(df_inv["stock_actual"].sum()) if not df_inv.empty else 0
if not df_inv_mes.empty:
    g_inv_bars = df_inv_mes.groupby("periodo_mes")["valor_total_costo"].sum().sort_index().tolist()
elif not df_inv.empty:
    g_inv_bars = sorted(df_inv.groupby("descripcion_linea")["valor_total_inventario"].sum().tolist())[-9:]
else:
    g_inv_bars = []

if modulo_activo == "resumen":
    st.write("")
    cg1, cg2, cg3, cg4 = st.columns(4, gap="small")
    with cg1:
        st.markdown(render_kpi_card(
            "Ventas del período", f"${g_vta_tot:,.2f}", MV["cyan"],
            icono_key="cart", subtexto=g_vta_sub, subtexto_color=g_vta_sub_col,
            valores_spark=g_vta_serie, tipo_spark="linea", card_id="glob_vta"
        ), unsafe_allow_html=True)
    with cg2:
        st.markdown(render_kpi_card(
            "Compras del período", f"${g_cmp_tot:,.2f}", MV["green"],
            icono_key="box", subtexto=g_cmp_sub, subtexto_color=g_cmp_sub_col,
            valores_spark=g_cmp_serie, tipo_spark="linea", card_id="glob_cmp"
        ), unsafe_allow_html=True)
    with cg3:
        st.markdown(render_kpi_card(
            "Cobros del período", f"${g_cob_tot:,.2f}", MV["navy"],
            icono_key="coins", subtexto=g_cob_sub, subtexto_color=g_cob_sub_col,
            valores_spark=g_cob_serie, tipo_spark="linea", card_id="glob_cob"
        ), unsafe_allow_html=True)
    with cg4:
        st.markdown(render_kpi_card(
            "Inventario total", f"{g_inv_arts:,}", MV["text2"],
            icono_key="box", subtexto=f"Artículos activos · ${g_inv_val:,.0f}", subtexto_color=MV["text2"],
            valores_spark=g_inv_bars, tipo_spark="barras", card_id="glob_inv"
        ), unsafe_allow_html=True)

    st.write("")
    _c_ia_txt, _c_ia_btn = st.columns([3.6, 1.6], vertical_alignment="center", gap="small")
    with _c_ia_txt:
        st.markdown(
            f'<div class="mv-ia-banner">'
            f'<div class="mv-ia-banner-ico">{icono_lucide("sparkles", MV["purple"], 20)}</div>'
            f'<div><div class="mv-ia-banner-title">MIVO Vision IA</div>'
            f'<div class="mv-ia-banner-sub">De los datos a las decisiones · Consulte el diagnóstico, alertas y sugerencias del período.</div></div>'
            f'</div>',
            unsafe_allow_html=True
        )
    with _c_ia_btn:
        st.button("Abrir Inteligencia IA", key="mv_btn_go_ia", icon=":material/auto_awesome:", width="stretch",
                  on_click=_ir_a_modulo, args=("sugerencias",))

    st.write("")
    _c_ev1, _c_ev2 = st.columns(2, gap="medium")
    with _c_ev1:
        if not df_v_dia.empty:
            _df_ev_v = df_v_dia.groupby("fecha")["total_facturado"].sum().reset_index().sort_values("fecha")
            _fig_ev_v = go.Figure(go.Scatter(
                x=_df_ev_v["fecha"], y=_df_ev_v["total_facturado"],
                mode="lines+markers", line=dict(color=MV["cyan"], width=2.5),
                marker=dict(size=5, color=MV["cyan"]),
                fill="tozeroy", fillcolor="rgba(0, 153, 205, 0.08)",
                hovertemplate="<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Ventas:</b> $%{y:,.2f}<extra></extra>"
            ))
            _fig_ev_v.update_layout(title="Evolución de ventas del período", height=290, margin=dict(l=36, r=36, t=46, b=36), showlegend=False)
            st.plotly_chart(aplicar_estilo_farma(_fig_ev_v), width="stretch")
        else:
            st.info("Sin registros de ventas en el período seleccionado.")
    with _c_ev2:
        if not df_c_dia.empty:
            _df_ev_c = df_c_dia.groupby("fecha")["total_comprado"].sum().reset_index().sort_values("fecha")
            _fig_ev_c = go.Figure(go.Scatter(
                x=_df_ev_c["fecha"], y=_df_ev_c["total_comprado"],
                mode="lines+markers", line=dict(color=MV["green"], width=2.5),
                marker=dict(size=5, color=MV["green"]),
                fill="tozeroy", fillcolor="rgba(111, 190, 149, 0.12)",
                hovertemplate="<b>Fecha:</b> %{x|%d/%m/%Y}<br><b>Compras:</b> $%{y:,.2f}<extra></extra>"
            ))
            _fig_ev_c.update_layout(title="Evolución de compras del período", height=290, margin=dict(l=36, r=36, t=46, b=36), showlegend=False)
            st.plotly_chart(aplicar_estilo_farma(_fig_ev_c), width="stretch")
        else:
            st.info("Sin registros de compras en el período seleccionado.")

# =========================================================================
# TAB 1: VENTAS & RENDIMIENTO
# =========================================================================
if modulo_activo == "ventas":
    filtro_msg = []
    if filtro_linea_activo:
        filtro_msg.append(f"Línea: **{linea_label}**")
    if filtro_sublinea_activo:
        filtro_msg.append(f"Sublínea: **{sublinea_label}**")
    if filtro_lab_activo:
        filtro_msg.append(f"Laboratorio: **{lab_label}**")
    if filtro_msg:
        st.info(f"Filtrando ventas por: {' | '.join(filtro_msg)}")

    st.subheader("Resumen Comercial de Ventas")

    tot_facturado = df_v_prod["total_venta_monto"].sum() if (filtro_linea_activo or filtro_sublinea_activo or filtro_lab_activo) else (df_v_dia["total_facturado"].sum() if not df_v_dia.empty else 0)
    tot_contado = df_v_dia["ventas_contado"].sum() if "ventas_contado" in df_v_dia and not df_v_dia.empty else 0
    tot_credito = df_v_dia["ventas_credito"].sum() if "ventas_credito" in df_v_dia and not df_v_dia.empty else 0
    tot_cashea  = df_v_dia["ventas_cashea"].sum() if "ventas_cashea" in df_v_dia and not df_v_dia.empty else 0
    pct_contado = (tot_contado / tot_facturado * 100) if tot_facturado > 0 else 0
    pct_credito = (tot_credito / tot_facturado * 100) if tot_facturado > 0 else 0
    pct_cashea  = (tot_cashea / tot_facturado * 100) if tot_facturado > 0 else 0

    tot_unidades = df_v_prod["unidades_vendidas"].sum() if not df_v_prod.empty else 0
    tot_operaciones = df_v_dia["numero_operaciones"].sum() if not df_v_dia.empty else 0
    tot_ops_contado = df_v_dia["operaciones_contado"].sum() if "operaciones_contado" in df_v_dia and not df_v_dia.empty else 0
    tot_ops_credito = df_v_dia["operaciones_credito"].sum() if "operaciones_credito" in df_v_dia and not df_v_dia.empty else 0
    tot_ops_cashea  = df_v_dia["operaciones_cashea"].sum() if "operaciones_cashea" in df_v_dia and not df_v_dia.empty else 0
    ticket_prom = (tot_facturado / tot_operaciones) if tot_operaciones > 0 else 0

    # Helper para renderizar tarjetas KPI blancas con formato idéntico a la imagen
    def format_kpi_num(val):
        if val >= 1_000_000:
            return f"${val/1_000_000:.2f}M"
        elif val >= 1_000:
            return f"${val/1_000:.0f}K"
        return f"${val:,.2f}"

    col_v1, col_v2, col_v3, col_v4, col_v5, col_v6, col_v7 = st.columns(7)
    
    # Series diarias para sparklines reales en Ventas
    _v_s_tot = df_v_dia.groupby("fecha")["total_facturado"].sum().sort_index().tolist() if not df_v_dia.empty else []
    _v_s_con = df_v_dia.groupby("fecha")["ventas_contado"].sum().sort_index().tolist() if ("ventas_contado" in df_v_dia and not df_v_dia.empty) else []
    _v_s_cre = df_v_dia.groupby("fecha")["ventas_credito"].sum().sort_index().tolist() if ("ventas_credito" in df_v_dia and not df_v_dia.empty) else []
    _v_s_csh = df_v_dia.groupby("fecha")["ventas_cashea"].sum().sort_index().tolist() if ("ventas_cashea" in df_v_dia and not df_v_dia.empty) else []
    _v_s_ops = df_v_dia.groupby("fecha")["numero_operaciones"].sum().sort_index().tolist() if not df_v_dia.empty else []
    _v_s_tkt = (df_v_dia.groupby("fecha")["total_facturado"].sum() / df_v_dia.groupby("fecha")["numero_operaciones"].sum().replace(0, 1)).sort_index().tolist() if not df_v_dia.empty else []
    _v_s_uds = df_v_prod.groupby("fecha")["unidades_vendidas"].sum().sort_index().tolist() if not df_v_prod.empty else []

    with col_v1:
        st.markdown(render_kpi_card(
            "Ventas Totales", format_kpi_num(tot_facturado), "#0070e0",
            icono_key="cart", subtexto=f"100% · {int(tot_operaciones):,} ops", subtexto_color="#0070e0",
            valores_spark=_v_s_tot, tipo_spark="linea", card_id="v_tot", compacta=True
        ), unsafe_allow_html=True)

    with col_v2:
        st.markdown(render_kpi_card(
            "Venta Contado", format_kpi_num(tot_contado), "#16a34a",
            icono_key="cash", subtexto=f"▲ {pct_contado:.1f}% ({int(tot_ops_contado):,})", subtexto_color="#16a34a",
            valores_spark=_v_s_con, tipo_spark="linea", card_id="v_con", compacta=True
        ), unsafe_allow_html=True)

    with col_v3:
        st.markdown(render_kpi_card(
            "Venta Crédito", format_kpi_num(tot_credito), "#2563eb",
            icono_key="credit", subtexto=f"▲ {pct_credito:.1f}% ({int(tot_ops_credito):,})", subtexto_color="#2563eb",
            valores_spark=_v_s_cre, tipo_spark="linea", card_id="v_cre", compacta=True
        ), unsafe_allow_html=True)

    with col_v4:
        st.markdown(render_kpi_card(
            "Venta Cashea", format_kpi_num(tot_cashea), "#d97706",
            icono_key="bolt", subtexto=f"▲ {pct_cashea:.1f}% ({int(tot_ops_cashea):,})", subtexto_color="#d97706",
            valores_spark=_v_s_csh, tipo_spark="linea", card_id="v_csh", compacta=True
        ), unsafe_allow_html=True)

    with col_v5:
        st.markdown(render_kpi_card(
            "Nº Operaciones", f"{int(tot_operaciones):,}", "#7e22ce",
            icono_key="chart", subtexto="Tickets emitidos", subtexto_color="#64748b",
            valores_spark=_v_s_ops, tipo_spark="linea", card_id="v_ops", compacta=True
        ), unsafe_allow_html=True)

    with col_v6:
        st.markdown(render_kpi_card(
            "Ticket Promedio", f"${ticket_prom:.2f}", MV["navy"],
            icono_key="ticket", subtexto="Por operación", subtexto_color=MV["text2"],
            valores_spark=_v_s_tkt, tipo_spark="linea", card_id="v_tkt", compacta=True
        ), unsafe_allow_html=True)

    with col_v7:
        st.markdown(render_kpi_card(
            "Unidades Vendidas", f"{int(tot_unidades):,}", "#0891b2",
            icono_key="box", subtexto="Artículos despachados", subtexto_color="#64748b",
            valores_spark=_v_s_uds, tipo_spark="barras", card_id="v_uds", compacta=True
        ), unsafe_allow_html=True)

    st.write("")

    # Evolución Diaria de Ventas (Desglosando Contado, Crédito y Cashea - Últimos 30 Días)
    st.markdown("#### Evolución Diaria de Ventas: Contado vs Crédito vs Cashea")
    if not df_v_dia.empty:
        # Asegurar columnas si vienen de MySQL antiguo
        if "operaciones_contado" not in df_v_dia:
            df_v_dia["operaciones_contado"] = 0
        if "operaciones_credito" not in df_v_dia:
            df_v_dia["operaciones_credito"] = 0
        if "operaciones_cashea" not in df_v_dia:
            df_v_dia["operaciones_cashea"] = 0
        if "ventas_cashea" not in df_v_dia:
            df_v_dia["ventas_cashea"] = 0.0

        # Ventana diaria: si el rango cae en un solo mes se muestra completo (incluye el día 1);
        # si abarca varios meses, se muestran los últimos 31 días (cubre meses de 31 días completos).
        fecha_corte_30d = calcular_corte_diario(df_v_dia["fecha"])
        df_v_dia_30d = df_v_dia[pd.to_datetime(df_v_dia["fecha"]) >= fecha_corte_30d]

        # Calcular unidades vendidas por día desde df_v_prod si no viene en df_v_dia
        if "unidades_vendidas" not in df_v_dia_30d.columns:
            if not df_v_prod.empty:
                df_uds_dia = df_v_prod[pd.to_datetime(df_v_prod["fecha"]) >= fecha_corte_30d].groupby("fecha")["unidades_vendidas"].sum().reset_index()
                df_v_dia_30d = df_v_dia_30d.merge(df_uds_dia, on="fecha", how="left")
                df_v_dia_30d["unidades_vendidas"] = df_v_dia_30d["unidades_vendidas"].fillna(0)
            else:
                df_v_dia_30d["unidades_vendidas"] = 0

        df_dia_agg = df_v_dia_30d.groupby("fecha").agg(
            ventas_contado=("ventas_contado", "sum"),
            ventas_credito=("ventas_credito", "sum"),
            ventas_cashea=("ventas_cashea", "sum"),
            total_facturado=("total_facturado", "sum"),
            numero_operaciones=("numero_operaciones", "sum"),
            operaciones_contado=("operaciones_contado", "sum"),
            operaciones_credito=("operaciones_credito", "sum"),
            operaciones_cashea=("operaciones_cashea", "sum"),
            unidades_vendidas=("unidades_vendidas", "sum")
        ).reset_index().sort_values("fecha")

        custom_info = list(zip(
            df_dia_agg["total_facturado"],
            df_dia_agg["numero_operaciones"],
            df_dia_agg["ventas_contado"],
            df_dia_agg["operaciones_contado"],
            df_dia_agg["ventas_credito"],
            df_dia_agg["operaciones_credito"],
            df_dia_agg["ventas_cashea"],
            df_dia_agg["operaciones_cashea"],
            df_dia_agg["unidades_vendidas"]
        ))

        fig_evol = go.Figure()

        # Barra Contado (#10B981)
        fig_evol.add_trace(go.Bar(
            x=df_dia_agg["fecha"],
            y=df_dia_agg["ventas_contado"],
            name="Venta Contado",
            marker=dict(
                color=MV["green"],
                line=dict(color=MV["green_text"], width=1)
            ),
            customdata=custom_info,
            hovertemplate="<b>Contado:</b> $%{y:,.2f} (%{customdata[3]:,} ops)<extra></extra>"
        ))

        # Barra Crédito (#3B82F6)
        fig_evol.add_trace(go.Bar(
            x=df_dia_agg["fecha"],
            y=df_dia_agg["ventas_credito"],
            name="Venta Crédito",
            marker=dict(
                color=MV["navy"],
                line=dict(color=MV["navy"], width=1)
            ),
            customdata=custom_info,
            hovertemplate="<b>Crédito:</b> $%{y:,.2f} (%{customdata[5]:,} ops)<extra></extra>"
        ))

        # Barra Cashea (#F59E0B)
        fig_evol.add_trace(go.Bar(
            x=df_dia_agg["fecha"],
            y=df_dia_agg["ventas_cashea"],
            name="Venta Cashea",
            marker=dict(
                color=MV["amber"],
                line=dict(color=MV["amber"], width=1)
            ),
            customdata=custom_info,
            hovertemplate="<b>Cashea:</b> $%{y:,.2f} (%{customdata[7]:,} ops)<extra></extra>"
        ))

        # Punto invisible para totalizar el día en el hover unificado
        fig_evol.add_trace(go.Scatter(
            x=df_dia_agg["fecha"],
            y=df_dia_agg["total_facturado"],
            name="Total Facturado",
            mode="markers",
            marker=dict(size=0, opacity=0),
            customdata=custom_info,
            hovertemplate="<b>Total Facturado Día:</b> $%{y:,.2f} (%{customdata[1]:,} ops)<br><b>Unidades Vendidas Día:</b> %{customdata[8]:,} uds<extra></extra>"
        ))

        fig_evol.update_layout(
            title="Facturación Diaria por Modalidad de Cobro",
            barmode="stack",
            hovermode="x unified",
            xaxis_title="Fecha",
            yaxis_title="Monto Facturado ($)",
            plot_bgcolor="#5a6876",
            paper_bgcolor="#475564",
            font=dict(color="#f1f5f9"),
            margin=dict(l=40, r=28, t=78, b=40),
            hoverlabel=dict(
                bgcolor="rgba(15, 23, 42, 0.95)",
                bordercolor="#0d9488",
                font_size=13,
                font_family="Inter, sans-serif"
            ),
            xaxis=dict(gridcolor="rgba(255, 255, 255, 0.08)", linecolor="rgba(255, 255, 255, 0.15)"),
            yaxis=dict(gridcolor="rgba(255, 255, 255, 0.08)", linecolor="rgba(255, 255, 255, 0.15)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(aplicar_estilo_farma(fig_evol), width="stretch")

        # --- Nueva Sección: Evolución de Ventas, Ticket Promedio y Operaciones (granularidad adaptativa) ---
        df_v_mes = df_v_dia.copy()
        _fechas_v = pd.to_datetime(df_v_mes["fecha"])
        vista_diaria = _fechas_v.dt.to_period("M").nunique() < 2
        _fmt_periodo = (lambda s: pd.to_datetime(s).dt.strftime("%d/%m")) if vista_diaria \
            else (lambda s: pd.to_datetime(s).dt.to_period("M").astype(str))
        lbl_periodo = "Día" if vista_diaria else "Mes"
        if vista_diaria:
            st.markdown("#### Evolución Día a Día: Facturación, Ticket Promedio y Operaciones")
        else:
            st.markdown("#### Evolución Mes a Mes: Facturación, Ticket Promedio y Operaciones")
        df_v_mes["periodo_mes"] = _fmt_periodo(df_v_mes["fecha"])
        df_v_mes["_orden"] = _fechas_v.dt.to_period("D" if vista_diaria else "M").astype(str)

        # Vincular unidades vendidas por periodo desde df_v_prod si no están en df_v_mes
        if "unidades_vendidas" not in df_v_mes.columns:
            if not df_v_prod.empty:
                df_v_prod_copy = df_v_prod.copy()
                df_v_prod_copy["periodo_mes"] = _fmt_periodo(df_v_prod_copy["fecha"])
                df_uds_mes = df_v_prod_copy.groupby("periodo_mes")["unidades_vendidas"].sum().reset_index()
            else:
                df_uds_mes = pd.DataFrame(columns=["periodo_mes", "unidades_vendidas"])
        else:
            df_uds_mes = df_v_mes.groupby("periodo_mes")["unidades_vendidas"].sum().reset_index()

        df_mes_agg = df_v_mes.groupby("periodo_mes").agg(
            total_facturado=("total_facturado", "sum"),
            ventas_contado=("ventas_contado", "sum"),
            ventas_credito=("ventas_credito", "sum"),
            ventas_cashea=("ventas_cashea", "sum") if "ventas_cashea" in df_v_mes.columns else ("total_facturado", lambda x: 0),
            numero_operaciones=("numero_operaciones", "sum"),
            operaciones_contado=("operaciones_contado", "sum"),
            operaciones_credito=("operaciones_credito", "sum"),
            operaciones_cashea=("operaciones_cashea", "sum") if "operaciones_cashea" in df_v_mes.columns else ("numero_operaciones", lambda x: 0),
            _orden=("_orden", "min")
        ).reset_index().sort_values("_orden")

        if not df_uds_mes.empty:
            df_mes_agg = df_mes_agg.merge(df_uds_mes, on="periodo_mes", how="left")
            df_mes_agg["unidades_vendidas"] = df_mes_agg["unidades_vendidas"].fillna(0).astype(int)
        else:
            df_mes_agg["unidades_vendidas"] = 0

        if not df_mes_agg.empty:
            df_mes_agg["ticket_promedio"] = df_mes_agg["total_facturado"] / df_mes_agg["numero_operaciones"].replace(0, 1)

            col_m_graf, col_m_metr = st.columns([3, 1])

            with col_m_graf:
                from plotly.subplots import make_subplots
                fig_mes = make_subplots(
                    rows=1, cols=1,
                    specs=[[{"secondary_y": True}]]
                )

                # Barras de Facturación
                fig_mes.add_trace(
                    go.Bar(
                        x=df_mes_agg["periodo_mes"],
                        y=df_mes_agg["total_facturado"],
                        name="Facturación Total ($)",
                        marker_color=MV["cyan"],
                        customdata=df_mes_agg["unidades_vendidas"],
                        hovertemplate=f"<b>{lbl_periodo}:</b> %{{x}}<br><b>Venta Total:</b> $%{{y:,.2f}}<br><b>Unidades:</b> %{{customdata:,}} uds<extra></extra>"
                    ),
                    secondary_y=False
                )

                # Línea de Ticket Promedio
                fig_mes.add_trace(
                    go.Scatter(
                        x=df_mes_agg["periodo_mes"],
                        y=df_mes_agg["ticket_promedio"],
                        name="Ticket Promedio ($)",
                        mode="lines+markers" if vista_diaria else "lines+markers+text",
                        text=[f"${v:.2f}" for v in df_mes_agg["ticket_promedio"]],
                        textposition="top center",
                        line=dict(color=MV["amber"], width=3),
                        marker=dict(size=8),
                        hovertemplate="<b>Ticket Promedio:</b> $%{y:,.2f}<extra></extra>"
                    ),
                    secondary_y=True
                )

                # Línea de Operaciones
                fig_mes.add_trace(
                    go.Scatter(
                        x=df_mes_agg["periodo_mes"],
                        y=df_mes_agg["numero_operaciones"],
                        name="Nº Operaciones",
                        mode="lines+markers",
                        line=dict(color=MV["navy"], width=2, dash="dot"),
                        marker=dict(size=7, symbol="square"),
                        hovertemplate="<b>Operaciones:</b> %{y:,}<extra></extra>"
                    ),
                    secondary_y=False
                )

                fig_mes.update_layout(
                    title=f"Tendencia {'Diaria' if vista_diaria else 'Mensual'}: Facturación vs Ticket Promedio y Operaciones",
                    hovermode="x unified",
                    xaxis_title="Día (dd/mm)" if vista_diaria else "Mes (Año-Mes)",
                    margin=dict(l=40, r=40, t=80, b=40),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    xaxis=dict(type="category"),
                    yaxis=dict(title="Monto Facturado ($) / Operaciones"),
                    yaxis2=dict(title="Ticket Promedio ($)", overlaying="y", side="right", showgrid=False)
                )
                st.plotly_chart(aplicar_estilo_farma(fig_mes), width="stretch")

            with col_m_metr:
                st.markdown(f"##### Desglose {'Diario' if vista_diaria else 'Mensual'}")
                MivoDataTable(
                    df_mes_agg[["periodo_mes", "total_facturado", "ticket_promedio", "numero_operaciones", "unidades_vendidas"]],
                    column_config={
                        "periodo_mes": lbl_periodo,
                        "total_facturado": st.column_config.NumberColumn("Ventas ($)", format="$%.2f"),
                        "ticket_promedio": st.column_config.NumberColumn("Ticket Prom.", format="$%.2f"),
                        "numero_operaciones": st.column_config.NumberColumn("Tickets", format="%d"),
                        "unidades_vendidas": st.column_config.NumberColumn("Unidades", format="%d")
                    }
                , key="tbl_01", title=f"Desglose {'diario' if vista_diaria else 'mensual'}")
    else:
        st.warning("No hay registros de ventas para esta selección.")

    col_prod, col_lab = st.columns([3, 2])
    with col_prod:
        col_t_top, col_c_crit = st.columns([2, 1])
        with col_t_top:
            st.markdown("#### Top 20 Productos Más Vendidos")
        with col_c_crit:
            criterio_orden = st.selectbox(
                "Ordenar Top 20 por:",
                options=["Total Facturado ($)", "Unidades Vendidas"],
                index=0,
                key="criterio_top20_ventas"
            )

        if not df_v_prod.empty:
            df_top_p = df_v_prod.groupby(["codigo_articulo", "nombre_producto"]).agg(
                total_venta_monto=("total_venta_monto", "sum"),
                unidades=("unidades_vendidas", "sum")
            ).reset_index()

            if criterio_orden == "Total Facturado ($)":
                df_top_p = df_top_p.sort_values("total_venta_monto", ascending=False).head(20)
                eje_x = "total_venta_monto"
                etiqueta_x = "Venta Total ($)"
                paleta_color = "Teal"
            else:
                df_top_p = df_top_p.sort_values("unidades", ascending=False).head(20)
                eje_x = "unidades"
                etiqueta_x = "Unidades Vendidas"
                paleta_color = "Blues"

            fig_p = px.bar(
                df_top_p, 
                x=eje_x, 
                y="nombre_producto", 
                orientation="h",
                labels={eje_x: etiqueta_x, "nombre_producto": "Producto"},
                color=eje_x,
                color_continuous_scale=paleta_color,
                custom_data=["codigo_articulo", "unidades", "total_venta_monto"],
                height=650
            )
            fig_p.update_traces(
                hovertemplate="<b>Producto:</b> %{y}<br>" +
                              "<b>Cód. Artículo:</b> %{customdata[0]}<br>" +
                              "<b>Total Facturado:</b> $%{customdata[2]:,.2f}<br>" +
                              "<b>Unidades Vendidas:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_p.update_layout(
                yaxis={'categoryorder':'total ascending'},
                plot_bgcolor="#5a6876",
                paper_bgcolor="#475564",
                font=dict(color="#f1f5f9"),
                margin=dict(l=40, r=20, t=30, b=40),
                xaxis=dict(gridcolor="rgba(255, 255, 255, 0.08)", linecolor="rgba(255, 255, 255, 0.15)")
            )
            st.plotly_chart(aplicar_estilo_farma(fig_p), width="stretch")
        else:
            st.info("Sin registros de productos.")

    with col_lab:
        col_t_l_sub1, col_t_l_sub2 = st.tabs(["Laboratorios", "Sublíneas"])
        with col_t_l_sub1:
            st.markdown("#### Participación de laboratorios")
            if not df_v_prod.empty:
                df_lab_agg = df_v_prod.groupby("nombre_laboratorio").agg(
                    total_venta_monto=("total_venta_monto", "sum"),
                    unidades_vendidas=("unidades_vendidas", "sum")
                ).reset_index().sort_values("total_venta_monto", ascending=False)

                if len(df_lab_agg) > 8:
                    top_labs = df_lab_agg.head(8)
                    otros_labs = df_lab_agg.iloc[8:]
                    fila_otros = pd.DataFrame([{
                        "nombre_laboratorio": "Otros laboratorios",
                        "total_venta_monto": otros_labs["total_venta_monto"].sum(),
                        "unidades_vendidas": otros_labs["unidades_vendidas"].sum()
                    }])
                    df_lab_agg = pd.concat([top_labs, fila_otros], ignore_index=True)

                fig_lab_donut = px.pie(
                    df_lab_agg,
                    names="nombre_laboratorio",
                    values="total_venta_monto",
                    hole=0.52,
                    color_discrete_sequence=MV_COLORWAY,
                    custom_data=["unidades_vendidas"]
                )
                fig_lab_donut.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    hovertemplate="<b>Laboratorio:</b> %{label}<br>"
                                  "<b>Venta Total:</b> $%{value:,.2f}<br>"
                                  "<b>Participación:</b> %{percent}<br>"
                                  "<b>Unidades:</b> %{customdata[0]:,} uds<extra></extra>"
                )
                fig_lab_donut.update_layout(
                    height=380,
                    margin=dict(l=16, r=16, t=24, b=24),
                    legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02)
                )
                st.plotly_chart(aplicar_estilo_farma(fig_lab_donut), width="stretch")
            else:
                st.info("Sin registros de laboratorio.")

        with col_t_l_sub2:
            st.markdown("#### Ventas por Sublínea de Producto")
            if not df_v_prod.empty and "descripcion_sublinea" in df_v_prod.columns:
                df_sublin_agg = df_v_prod.groupby("descripcion_sublinea").agg(
                    total_venta_monto=("total_venta_monto", "sum"),
                    unidades_vendidas=("unidades_vendidas", "sum")
                ).reset_index().sort_values("total_venta_monto", ascending=False)

                fig_subl_v = px.pie(
                    df_sublin_agg,
                    names="descripcion_sublinea",
                    values="total_venta_monto",
                    hole=0.52,
                    color_discrete_sequence=MV_COLORWAY,
                    custom_data=["unidades_vendidas"]
                )
                fig_subl_v.update_traces(
                    hovertemplate="<b>Sublínea:</b> %{label}<br>" +
                                  "<b>Venta Total:</b> $%{value:,.2f}<br>" +
                                  "<b>Participación:</b> %{percent}<br>" +
                                  "<b>Unidades Vendidas:</b> %{customdata[0]:,}<extra></extra>"
                )
                st.plotly_chart(aplicar_estilo_farma(fig_subl_v), width="stretch")
            else:
                st.info("Sin registros de sublínea.")

    st.divider()

    # --- COMPARATIVA DE VENTAS ENTRE SUCURSALES ---
    st.markdown("#### Comparativa de Rendimiento Comercial entre Sucursales")
    if not df_v_prod.empty:
        df_v_suc_comp = df_v_prod.copy()
        if "codigo_sucursal" not in df_v_suc_comp.columns or "nombre_sucursal" not in df_v_suc_comp.columns:
            cols_merge_s = [c for c in ["id_sucursal", "codigo_sucursal", "nombre"] if c in df_sucursales.columns]
            df_v_suc_comp = df_v_suc_comp.merge(
                df_sucursales[cols_merge_s].rename(columns={"nombre": "nombre_sucursal"}),
                on="id_sucursal",
                how="left"
            )
        if "nombre_sucursal" not in df_v_suc_comp.columns and "nombre" in df_v_suc_comp.columns:
            df_v_suc_comp["nombre_sucursal"] = df_v_suc_comp["nombre"]

        cols_grp_vsuc = [c for c in ["codigo_sucursal", "nombre_sucursal"] if c in df_v_suc_comp.columns]
        if not cols_grp_vsuc:
            cols_grp_vsuc = ["id_sucursal"]

        df_suc_v_agg = df_v_suc_comp.groupby(cols_grp_vsuc).agg(
            total_facturado=("total_venta_monto", "sum"),
            unidades_vendidas=("unidades_vendidas", "sum"),
            variedad_articulos=("id_producto", "nunique")
        ).reset_index().sort_values("total_facturado", ascending=False)

        col_g_vsuc, col_t_vsuc = st.columns([3, 2])
        with col_g_vsuc:
            fig_vsuc = px.bar(
                df_suc_v_agg,
                x="total_facturado",
                y="nombre_sucursal",
                orientation="h",
                labels={"total_facturado": "Facturación Total ($)", "nombre_sucursal": "Sucursal"},
                title="Ventas Totales por Farmacia ($)",
                color="total_facturado",
                color_continuous_scale="Teal",
                custom_data=["codigo_sucursal", "unidades_vendidas", "variedad_articulos"]
            )
            fig_vsuc.update_traces(
                hovertemplate="<b>%{y}</b> [%{customdata[0]}]<br><b>Facturación:</b> $%{x:,.2f}<br><b>Unidades:</b> %{customdata[1]:,} uds<br><b>Artículos Activos:</b> %{customdata[2]}<extra></extra>"
            )
            fig_vsuc.update_layout(yaxis={'categoryorder':'total ascending'}, height=340)
            st.plotly_chart(aplicar_estilo_farma(fig_vsuc), width="stretch")

        with col_t_vsuc:
            tot_gral_v = df_suc_v_agg["total_facturado"].sum()
            df_suc_v_agg["participacion"] = (df_suc_v_agg["total_facturado"] / tot_gral_v * 100) if tot_gral_v > 0 else 0
            MivoDataTable(
                df_suc_v_agg[["codigo_sucursal", "nombre_sucursal", "total_facturado", "unidades_vendidas", "participacion"]],
                column_config={
                    "codigo_sucursal": "Cód.",
                    "nombre_sucursal": "Farmacia",
                    "total_facturado": st.column_config.NumberColumn("Ventas ($)", format="$%.2f"),
                    "unidades_vendidas": st.column_config.NumberColumn("Unidades", format="%d"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.1f%%")
                }
            , key="tbl_02", title="Ranking de Sucursales")

    st.divider()

    # Tabla Resumen de Ventas por Laboratorio
    if not df_v_prod.empty:
        df_resumen_lab = df_v_prod.groupby(["codigo_laboratorio", "nombre_laboratorio"]).agg(
            total_articulos=("id_producto", "nunique"),
            unidades_vendidas=("unidades_vendidas", "sum"),
            total_venta_monto=("total_venta_monto", "sum")
        ).reset_index()

        total_general_ventas = df_resumen_lab["total_venta_monto"].sum()
        df_resumen_lab["participacion"] = (df_resumen_lab["total_venta_monto"] / total_general_ventas * 100) if total_general_ventas > 0 else 0
        df_resumen_lab["precio_promedio"] = round(df_resumen_lab["total_venta_monto"] / df_resumen_lab["unidades_vendidas"], 2)
        df_resumen_lab = df_resumen_lab.sort_values("total_venta_monto", ascending=False)

        MivoDataTable(
            df_resumen_lab,
            column_config={
                "codigo_laboratorio": "Cód. Lab",
                "nombre_laboratorio": "Laboratorio / Marca",
                "total_articulos": st.column_config.NumberColumn("Cant. Artículos", format="%d"),
                "unidades_vendidas": st.column_config.NumberColumn("Unidades Vendidas", format="%d"),
                "precio_promedio": st.column_config.NumberColumn("Precio Prom. Unit. ($)", format="$%.2f"),
                "total_venta_monto": st.column_config.NumberColumn("Total Facturado ($)", format="$%.2f"),
                "participacion": st.column_config.NumberColumn("% Participación", format="%.2f%%")
            }
        , key="tbl_03", title="Resumen de Ventas por Laboratorio")
    else:
        st.info("Sin registros de laboratorios para este período.")

    st.divider()

    # Tabla Detallada de Todos los Artículos Vendidos
    st.markdown("#### Detalle Completo de Artículos Vendidos")
    if not df_v_prod.empty:
        cols_art_v = ["codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea"]
        if "descripcion_sublinea" in df_v_prod.columns:
            cols_art_v.append("descripcion_sublinea")
        cols_art_v.append("nombre_laboratorio")

        df_detalle_art = df_v_prod.groupby(cols_art_v).agg(
            unidades_vendidas=("unidades_vendidas", "sum"),
            total_venta_monto=("total_venta_monto", "sum")
        ).reset_index()

        df_detalle_art["precio_promedio"] = round(df_detalle_art["total_venta_monto"] / df_detalle_art["unidades_vendidas"], 2)
        df_detalle_art = df_detalle_art.sort_values("total_venta_monto", ascending=False)

        # Imagen del artículo (URL remota vantecsolser.com, fallback local o SVG genérico)
        dir_imgs_prod = os.path.join(os.path.dirname(__file__), "assets", "productos")
        os.makedirs(dir_imgs_prod, exist_ok=True)
        img_generica_b64 = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI4MCIgaGVpZ2h0PSI4MCIgdmlld0JveD0iMCAwIDgwIDgwIj4KICA8cmVjdCB3aWR0aD0iODAiIGhlaWdodD0iODAiIHJ4PSIxMCIgZmlsbD0iIzMzNDE1NSIvPgogIDxyZWN0IHg9IjIyIiB5PSIyMiIgd2lkdGg9IjM2IiBoZWlnaHQ9IjM2IiByeD0iNiIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjOTRhM2I4IiBzdHJva2Utd2lkdGg9IjIuNSIvPgogIDxwYXRoIGQ9Ik0yOCA0OCBMMzYgMzggTDQ0IDQ2IEw0OCA0MiBMNTIgNDgiIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzM4YmRmOCIgc3Ryb2tlLXdpZHRoPSIyLjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPgogIDxjaXJjbGUgY3g9IjM0IiBjeT0iMzIiIHI9IjMiIGZpbGw9IiNmNTllMGIiLz4KPC9zdmc+"

        # URL base configurable para fotos en la nube (ej: en vantecsolser.com/fotos_productos/ o similar)
        # Si está definida en st.secrets["app"]["url_fotos_productos"], se prioriza la nube
        url_fotos_base = ""
        try:
            if "app" in st.secrets and "url_fotos_productos" in st.secrets["app"]:
                url_fotos_base = str(st.secrets["app"]["url_fotos_productos"]).rstrip("/")
        except Exception:
            pass

        def obtener_img_articulo(cb):
            cb_str = str(cb).strip() if pd.notna(cb) else ""
            if not cb_str:
                return img_generica_b64

            # 1. Si hay URL en la nube definida en secrets, apuntar directamente a ella
            if url_fotos_base:
                return f"{url_fotos_base}/{cb_str}.jpg"

            # 2. Buscar si existe en la carpeta local assets/productos/
            for ext in [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"]:
                ruta_img = os.path.join(dir_imgs_prod, f"{cb_str}{ext}")
                if os.path.exists(ruta_img):
                    try:
                        with open(ruta_img, "rb") as f_img:
                            encoded = base64.b64encode(f_img.read()).decode("utf-8")
                            mime = "image/png" if ext.lower() == ".png" else "image/jpeg"
                            return f"data:{mime};base64,{encoded}"
                    except Exception:
                        pass

            # 3. Fallback: URL web estándar en vantecsolser.com o genérica
            return f"https://vantecsolser.com/fotos_productos/{cb_str}.jpg"

        df_detalle_art["imagen"] = df_detalle_art["codigo_barras"].apply(obtener_img_articulo)

        # Reordenar columnas para que la imagen aparezca al inicio
        cols_ordenadas = ["imagen", "codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea"]
        if "descripcion_sublinea" in df_detalle_art.columns:
            cols_ordenadas.append("descripcion_sublinea")
        cols_ordenadas.extend(["nombre_laboratorio", "unidades_vendidas", "precio_promedio", "total_venta_monto"])
        df_detalle_art = df_detalle_art[cols_ordenadas]

        cfg_art_v = {
            "imagen": st.column_config.ImageColumn(
                "Foto",
                help="Imagen del artículo según su código de barras (JPG)",
                width="small"
            ),
            "codigo_articulo": "Cód. Artículo",
            "codigo_barras": "Código de Barras",
            "nombre_producto": "Descripción del Producto",
            "descripcion_linea": "Línea / Categoría",
            "nombre_laboratorio": "Laboratorio",
            "unidades_vendidas": st.column_config.NumberColumn("Unidades", format="%d"),
            "precio_promedio": st.column_config.NumberColumn("Precio Prom. ($)", format="$%.2f"),
            "total_venta_monto": st.column_config.NumberColumn("Total Facturado ($)", format="$%.2f")
        }
        if "descripcion_sublinea" in df_v_prod.columns:
            cfg_art_v["descripcion_sublinea"] = "Sublínea"

        MivoDataTable(
            df_detalle_art,
            column_config=cfg_art_v
        , key="tbl_04", title="Detalle de ventas por artículo")
    else:
        st.info("Sin registros de artículos vendidos para este período.")

    st.divider()

    # Tabla: Ventas por Producto por Sucursal con Filtro Dinámico de Producto
    st.markdown("#### Ventas por Producto por Sucursal")
    if not df_v_prod.empty:
        # Enriquecer con nombre de sucursal si aún no está presente
        df_vp_suc = df_v_prod.copy()
        if "nombre_sucursal" not in df_vp_suc.columns:
            df_vp_suc = df_vp_suc.merge(
                df_sucursales[["id_sucursal", "codigo_sucursal", "nombre"]].rename(columns={"nombre": "nombre_sucursal"}),
                on="id_sucursal",
                how="left"
            )

        # Buscador / selector de producto para filtrar la tabla
        # Construir opciones de productos disponibles en el set filtrado
        prods_unicos = df_vp_suc[["id_producto", "codigo_articulo", "nombre_producto"]].drop_duplicates().sort_values("nombre_producto")
        opciones_prod_filtro = {"Todos los productos": None}
        for _, r_p in prods_unicos.iterrows():
            opciones_prod_filtro[f"[{r_p['codigo_articulo']}] {r_p['nombre_producto']}"] = r_p["id_producto"]

        col_f_prod, col_f_info = st.columns([2, 1])
        with col_f_prod:
            sel_prod_label = st.selectbox(
                "Filtrar por Producto (opcional):",
                options=list(opciones_prod_filtro.keys()),
                key="filtro_prod_sucursal"
            )
        sel_prod_id = opciones_prod_filtro[sel_prod_label]

        df_vp_suc_filtrado = df_vp_suc if sel_prod_id is None else df_vp_suc[df_vp_suc["id_producto"] == sel_prod_id]

        with col_f_info:
            tot_uds_f = df_vp_suc_filtrado["unidades_vendidas"].sum()
            tot_mnt_f = df_vp_suc_filtrado["total_venta_monto"].sum()
            st.metric("Total Unidades", f"{tot_uds_f:,.0f}")
            st.caption(f"Monto Total: **${tot_mnt_f:,.2f}**")

        df_tabla_prod_suc = df_vp_suc_filtrado.groupby(
            ["codigo_sucursal", "nombre_sucursal", "codigo_articulo", "nombre_producto", "nombre_laboratorio"]
        ).agg(
            unidades_vendidas=("unidades_vendidas", "sum"),
            total_venta_monto=("total_venta_monto", "sum")
        ).reset_index()

        df_tabla_prod_suc["precio_promedio"] = round(
            df_tabla_prod_suc["total_venta_monto"] / df_tabla_prod_suc["unidades_vendidas"], 2
        )
        df_tabla_prod_suc = df_tabla_prod_suc.sort_values(
            ["nombre_sucursal", "total_venta_monto"],
            ascending=[True, False]
        )

        MivoDataTable(
            df_tabla_prod_suc,
            height=420,
            column_config={
                "codigo_sucursal": "Cód. Sucursal",
                "nombre_sucursal": "Sucursal / Farmacia",
                "codigo_articulo": "Cód. Artículo",
                "nombre_producto": "Producto",
                "nombre_laboratorio": "Laboratorio",
                "unidades_vendidas": st.column_config.NumberColumn("Unidades Vendidas", format="%d"),
                "precio_promedio": st.column_config.NumberColumn("Precio Prom. ($)", format="$%.2f"),
                "total_venta_monto": st.column_config.NumberColumn("Total Facturado ($)", format="$%.2f")
            }
        , key="tbl_05", title="Productos vendidos por sucursal")

        # Vista rápida estilizada con badges de laboratorio (sin iframe components.html obsoleto)
        with st.expander("Vista rápida estilizada con badges de laboratorio", expanded=False, icon=":material/label:"):
            def badge_lab_html(nombre_lab):
                n_lower = str(nombre_lab).lower()
                if "pfizer" in n_lower:
                    cls = "badge-pfizer"
                elif "novartis" in n_lower:
                    cls = "badge-novartis"
                elif "leti" in n_lower:
                    cls = "badge-leti"
                elif "calox" in n_lower:
                    cls = "badge-calox"
                else:
                    cls = "badge-other"
                return f'<span class="badge-lab {cls}">{nombre_lab}</span>'

            filas_html = []
            for _, r_b in df_tabla_prod_suc.head(15).iterrows():
                b_html = badge_lab_html(r_b["nombre_laboratorio"])
                fila = (
                    '<tr style="border-bottom: 1px solid #E2E8F0;">'
                    f'<td style="padding: 11px 14px; font-weight: 600; color: #323366;">[{r_b["codigo_sucursal"]}] {r_b["nombre_sucursal"]}</td>'
                    f'<td style="padding: 11px 14px; color: #64748B; font-family: monospace;">{r_b["codigo_articulo"]}</td>'
                    f'<td style="padding: 11px 14px; color: #1E293B; font-weight: 500;">{r_b["nombre_producto"]}</td>'
                    f'<td style="padding: 11px 14px;">{b_html}</td>'
                    f'<td style="padding: 11px 14px; text-align: right; color: #1E293B;">{int(r_b["unidades_vendidas"]):,}</td>'
                    f'<td style="padding: 11px 14px; text-align: right; color: #0099CD; font-weight: 700;">${r_b["total_venta_monto"]:,.2f}</td>'
                    '</tr>'
                )
                filas_html.append(fila)

            tabla_estilizada = (
                '<div style="background:#FFFFFF;border-radius:12px;border:1px solid #E2E8F0;overflow-x:auto;">'
                '<table style="width:100%;border-collapse:collapse;font-size:13.5px;min-width:640px;">'
                '<thead>'
                '<tr style="background:#323366;color:#FFFFFF;text-transform:uppercase;font-size:11.5px;letter-spacing:0.04em;">'
                '<th style="padding:11px 14px;text-align:left;">Sucursal</th>'
                '<th style="padding:11px 14px;text-align:left;">Cód. Artículo</th>'
                '<th style="padding:11px 14px;text-align:left;">Producto</th>'
                '<th style="padding:11px 14px;text-align:left;">Laboratorio</th>'
                '<th style="padding:11px 14px;text-align:right;">Unidades</th>'
                '<th style="padding:11px 14px;text-align:right;">Total Facturado</th>'
                '</tr>'
                '</thead>'
                '<tbody>' + "".join(filas_html) + '</tbody>'
                '</table></div>'
            )
            st.html(tabla_estilizada)
    else:
        st.info("Sin registros de productos por sucursal para este período.")

# =========================================================================
# TAB 2: COMPRAS & PROVEEDORES
# =========================================================================
elif modulo_activo == "compras":
    msg_comp = []
    if filtro_tipo_prov_activo:
        msg_comp.append(f"Tipo Prov: **{tipo_prov_sel}**")
    if filtro_seg_prov_activo:
        msg_comp.append(f"Segmento: **{seg_prov_sel}**")
    if filtro_prov_activo:
        msg_comp.append(f"Proveedor: **{prov_label}**")
    if filtro_lab_activo:
        msg_comp.append(f"Laboratorio: **{lab_label}**")
    if filtro_linea_activo:
        msg_comp.append(f"Línea: **{linea_label}**")
    if filtro_sublinea_activo:
        msg_comp.append(f"Sublínea: **{sublinea_label}**")
    if msg_comp:
        st.info(f"Compras filtradas por: {' | '.join(msg_comp)}")

    st.subheader("Gestión de Compras y Abastecimiento de Mercancía")

    tot_comp_monto = df_comp["total_compra_monto"].sum() if not df_comp.empty else (df_c_dia["total_comprado"].sum() if not df_c_dia.empty else 0)
    tot_comp_uds = df_comp["unidades_compradas"].sum() if not df_comp.empty else (df_c_dia["unidades_compradas"].sum() if not df_c_dia.empty else 0)
    cant_proveedores_activos = df_comp["id_proveedor"].nunique() if not df_comp.empty else 0
    tot_cmp_contado = df_c_dia["compras_contado"].sum() if "compras_contado" in df_c_dia and not df_c_dia.empty else 0
    tot_cmp_credito = df_c_dia["compras_credito"].sum() if "compras_credito" in df_c_dia and not df_c_dia.empty else 0
    tot_facturas_compra = df_c_dia["numero_facturas_compra"].sum() if "numero_facturas_compra" in df_c_dia and not df_c_dia.empty else 0

    _c_s_tot = df_c_dia.groupby("fecha")["total_comprado"].sum().sort_index().tolist() if not df_c_dia.empty else []
    _c_s_con = df_c_dia.groupby("fecha")["compras_contado"].sum().sort_index().tolist() if ("compras_contado" in df_c_dia and not df_c_dia.empty) else []
    _c_s_cre = df_c_dia.groupby("fecha")["compras_credito"].sum().sort_index().tolist() if ("compras_credito" in df_c_dia and not df_c_dia.empty) else []
    _c_s_uds = df_c_dia.groupby("fecha")["unidades_compradas"].sum().sort_index().tolist() if ("unidades_compradas" in df_c_dia and not df_c_dia.empty) else []
    _c_s_fac = df_c_dia.groupby("fecha")["numero_facturas_compra"].sum().sort_index().tolist() if ("numero_facturas_compra" in df_c_dia and not df_c_dia.empty) else []
    pct_cmp_con = (tot_cmp_contado / tot_comp_monto * 100) if tot_comp_monto > 0 else 0
    pct_cmp_cre = (tot_cmp_credito / tot_comp_monto * 100) if tot_comp_monto > 0 else 0

    col_cmp1, col_cmp2, col_cmp3, col_cmp4, col_cmp5 = st.columns(5, gap="small")
    with col_cmp1:
        st.markdown(render_kpi_card(
            "Inversión Total", f"${tot_comp_monto:,.2f}", MV["green"],
            icono_key="box", subtexto=f"{cant_proveedores_activos} proveedores activos", subtexto_color=MV["green"],
            valores_spark=_c_s_tot, tipo_spark="linea", card_id="cmp_tot", compacta=True
        ), unsafe_allow_html=True)
    with col_cmp2:
        st.markdown(render_kpi_card(
            "Compras Contado", f"${tot_cmp_contado:,.2f}", MV["green_text"],
            icono_key="cash", subtexto=f"{pct_cmp_con:.1f}% del total", subtexto_color=MV["green_text"],
            valores_spark=_c_s_con, tipo_spark="linea", card_id="cmp_con", compacta=True
        ), unsafe_allow_html=True)
    with col_cmp3:
        st.markdown(render_kpi_card(
            "Compras Crédito", f"${tot_cmp_credito:,.2f}", MV["navy"],
            icono_key="credit", subtexto=f"{pct_cmp_cre:.1f}% del total", subtexto_color=MV["navy"],
            valores_spark=_c_s_cre, tipo_spark="linea", card_id="cmp_cre", compacta=True
        ), unsafe_allow_html=True)
    with col_cmp4:
        st.markdown(render_kpi_card(
            "Unidades Ingresadas", f"{int(tot_comp_uds):,}", "#0891b2",
            icono_key="box", subtexto="Mercancía recibida", subtexto_color="#64748b",
            valores_spark=_c_s_uds, tipo_spark="barras", card_id="cmp_uds", compacta=True
        ), unsafe_allow_html=True)
    with col_cmp5:
        st.markdown(render_kpi_card(
            "Facturas de Compra", f"{int(tot_facturas_compra):,}", "#4f46e5",
            icono_key="chart", subtexto="Documentos registrados", subtexto_color="#64748b",
            valores_spark=_c_s_fac, tipo_spark="linea", card_id="cmp_fac", compacta=True
        ), unsafe_allow_html=True)

    st.divider()

    col_c_izq, col_c_der = st.columns(2)
    with col_c_izq:
        st.markdown("#### Compras Diarias: Contado vs Crédito")
        if not df_c_dia.empty:
            fecha_corte_comp_30d = calcular_corte_diario(df_c_dia["fecha"])
            df_c_dia_30d = df_c_dia[pd.to_datetime(df_c_dia["fecha"]) >= fecha_corte_comp_30d]

            df_c_dia_agg = df_c_dia_30d.groupby("fecha").agg(
                compras_contado=("compras_contado", "sum"),
                compras_credito=("compras_credito", "sum"),
                total_comprado=("total_comprado", "sum"),
                unidades_compradas=("unidades_compradas", "sum"),
                numero_facturas_compra=("numero_facturas_compra", "sum")
            ).reset_index().sort_values("fecha")

            custom_info_cmp = list(zip(
                df_c_dia_agg["total_comprado"],
                df_c_dia_agg["unidades_compradas"],
                df_c_dia_agg["numero_facturas_compra"],
                df_c_dia_agg["compras_contado"],
                df_c_dia_agg["compras_credito"]
            ))

            fig_cf = go.Figure()

            # Barra Compras Contado
            fig_cf.add_trace(go.Bar(
                x=df_c_dia_agg["fecha"],
                y=df_c_dia_agg["compras_contado"],
                name="Compra Contado",
                marker_color=MV["green"],
                customdata=custom_info_cmp,
                hovertemplate="<b>Contado:</b> $%{y:,.2f}<extra></extra>"
            ))

            # Barra Compras Crédito
            fig_cf.add_trace(go.Bar(
                x=df_c_dia_agg["fecha"],
                y=df_c_dia_agg["compras_credito"],
                name="Compra Crédito",
                marker_color=MV["navy"],
                customdata=custom_info_cmp,
                hovertemplate="<b>Crédito:</b> $%{y:,.2f}<extra></extra>"
            ))

            # Marcador totalizador para hover unificado
            fig_cf.add_trace(go.Scatter(
                x=df_c_dia_agg["fecha"],
                y=df_c_dia_agg["total_comprado"],
                name="Total Comprado",
                mode="markers",
                marker=dict(size=0, opacity=0),
                customdata=custom_info_cmp,
                hovertemplate="<b>Total Compras Día:</b> $%{y:,.2f}<br><b>Unidades:</b> %{customdata[1]:,} | <b>Facturas:</b> %{customdata[2]}<extra></extra>"
            ))

            fig_cf.update_layout(
                title="Compras Diarias por Modalidad de Pago",
                barmode="stack",
                hovermode="x unified",
                xaxis_title="Fecha",
                yaxis_title="Monto Inversión ($)",
                margin=dict(l=40, r=28, t=78, b=40),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5)
            )
            st.plotly_chart(aplicar_estilo_farma(fig_cf), width="stretch")
        else:
            st.info("Sin compras registradas para estos filtros.")

    # --- Sección: Compras por Tipo de Proveedor, Segmento y Proveedores ---
    col_c_tipo_prv, col_c_seg_prv, col_c_der = st.columns([1, 1, 1.2])

    with col_c_tipo_prv:
        col_t_tprv, col_c_crit_tprv = st.columns([2, 1])
        with col_t_tprv:
            st.markdown("#### Por Tipo")
        with col_c_crit_tprv:
            criterio_orden_tprv = st.selectbox(
                "Ordenar por:",
                options=["Inversión Total ($)", "Unidades Compradas"],
                index=0,
                key="criterio_tprv_compras"
            )

        if not df_comp.empty and "tipo_proveedor" in df_comp.columns:
            df_c_tprov = df_comp.groupby("tipo_proveedor").agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index()

            col_ord_t = "total_compra_monto" if criterio_orden_tprv == "Inversión Total ($)" else "unidades_compradas"
            df_c_tprov = df_c_tprov.sort_values(col_ord_t, ascending=False)

            if criterio_orden_tprv == "Inversión Total ($)":
                eje_x_tprv = "total_compra_monto"
                lbl_x_tprv = "Inversión ($)"
                paleta_tprv = "Teal"
            else:
                eje_x_tprv = "unidades_compradas"
                lbl_x_tprv = "Unidades Compradas"
                paleta_tprv = "GnBu"

            fig_tprv = px.bar(
                df_c_tprov,
                x=eje_x_tprv,
                y="tipo_proveedor",
                orientation="h",
                labels={eje_x_tprv: lbl_x_tprv, "tipo_proveedor": "Tipo"},
                color=eje_x_tprv,
                color_continuous_scale=paleta_tprv,
                custom_data=["tipo_proveedor", "unidades_compradas", "total_compra_monto"]
            )
            fig_tprv.update_traces(
                hovertemplate="<b>Tipo:</b> %{y}<br>" +
                              "<b>Inversión Total:</b> $%{customdata[2]:,.2f}<br>" +
                              "<b>Unidades Compradas:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_tprv.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(aplicar_estilo_farma(fig_tprv), width="stretch")
        else:
            st.info("Sin datos para tipos de proveedor.")

    with col_c_seg_prv:
        col_t_seg, col_c_crit_seg = st.columns([2, 1])
        with col_t_seg:
            st.markdown("#### Por Segmento")
        with col_c_crit_seg:
            criterio_orden_seg = st.selectbox(
                "Ordenar por:",
                options=["Inversión Total ($)", "Unidades Compradas"],
                index=0,
                key="criterio_seg_compras"
            )

        if not df_comp.empty and "segmento" in df_comp.columns:
            df_c_seg = df_comp.groupby("segmento").agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index()

            col_ord_s = "total_compra_monto" if criterio_orden_seg == "Inversión Total ($)" else "unidades_compradas"
            df_c_seg = df_c_seg.sort_values(col_ord_s, ascending=False)

            if criterio_orden_seg == "Inversión Total ($)":
                eje_x_seg = "total_compra_monto"
                lbl_x_seg = "Inversión ($)"
                paleta_seg = "Purples"
            else:
                eje_x_seg = "unidades_compradas"
                lbl_x_seg = "Unidades Compradas"
                paleta_seg = "BuPu"

            fig_seg = px.bar(
                df_c_seg,
                x=eje_x_seg,
                y="segmento",
                orientation="h",
                labels={eje_x_seg: lbl_x_seg, "segmento": "Segmento"},
                color=eje_x_seg,
                color_continuous_scale=paleta_seg,
                custom_data=["segmento", "unidades_compradas", "total_compra_monto"]
            )
            fig_seg.update_traces(
                hovertemplate="<b>Segmento:</b> %{y}<br>" +
                              "<b>Inversión Total:</b> $%{customdata[2]:,.2f}<br>" +
                              "<b>Unidades Compradas:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_seg.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(aplicar_estilo_farma(fig_seg), width="stretch")
        else:
            st.info("Sin datos para segmentos de proveedor.")

    with col_c_der:
        col_t_prov, col_c_crit_prov = st.columns([1.3, 1.1], vertical_alignment="bottom")
        with col_t_prov:
            st.markdown("#### Top 10 Droguerías / Provs")
        with col_c_crit_prov:
            criterio_orden_prov = st.selectbox(
                "Ordenar por:",
                options=["Inversión Total ($)", "Unidades Compradas"],
                index=0,
                key="criterio_prov_compras"
            )

        if not df_comp.empty:
            df_c_prov = df_comp.groupby(["codigo_proveedor", "nombre_proveedor"]).agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index()

            if criterio_orden_prov == "Inversión Total ($)":
                df_top_prov = df_c_prov.sort_values("total_compra_monto", ascending=False).head(10)
                eje_x_prov = "total_compra_monto"
                lbl_x_prov = "Inversión ($)"
                paleta_prov = ["#BAE6FD", "#0099CD", "#323366"]
            else:
                df_top_prov = df_c_prov.sort_values("unidades_compradas", ascending=False).head(10)
                eje_x_prov = "unidades_compradas"
                lbl_x_prov = "Unidades Compradas"
                paleta_prov = ["#C7ECD7", "#6FBE95", "#15803D"]

            fig_cp = px.bar(
                df_top_prov,
                x=eje_x_prov,
                y="nombre_proveedor",
                orientation="h",
                labels={eje_x_prov: lbl_x_prov, "nombre_proveedor": "Proveedor"},
                color=eje_x_prov,
                color_continuous_scale=paleta_prov,
                custom_data=["codigo_proveedor", "unidades_compradas", "total_compra_monto"]
            )
            fig_cp.update_traces(
                hovertemplate="<b>Proveedor:</b> %{y} [%{customdata[0]}]<br>" +
                              "<b>Inversión Total:</b> $%{customdata[2]:,.2f}<br>" +
                              "<b>Unidades Adquiridas:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_cp.update_layout(
                yaxis={"categoryorder": "total ascending"},
                xaxis=dict(tickprefix="$" if eje_x_prov == "total_compra_monto" else "", tickformat=",.0f"),
                margin=dict(l=20, r=24, t=24, b=36),
            )
            st.plotly_chart(aplicar_estilo_farma(fig_cp), width="stretch")
        else:
            st.info("Sin datos de proveedores.")

    st.divider()

    # Compras por Laboratorio (Top 10 + Otros con selector de ordenamiento)
    col_c_lab_bar, col_c_lab_pie = st.columns([3, 2])
    with col_c_lab_bar:
        col_t_lab_c, col_c_crit_lab = st.columns([2, 1])
        with col_t_lab_c:
            st.markdown("#### Top 10 Compras por Laboratorio")
        with col_c_crit_lab:
            criterio_orden_lab = st.selectbox(
                "Ordenar por:",
                options=["Inversión Total ($)", "Unidades Compradas"],
                index=0,
                key="criterio_lab_compras"
            )

        if not df_comp.empty:
            df_c_lab_raw = df_comp.groupby("nombre_laboratorio").agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index()

            # Ordenar según criterio seleccionado
            col_orden = "total_compra_monto" if criterio_orden_lab == "Inversión Total ($)" else "unidades_compradas"
            df_c_lab_sorted = df_c_lab_raw.sort_values(col_orden, ascending=False)

            # Separar Top 10 y agrupar el resto en "Otros"
            if len(df_c_lab_sorted) > 10:
                df_top10 = df_c_lab_sorted.head(10).copy()
                df_resto = df_c_lab_sorted.iloc[10:]

                fila_otros = pd.DataFrame([{
                    "nombre_laboratorio": "Otros Laboratorios",
                    "total_compra_monto": df_resto["total_compra_monto"].sum(),
                    "unidades_compradas": df_resto["unidades_compradas"].sum()
                }])
                df_c_lab_ordenado = pd.concat([df_top10, fila_otros], ignore_index=True)
            else:
                df_c_lab_ordenado = df_c_lab_sorted.copy()

            if criterio_orden_lab == "Inversión Total ($)":
                eje_x_lab = "total_compra_monto"
                lbl_x_lab = "Inversión ($)"
                paleta_lab = "Viridis"
            else:
                eje_x_lab = "unidades_compradas"
                lbl_x_lab = "Unidades Compradas"
                paleta_lab = "Purples"

            fig_clab = px.bar(
                df_c_lab_ordenado,
                x=eje_x_lab,
                y="nombre_laboratorio",
                orientation="h",
                labels={eje_x_lab: lbl_x_lab, "nombre_laboratorio": "Laboratorio"},
                title="Top 10 Laboratorios + Otros",
                color=eje_x_lab,
                color_continuous_scale=paleta_lab,
                custom_data=["unidades_compradas", "total_compra_monto"]
            )
            fig_clab.update_traces(
                hovertemplate="<b>Laboratorio:</b> %{y}<br>" +
                              "<b>Inversión Total:</b> $%{customdata[1]:,.2f}<br>" +
                              "<b>Unidades Compradas:</b> %{customdata[0]:,}<extra></extra>"
            )
            fig_clab.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(aplicar_estilo_farma(fig_clab), width="stretch")
        else:
            st.info("Sin compras por laboratorio.")

    with col_c_lab_pie:
        st.markdown("#### Distribución de Compras por Laboratorio")
        if not df_comp.empty:
            fig_clab_pie = px.pie(
                df_c_lab_ordenado,
                names="nombre_laboratorio",
                values="total_compra_monto",
                hole=0.52,
                custom_data=["unidades_compradas"]
            )
            fig_clab_pie.update_traces(
                hovertemplate="<b>Laboratorio:</b> %{label}<br>" +
                              "<b>Inversión:</b> $%{value:,.2f}<br>" +
                              "<b>Participación:</b> %{percent}<br>" +
                              "<b>Unidades Compradas:</b> %{customdata[0]:,}<extra></extra>"
            )
            st.plotly_chart(aplicar_estilo_farma(fig_clab_pie), width="stretch")
        else:
            st.info("Sin datos para distribución de laboratorios.")

    # --- Nueva Sección: Evolución Mes a Mes de Compras por Laboratorio y por Proveedor ---
    st.markdown("#### Evolución Mes a Mes de Compras: Por Laboratorio y por Proveedor")
    if not df_comp.empty:
        df_comp_mes = df_comp.copy()
        df_comp_mes["periodo_mes"] = pd.to_datetime(df_comp_mes["fecha"]).dt.to_period("M").astype(str)

        col_cmes_lab, col_cmes_prv = st.columns(2)

        with col_cmes_lab:
            st.markdown("##### Compras Mensuales por Laboratorio ($) [Top 10 + Otros]")
            # Identificar Top 10 laboratorios globales en el período
            top10_labs_globales = df_comp.groupby("nombre_laboratorio")["total_compra_monto"].sum().nlargest(10).index.tolist()
            df_comp_mes_lab = df_comp_mes.copy()
            df_comp_mes_lab["lab_display"] = df_comp_mes_lab["nombre_laboratorio"].apply(
                lambda x: x if x in top10_labs_globales else "Otros Laboratorios"
            )

            # Orden alfabético: los nombres de laboratorios de A a Z y "Otros Laboratorios" al final
            labs_alfabeticos = sorted([l for l in df_comp_mes_lab["lab_display"].unique() if l != "Otros Laboratorios"])
            if "Otros Laboratorios" in df_comp_mes_lab["lab_display"].values:
                labs_alfabeticos.append("Otros Laboratorios")

            df_mes_lab = df_comp_mes_lab.groupby(["periodo_mes", "lab_display"]).agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index().sort_values("periodo_mes")

            fig_mes_lab = px.bar(
                df_mes_lab,
                x="periodo_mes",
                y="total_compra_monto",
                color="lab_display",
                category_orders={"lab_display": labs_alfabeticos},
                labels={"periodo_mes": "Mes", "total_compra_monto": "Inversión ($)", "lab_display": "Laboratorio"},
                barmode="stack",
                custom_data=["lab_display", "unidades_compradas"]
            )
            fig_mes_lab.update_traces(
                hovertemplate="<b>Mes:</b> %{x}<br><b>Laboratorio:</b> %{customdata[0]}<br><b>Inversión:</b> $%{y:,.2f}<br><b>Unidades:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_mes_lab.update_layout(
                hovermode="x unified",
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.22,
                    xanchor="center",
                    x=0.5,
                    title_text=""
                ),
                margin=dict(t=20, b=80)
            )
            st.plotly_chart(aplicar_estilo_farma(fig_mes_lab), width="stretch")

        with col_cmes_prv:
            st.markdown("##### Compras Mensuales por Proveedor / Droguería ($) [Top 10 + Otros]")
            # Identificar Top 10 proveedores globales en el período
            top10_prvs_globales = df_comp.groupby("nombre_proveedor")["total_compra_monto"].sum().nlargest(10).index.tolist()
            df_comp_mes_prv = df_comp_mes.copy()
            df_comp_mes_prv["prv_display"] = df_comp_mes_prv["nombre_proveedor"].apply(
                lambda x: x if x in top10_prvs_globales else "Otros Proveedores"
            )

            # Orden alfabético: los nombres de droguerías de A a Z y "Otros Proveedores" al final
            prvs_alfabeticos = sorted([p for p in df_comp_mes_prv["prv_display"].unique() if p != "Otros Proveedores"])
            if "Otros Proveedores" in df_comp_mes_prv["prv_display"].values:
                prvs_alfabeticos.append("Otros Proveedores")

            df_mes_prv = df_comp_mes_prv.groupby(["periodo_mes", "prv_display"]).agg(
                total_compra_monto=("total_compra_monto", "sum"),
                unidades_compradas=("unidades_compradas", "sum")
            ).reset_index().sort_values("periodo_mes")

            fig_mes_prv = px.bar(
                df_mes_prv,
                x="periodo_mes",
                y="total_compra_monto",
                color="prv_display",
                category_orders={"prv_display": prvs_alfabeticos},
                labels={"periodo_mes": "Mes", "total_compra_monto": "Inversión ($)", "prv_display": "Droguería"},
                barmode="stack",
                custom_data=["prv_display", "unidades_compradas"]
            )
            fig_mes_prv.update_traces(
                hovertemplate="<b>Mes:</b> %{x}<br><b>Droguería:</b> %{customdata[0]}<br><b>Inversión:</b> $%{y:,.2f}<br><b>Unidades:</b> %{customdata[1]:,}<extra></extra>"
            )
            fig_mes_prv.update_layout(
                hovermode="x unified",
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.22,
                    xanchor="center",
                    x=0.5,
                    title_text=""
                ),
                margin=dict(t=20, b=80)
            )
            st.plotly_chart(aplicar_estilo_farma(fig_mes_prv), width="stretch")
    else:
        st.info("Sin registros de compras para la evolución mensual.")

    st.divider()

    # Tabla Resumen de Compras por Laboratorio
    if not df_comp.empty:
        df_resumen_comp_lab = df_comp.groupby(["codigo_laboratorio", "nombre_laboratorio"]).agg(
            total_articulos=("id_producto", "nunique"),
            unidades_compradas=("unidades_compradas", "sum"),
            total_compra_monto=("total_compra_monto", "sum")
        ).reset_index()

        total_general_compras = df_resumen_comp_lab["total_compra_monto"].sum()
        df_resumen_comp_lab["participacion"] = (df_resumen_comp_lab["total_compra_monto"] / total_general_compras * 100) if total_general_compras > 0 else 0
        df_resumen_comp_lab["costo_promedio"] = round(df_resumen_comp_lab["total_compra_monto"] / df_resumen_comp_lab["unidades_compradas"], 2)
        df_resumen_comp_lab = df_resumen_comp_lab.sort_values("total_compra_monto", ascending=False)

        MivoDataTable(
            df_resumen_comp_lab,
            column_config={
                "codigo_laboratorio": "Cód. Lab",
                "nombre_laboratorio": "Laboratorio / Marca",
                "total_articulos": st.column_config.NumberColumn("Cant. Artículos", format="%d"),
                "unidades_compradas": st.column_config.NumberColumn("Unidades Compradas", format="%d"),
                "costo_promedio": st.column_config.NumberColumn("Costo Prom. Unit. ($)", format="$%.2f"),
                "total_compra_monto": st.column_config.NumberColumn("Inversión Total ($)", format="$%.2f"),
                "participacion": st.column_config.NumberColumn("% Participación", format="%.2f%%")
            }
        , key="tbl_06", title="Resumen de Compras por Laboratorio")
    else:
        st.info("Sin registros de compras por laboratorios para este período.")

    st.divider()

    # Reorganización de resúmenes de compras en pestañas de ancho completo (Enterprise Data Grid)
    col_t_res_prv, col_t_res_tprv, col_t_res_seg, col_t_res_subl = st.tabs([
        "Por proveedor / droguería", "Por tipo de proveedor", "Por segmento", "Por sublínea"
    ])

    with col_t_res_tprv:
        if not df_comp.empty and "tipo_proveedor" in df_comp.columns:
            df_resumen_tprv = df_comp.groupby("tipo_proveedor").agg(
                total_proveedores=("id_proveedor", "nunique"),
                unidades_compradas=("unidades_compradas", "sum"),
                total_compra_monto=("total_compra_monto", "sum")
            ).reset_index()

            tot_gen_tprv = df_resumen_tprv["total_compra_monto"].sum()
            df_resumen_tprv["participacion"] = (df_resumen_tprv["total_compra_monto"] / tot_gen_tprv * 100) if tot_gen_tprv > 0 else 0
            df_resumen_tprv = df_resumen_tprv.sort_values("total_compra_monto", ascending=False)

            MivoDataTable(
                df_resumen_tprv,
                column_config={
                    "tipo_proveedor": "Tipo de Proveedor",
                    "total_proveedores": st.column_config.NumberColumn("Cant. Provs", format="%d"),
                    "unidades_compradas": st.column_config.NumberColumn("Unidades", format="%d"),
                    "total_compra_monto": st.column_config.NumberColumn("Inversión ($)", format="$%.2f"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.2f%%")
                }
            , key="tbl_07", title="Resumen por Tipo")
        else:
            st.info("Sin registros de tipos.")

    with col_t_res_seg:
        if not df_comp.empty and "segmento" in df_comp.columns:
            df_resumen_seg = df_comp.groupby("segmento").agg(
                total_proveedores=("id_proveedor", "nunique"),
                unidades_compradas=("unidades_compradas", "sum"),
                total_compra_monto=("total_compra_monto", "sum")
            ).reset_index()

            tot_gen_seg = df_resumen_seg["total_compra_monto"].sum()
            df_resumen_seg["participacion"] = (df_resumen_seg["total_compra_monto"] / tot_gen_seg * 100) if tot_gen_seg > 0 else 0
            df_resumen_seg = df_resumen_seg.sort_values("total_compra_monto", ascending=False)

            MivoDataTable(
                df_resumen_seg,
                column_config={
                    "segmento": "Segmento",
                    "total_proveedores": st.column_config.NumberColumn("Cant. Provs", format="%d"),
                    "unidades_compradas": st.column_config.NumberColumn("Unidades", format="%d"),
                    "total_compra_monto": st.column_config.NumberColumn("Inversión ($)", format="$%.2f"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.2f%%")
                }
            , key="tbl_08", title="Resumen por Segmento")
        else:
            st.info("Sin registros de segmentos.")

    with col_t_res_prv:
        if not df_comp.empty:
            cols_grp_prv = ["codigo_proveedor", "nombre_proveedor"]
            if "tipo_proveedor" in df_comp.columns:
                cols_grp_prv.append("tipo_proveedor")
            if "segmento" in df_comp.columns:
                cols_grp_prv.append("segmento")

            df_resumen_prv = df_comp.groupby(cols_grp_prv).agg(
                total_articulos=("id_producto", "nunique"),
                unidades_compradas=("unidades_compradas", "sum"),
                total_compra_monto=("total_compra_monto", "sum")
            ).reset_index()

            tot_gen_prv = df_resumen_prv["total_compra_monto"].sum()
            df_resumen_prv["participacion"] = (df_resumen_prv["total_compra_monto"] / tot_gen_prv * 100) if tot_gen_prv > 0 else 0
            df_resumen_prv = df_resumen_prv.sort_values("total_compra_monto", ascending=False)

            cfg_tbl_prv = {
                "codigo_proveedor": "Cód. Prov",
                "nombre_proveedor": "Proveedor / Droguería",
                "total_articulos": st.column_config.NumberColumn("Cant. Art.", format="%d"),
                "unidades_compradas": st.column_config.NumberColumn("Unidades", format="%d"),
                "total_compra_monto": st.column_config.NumberColumn("Inversión ($)", format="$%.2f"),
                "participacion": st.column_config.NumberColumn("% Part.", format="%.2f%%")
            }
            if "tipo_proveedor" in df_comp.columns:
                cfg_tbl_prv["tipo_proveedor"] = "Tipo"
            if "segmento" in df_comp.columns:
                cfg_tbl_prv["segmento"] = "Segmento"

            MivoDataTable(
                df_resumen_prv,
                column_config=cfg_tbl_prv
            , key="tbl_09", title="Resumen de compras por proveedor")
        else:
            st.info("Sin registros de proveedores.")

    with col_t_res_subl:
        if not df_comp.empty and "descripcion_sublinea" in df_comp.columns:
            df_resumen_subl = df_comp.groupby("descripcion_sublinea").agg(
                total_articulos=("id_producto", "nunique"),
                unidades_compradas=("unidades_compradas", "sum"),
                total_compra_monto=("total_compra_monto", "sum")
            ).reset_index()

            tot_gen_subl = df_resumen_subl["total_compra_monto"].sum()
            df_resumen_subl["participacion"] = (df_resumen_subl["total_compra_monto"] / tot_gen_subl * 100) if tot_gen_subl > 0 else 0
            df_resumen_subl = df_resumen_subl.sort_values("total_compra_monto", ascending=False)

            MivoDataTable(
                df_resumen_subl,
                column_config={
                    "descripcion_sublinea": "Sublínea",
                    "total_articulos": st.column_config.NumberColumn("Cant. Art.", format="%d"),
                    "unidades_compradas": st.column_config.NumberColumn("Unidades", format="%d"),
                    "total_compra_monto": st.column_config.NumberColumn("Inversión ($)", format="$%.2f"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.2f%%")
                }
            , key="tbl_10", title="Por Sublínea")
        else:
            st.info("Sin registros de sublíneas.")

    st.divider()

    # --- COMPARATIVA DE COMPRAS ENTRE SUCURSALES ---
    st.markdown("#### Comparativa de Compras y Abastecimiento entre Sucursales")
    if not df_comp.empty:
        df_comp_suc = df_comp.copy()
        if "codigo_sucursal" not in df_comp_suc.columns or "nombre_sucursal" not in df_comp_suc.columns:
            cols_merge_cs = [c for c in ["id_sucursal", "codigo_sucursal", "nombre"] if c in df_sucursales.columns]
            df_comp_suc = df_comp_suc.merge(
                df_sucursales[cols_merge_cs].rename(columns={"nombre": "nombre_sucursal"}),
                on="id_sucursal",
                how="left"
            )
        if "nombre_sucursal" not in df_comp_suc.columns and "nombre" in df_comp_suc.columns:
            df_comp_suc["nombre_sucursal"] = df_comp_suc["nombre"]

        cols_grp_csuc = [c for c in ["codigo_sucursal", "nombre_sucursal"] if c in df_comp_suc.columns]
        if not cols_grp_csuc:
            cols_grp_csuc = ["id_sucursal"]

        df_suc_c_agg = df_comp_suc.groupby(cols_grp_csuc).agg(
            total_comprado=("total_compra_monto", "sum"),
            unidades_compradas=("unidades_compradas", "sum"),
            droguerias_activas=("id_proveedor", "nunique")
        ).reset_index().sort_values("total_comprado", ascending=False)

        col_g_csuc, col_t_csuc = st.columns([3, 2])
        with col_g_csuc:
            y_col_c = "nombre_sucursal" if "nombre_sucursal" in df_suc_c_agg.columns else cols_grp_csuc[0]
            custom_c = [c for c in ["codigo_sucursal", "unidades_compradas", "droguerias_activas"] if c in df_suc_c_agg.columns]
            fig_csuc = px.bar(
                df_suc_c_agg,
                x="total_comprado",
                y=y_col_c,
                orientation="h",
                labels={"total_comprado": "Inversión en Compras ($)", y_col_c: "Sucursal"},
                title="Inversión en Compras por Farmacia ($)",
                color="total_comprado",
                color_continuous_scale="Oranges",
                custom_data=custom_c
            )
            fig_csuc.update_traces(
                hovertemplate="<b>%{y}</b><br><b>Inversión:</b> $%{x:,.2f}<extra></extra>"
            )
            fig_csuc.update_layout(yaxis={'categoryorder':'total ascending'}, height=340)
            st.plotly_chart(aplicar_estilo_farma(fig_csuc), width="stretch")

        with col_t_csuc:
            tot_gral_c = df_suc_c_agg["total_comprado"].sum()
            df_suc_c_agg["participacion"] = (df_suc_c_agg["total_comprado"] / tot_gral_c * 100) if tot_gral_c > 0 else 0
            cols_tbl_c = [c for c in ["codigo_sucursal", "nombre_sucursal", "total_comprado", "unidades_compradas", "participacion"] if c in df_suc_c_agg.columns]
            MivoDataTable(
                df_suc_c_agg[cols_tbl_c],
                column_config={
                    "codigo_sucursal": "Cód.",
                    "nombre_sucursal": "Farmacia",
                    "total_comprado": st.column_config.NumberColumn("Inversión ($)", format="$%.2f"),
                    "unidades_compradas": st.column_config.NumberColumn("Unidades", format="%d"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.1f%%")
                }
            , key="tbl_11", title="Distribución de Compras")

    st.divider()

    st.markdown("#### Detalle de Artículos Comprados")
    if not df_comp.empty:
        cols_det_c = ["codigo_proveedor", "nombre_proveedor", "descripcion_linea"]
        if "descripcion_sublinea" in df_comp.columns:
            cols_det_c.append("descripcion_sublinea")
        cols_det_c.extend(["nombre_laboratorio", "codigo_articulo", "nombre_producto"])

        df_detalle_comp = df_comp.groupby(cols_det_c).agg(
            unidades=("unidades_compradas", "sum"),
            inversion_total=("total_compra_monto", "sum")
        ).reset_index().sort_values("inversion_total", ascending=False)

        cfg_det_c = {
            "codigo_proveedor": "Cód. Prov.",
            "nombre_proveedor": "Proveedor / Droguería",
            "descripcion_linea": "Línea",
            "nombre_laboratorio": "Laboratorio",
            "codigo_articulo": "Cód. Artículo",
            "nombre_producto": "Producto",
            "unidades": st.column_config.NumberColumn("Unidades Adquiridas", format="%d"),
            "inversion_total": st.column_config.NumberColumn("Inversión Total ($)", format="$%.2f")
        }
        if "descripcion_sublinea" in df_comp.columns:
            cfg_det_c["descripcion_sublinea"] = "Sublínea"

        MivoDataTable(
            df_detalle_comp,
            column_config=cfg_det_c
        , key="tbl_12", title="Detalle de compras por producto")

# =========================================================================
# TAB 3: INVENTARIO & VALORIZACIÓN
# =========================================================================
elif modulo_activo == "inventario":
    st.subheader("Valorización de Inventario y Alertas de Stock")

    tot_unidades_stock = df_inv["stock_actual"].sum() if not df_inv.empty else 0
    tot_valor_inventario = df_inv["valor_total_inventario"].sum() if not df_inv.empty else 0
    tot_valor_pvp = df_inv["valor_venta_inventario"].sum() if "valor_venta_inventario" in df_inv and not df_inv.empty else 0
    margen_potencial = ((tot_valor_pvp - tot_valor_inventario) / tot_valor_pvp * 100) if tot_valor_pvp > 0 else 0

    df_quiebres = df_inv[df_inv["stock_actual"] <= df_inv["stock_minimo"]].copy()
    df_quiebres["faltante"] = df_quiebres["stock_minimo"] - df_quiebres["stock_actual"]
    df_quiebres = df_quiebres.sort_values("faltante", ascending=False)

    _inv_s_cos = df_inv_mes.groupby("periodo_mes")["valor_total_costo"].sum().sort_index().tolist() if not df_inv_mes.empty else []
    _inv_s_pvp = df_inv_mes.groupby("periodo_mes")["valor_total_pvp"].sum().sort_index().tolist() if not df_inv_mes.empty else []
    _inv_s_uds = df_inv_mes.groupby("periodo_mes")["total_unidades"].sum().sort_index().tolist() if not df_inv_mes.empty else []

    col_inv1, col_inv2, col_inv3, col_inv4, col_inv5 = st.columns(5, gap="small")
    with col_inv1:
        st.markdown(render_kpi_card(
            "Valor Costo Total", f"${tot_valor_inventario:,.2f}", MV["cyan"],
            icono_key="coins", subtexto="Costo de reposición", subtexto_color=MV["cyan"],
            valores_spark=_inv_s_cos, tipo_spark="linea", card_id="inv_cos", compacta=True
        ), unsafe_allow_html=True)
    with col_inv2:
        st.markdown(render_kpi_card(
            "Valor a PVP", f"${tot_valor_pvp:,.2f}", MV["cyan"],
            icono_key="trend", subtexto="Valorización comercial", subtexto_color=MV["cyan"],
            valores_spark=_inv_s_pvp, tipo_spark="linea", card_id="inv_pvp", compacta=True
        ), unsafe_allow_html=True)
    with col_inv3:
        st.markdown(render_kpi_card(
            "Margen Potencial", f"{margen_potencial:.1f}%", MV["green"],
            icono_key="chart", subtexto=f"+${(tot_valor_pvp - tot_valor_inventario):,.0f} bruto", subtexto_color="#16a34a",
            valores_spark=_inv_s_pvp, tipo_spark="barras", card_id="inv_mrg", compacta=True
        ), unsafe_allow_html=True)
    with col_inv4:
        st.markdown(render_kpi_card(
            "Unidades en Stock", f"{int(tot_unidades_stock):,}", "#7e22ce",
            icono_key="box", subtexto=f"{df_inv['id_producto'].nunique() if not df_inv.empty else 0:,} SKU activos", subtexto_color="#64748b",
            valores_spark=_inv_s_uds, tipo_spark="barras", card_id="inv_uds", compacta=True
        ), unsafe_allow_html=True)
    with col_inv5:
        st.markdown(render_kpi_card(
            "Quiebres de Stock", f"{len(df_quiebres):,}", "#dc2626",
            icono_key="alert", subtexto="Bajo stock mínimo", subtexto_color="#dc2626",
            valores_spark=None, tipo_spark="barras", card_id="inv_qbr", compacta=True
        ), unsafe_allow_html=True)

    st.divider()

    # --- NUEVA SECCIÓN: EVOLUCIÓN HISTÓRICA DEL VALOR DE INVENTARIO POR MES ---
    st.markdown("#### Evolución del Valor de Inventario Mes a Mes")
    if not df_inv_mes.empty:
        df_inv_mes_agg = df_inv_mes.groupby("periodo_mes").agg(
            valor_total_costo=("valor_total_costo", "sum"),
            valor_total_pvp=("valor_total_pvp", "sum"),
            total_unidades=("total_unidades", "sum")
        ).reset_index().sort_values("periodo_mes")

        df_inv_mes_agg["margen_potencial_pct"] = round(
            (df_inv_mes_agg["valor_total_pvp"] - df_inv_mes_agg["valor_total_costo"]) / df_inv_mes_agg["valor_total_pvp"] * 100, 2
        )

        col_g_imes, col_t_imes = st.columns([3, 2])

        with col_g_imes:
            fig_imes = go.Figure()

            # Barras Valor Costo
            fig_imes.add_trace(go.Bar(
                x=df_inv_mes_agg["periodo_mes"],
                y=df_inv_mes_agg["valor_total_costo"],
                name="Valor Costo ($)",
                marker_color=MV["navy"],
                hovertemplate="<b>Mes:</b> %{x}<br><b>Valor Costo:</b> $%{y:,.2f}<extra></extra>"
            ))

            # Barras Valor PVP
            fig_imes.add_trace(go.Bar(
                x=df_inv_mes_agg["periodo_mes"],
                y=df_inv_mes_agg["valor_total_pvp"],
                name="Valor PVP ($)",
                marker_color=MV["cyan"],
                hovertemplate="<b>Mes:</b> %{x}<br><b>Valor PVP:</b> $%{y:,.2f}<extra></extra>"
            ))

            # Línea de Unidades en Stock
            fig_imes.add_trace(go.Scatter(
                x=df_inv_mes_agg["periodo_mes"],
                y=df_inv_mes_agg["total_unidades"],
                name="Total Unidades",
                mode="lines+markers",
                line=dict(color="#e74c3c", width=2, dash="dot"),
                marker=dict(size=7),
                yaxis="y2",
                hovertemplate="<b>Unidades en Stock:</b> %{y:,}<extra></extra>"
            ))

            fig_imes.update_layout(
                title="Histórico Mensual del Capital Invertido y Potencial Comercial",
                barmode="group",
                hovermode="x unified",
                xaxis_title="Mes (Cierre Mensual)",
                yaxis=dict(title="Valor Total en Dólares ($)"),
                yaxis2=dict(title="Unidades en Stock", overlaying="y", side="right", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(aplicar_estilo_farma(fig_imes), width="stretch")

        with col_t_imes:
            MivoDataTable(
                df_inv_mes_agg[["periodo_mes", "valor_total_costo", "valor_total_pvp", "margen_potencial_pct", "total_unidades"]],
                column_config={
                    "periodo_mes": "Mes",
                    "valor_total_costo": st.column_config.NumberColumn("Valor Costo ($)", format="$%.2f"),
                    "valor_total_pvp": st.column_config.NumberColumn("Valor PVP ($)", format="$%.2f"),
                    "margen_potencial_pct": st.column_config.NumberColumn("Margen %", format="%.1f%%"),
                    "total_unidades": st.column_config.NumberColumn("Unidades", format="%d")
                }
            , key="tbl_13", title="Cierres Mensuales de Inventario")
    else:
        st.info("Sin registros históricos de inventario mensual.")

    st.divider()

    # Valorización por Laboratorio, por Línea y por Sublínea
    col_v_lab, col_v_lin, col_v_sublin = st.columns(3)

    with col_v_lab:
        st.markdown("#### Por Laboratorio")
        if not df_inv.empty:
            df_lab_val = df_inv.groupby("nombre_laboratorio").agg(
                stock_uds=("stock_actual", "sum"),
                monto_valorizado=("valor_total_inventario", "sum")
            ).reset_index().sort_values("monto_valorizado", ascending=False)

            fig_vlab = px.bar(
                df_lab_val.head(10),
                x="monto_valorizado",
                y="nombre_laboratorio",
                orientation="h",
                labels={"monto_valorizado": "Capital Invertido ($)", "nombre_laboratorio": "Laboratorio"},
                color="monto_valorizado",
                color_continuous_scale="Blues"
            )
            fig_vlab.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(aplicar_estilo_farma(fig_vlab), width="stretch")
        else:
            st.info("Sin registros de inventario.")

    with col_v_lin:
        st.markdown("#### Por Línea de Producto")
        if not df_inv.empty:
            df_lin_val = df_inv.groupby("descripcion_linea").agg(
                stock_uds=("stock_actual", "sum"),
                monto_valorizado=("valor_total_inventario", "sum")
            ).reset_index().sort_values("monto_valorizado", ascending=False)

            fig_vlin = px.pie(
                df_lin_val,
                names="descripcion_linea",
                values="monto_valorizado",
                hole=0.52,
                title="Capital por Línea"
            )
            st.plotly_chart(aplicar_estilo_farma(fig_vlin), width="stretch")
        else:
            st.info("Sin registros de líneas.")

    with col_v_sublin:
        st.markdown("#### Por Sublínea de Producto")
        if not df_inv.empty and "descripcion_sublinea" in df_inv.columns:
            df_subl_val = df_inv.groupby("descripcion_sublinea").agg(
                stock_uds=("stock_actual", "sum"),
                monto_valorizado=("valor_total_inventario", "sum")
            ).reset_index().sort_values("monto_valorizado", ascending=False)

            fig_vsubl = px.pie(
                df_subl_val,
                names="descripcion_sublinea",
                values="monto_valorizado",
                hole=0.52,
                title="Capital por Sublínea",
                color_discrete_sequence=px.colors.qualitative.Prism
            )
            st.plotly_chart(aplicar_estilo_farma(fig_vsubl), width="stretch")
        else:
            st.info("Sin registros de sublíneas.")

    st.divider()

    # --- COMPARATIVA DE VALORIZACIÓN DE INVENTARIO ENTRE SUCURSALES ---
    st.markdown("#### Comparativa de Stock y Valorización entre Farmacias")
    if not df_inv.empty:
        df_inv_suc_calc = df_inv.copy()
        if "codigo_sucursal" not in df_inv_suc_calc.columns or "nombre_sucursal" not in df_inv_suc_calc.columns:
            cols_merge_is = [c for c in ["id_sucursal", "codigo_sucursal", "nombre"] if c in df_sucursales.columns]
            df_inv_suc_calc = df_inv_suc_calc.merge(
                df_sucursales[cols_merge_is].rename(columns={"nombre": "nombre_sucursal"}),
                on="id_sucursal",
                how="left"
            )
        if "nombre_sucursal" not in df_inv_suc_calc.columns and "nombre" in df_inv_suc_calc.columns:
            df_inv_suc_calc["nombre_sucursal"] = df_inv_suc_calc["nombre"]

        cols_grp_isuc = [c for c in ["codigo_sucursal", "nombre_sucursal"] if c in df_inv_suc_calc.columns]
        if not cols_grp_isuc:
            cols_grp_isuc = ["id_sucursal"]

        df_suc_inv_agg = df_inv_suc_calc.groupby(cols_grp_isuc).agg(
            valor_costo=("valor_total_inventario", "sum"),
            valor_pvp=("valor_venta_inventario", "sum"),
            stock_unidades=("stock_actual", "sum"),
            articulos_distintos=("id_producto", "nunique")
        ).reset_index().sort_values("valor_costo", ascending=False)

        col_g_isuc, col_t_isuc = st.columns([3, 2])
        with col_g_isuc:
            y_col_i = "nombre_sucursal" if "nombre_sucursal" in df_suc_inv_agg.columns else cols_grp_isuc[0]
            custom_cod = df_suc_inv_agg["codigo_sucursal"] if "codigo_sucursal" in df_suc_inv_agg.columns else [""] * len(df_suc_inv_agg)
            custom_data_i = list(zip(custom_cod, df_suc_inv_agg["stock_unidades"], df_suc_inv_agg["articulos_distintos"]))

            fig_isuc = go.Figure()
            fig_isuc.add_trace(go.Bar(
                x=df_suc_inv_agg[y_col_i],
                y=df_suc_inv_agg["valor_costo"],
                name="Valor Costo ($)",
                marker_color=MV["navy"],
                customdata=custom_data_i,
                hovertemplate="<b>%{x}</b><br><b>Valor Costo:</b> $%{y:,.2f}<br><b>Stock Físico:</b> %{customdata[1]:,} uds<br><b>Artículos:</b> %{customdata[2]}<extra></extra>"
            ))
            fig_isuc.add_trace(go.Bar(
                x=df_suc_inv_agg[y_col_i],
                y=df_suc_inv_agg["valor_pvp"],
                name="Valor PVP ($)",
                marker_color=MV["cyan"],
                hovertemplate="<b>Valor PVP:</b> $%{y:,.2f}<extra></extra>"
            ))
            fig_isuc.update_layout(
                title="Capital Inmovilizado en Stock por Farmacia (Costo vs PVP)",
                barmode="group",
                hovermode="x unified",
                xaxis_title="Farmacia / Sucursal",
                yaxis_title="Dólares ($)",
                height=340,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(aplicar_estilo_farma(fig_isuc), width="stretch")

        with col_t_isuc:
            tot_gral_inv = df_suc_inv_agg["valor_costo"].sum()
            df_suc_inv_agg["participacion"] = (df_suc_inv_agg["valor_costo"] / tot_gral_inv * 100) if tot_gral_inv > 0 else 0
            df_suc_inv_agg["margen_pct"] = round((df_suc_inv_agg["valor_pvp"] - df_suc_inv_agg["valor_costo"]) / df_suc_inv_agg["valor_pvp"] * 100, 1)

            cols_tbl_i = [c for c in ["codigo_sucursal", "nombre_sucursal", "valor_costo", "stock_unidades", "margen_pct", "participacion"] if c in df_suc_inv_agg.columns]
            MivoDataTable(
                df_suc_inv_agg[cols_tbl_i],
                column_config={
                    "codigo_sucursal": "Cód.",
                    "nombre_sucursal": "Farmacia",
                    "valor_costo": st.column_config.NumberColumn("Valor Costo ($)", format="$%.2f"),
                    "stock_unidades": st.column_config.NumberColumn("Stock (Uds)", format="%d"),
                    "margen_pct": st.column_config.NumberColumn("Margen", format="%.1f%%"),
                    "participacion": st.column_config.NumberColumn("% Part.", format="%.1f%%")
                }
            , key="tbl_14", title="Distribución de Capital")

    st.divider()

    # Tabla Detallada de Inventario Valorizado por Artículo
    st.markdown("#### Detalle de Inventario Valorizado por Artículo")
    if not df_inv.empty:
        cols_inv_art = ["codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea"]
        if "descripcion_sublinea" in df_inv.columns:
            cols_inv_art.append("descripcion_sublinea")
        cols_inv_art.append("nombre_laboratorio")

        df_inv_articulo = df_inv.groupby(cols_inv_art).agg(
            stock_actual=("stock_actual", "sum"),
            costo_unitario=("costo_unitario", "mean"),
            precio_unitario=("precio_unitario", "mean"),
            monto_valorizado=("valor_total_inventario", "sum"),
            monto_pvp=("valor_venta_inventario", "sum")
        ).reset_index().sort_values("monto_valorizado", ascending=False)

        cfg_inv_art = {
            "codigo_articulo": "Cód. Artículo",
            "codigo_barras": "Código Barras",
            "nombre_producto": "Producto",
            "descripcion_linea": "Línea",
            "nombre_laboratorio": "Laboratorio",
            "stock_actual": st.column_config.NumberColumn("Stock Disponible", format="%d"),
            "costo_unitario": st.column_config.NumberColumn("Costo Unit.", format="$%.2f"),
            "precio_unitario": st.column_config.NumberColumn("Precio Venta", format="$%.2f"),
            "monto_valorizado": st.column_config.NumberColumn("Valor Costo ($)", format="$%.2f"),
            "monto_pvp": st.column_config.NumberColumn("Valor PVP ($)", format="$%.2f")
        }
        if "descripcion_sublinea" in df_inv.columns:
            cfg_inv_art["descripcion_sublinea"] = "Sublínea"

        MivoDataTable(
            df_inv_articulo,
            column_config=cfg_inv_art
        , key="tbl_15", title="Balance de entradas, salidas y stock")

    st.divider()

    # --- NUEVA SECCIÓN: BALANCE DE MOVIMIENTO POR PRODUCTO (COMPRAS VS VENTAS VS STOCK) ---
    st.markdown("#### Balance de Movimiento por Producto: Compras vs Ventas")
    st.caption("Compara las unidades compradas e ingresadas frente a las unidades vendidas y el stock físico actual en el período.")

    # Calcular agregados de ventas por producto
    if not df_v_prod.empty:
        df_v_prod_agg = df_v_prod.groupby("codigo_articulo").agg(
            unidades_vendidas=("unidades_vendidas", "sum"),
            monto_vendido=("total_venta_monto", "sum")
        ).reset_index()
    else:
        df_v_prod_agg = pd.DataFrame(columns=["codigo_articulo", "unidades_vendidas", "monto_vendido"])

    # Calcular agregados de compras por producto
    if not df_comp.empty:
        df_comp_prod_agg = df_comp.groupby("codigo_articulo").agg(
            unidades_compradas=("unidades_compradas", "sum"),
            monto_comprado=("total_compra_monto", "sum")
        ).reset_index()
    else:
        df_comp_prod_agg = pd.DataFrame(columns=["codigo_articulo", "unidades_compradas", "monto_comprado"])

    # Base de inventario / catálogo de productos
    cols_base_bal = ["codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea"]
    if "descripcion_sublinea" in df_inv.columns:
        cols_base_bal.append("descripcion_sublinea")
    cols_base_bal.append("nombre_laboratorio")

    if not df_inv.empty:
        df_inv_base = df_inv.groupby(cols_base_bal).agg(
            stock_actual=("stock_actual", "sum"),
            stock_minimo=("stock_minimo", "sum")
        ).reset_index()

        df_balance = df_inv_base.merge(df_comp_prod_agg, on="codigo_articulo", how="left")
        df_balance = df_balance.merge(df_v_prod_agg, on="codigo_articulo", how="left")
    else:
        df_balance = pd.merge(df_comp_prod_agg, df_v_prod_agg, on="codigo_articulo", how="outer")
        if not df_balance.empty and not df_catalogo_prod.empty:
            cols_cat_merge = ["codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea"]
            if "descripcion_sublinea" in df_catalogo_prod.columns:
                cols_cat_merge.append("descripcion_sublinea")
            cols_cat_merge.append("nombre_laboratorio")
            df_balance = df_balance.merge(df_catalogo_prod[cols_cat_merge], on="codigo_articulo", how="left")
            df_balance["stock_actual"] = 0
            df_balance["stock_minimo"] = 0

    if not df_balance.empty:
        df_balance["unidades_compradas"] = df_balance["unidades_compradas"].fillna(0).astype(int)
        df_balance["unidades_vendidas"] = df_balance["unidades_vendidas"].fillna(0).astype(int)
        df_balance["monto_comprado"] = df_balance["monto_comprado"].fillna(0.0)
        df_balance["monto_vendido"] = df_balance["monto_vendido"].fillna(0.0)
        if "stock_actual" not in df_balance.columns:
            df_balance["stock_actual"] = 0
        df_balance["balance_unidades"] = df_balance["unidades_compradas"] - df_balance["unidades_vendidas"]

        # Buscador / filtro rápido de texto dentro de esta tabla
        col_bf_txt, col_bf_m1, col_bf_m2, col_bf_m3 = st.columns([2, 1, 1, 1])
        with col_bf_txt:
            filtro_txt_bal = st.text_input(
                "Filtrar producto en balance:",
                placeholder="Nombre, código o laboratorio...",
                key="filtro_txt_bal_inv"
            ).strip().lower()

        df_balance_mostrado = df_balance.copy()
        if filtro_txt_bal:
            mask_bal = (
                df_balance_mostrado["nombre_producto"].astype(str).str.lower().str.contains(filtro_txt_bal, na=False) |
                df_balance_mostrado["codigo_articulo"].astype(str).str.lower().str.contains(filtro_txt_bal, na=False) |
                df_balance_mostrado["nombre_laboratorio"].astype(str).str.lower().str.contains(filtro_txt_bal, na=False)
            )
            df_balance_mostrado = df_balance_mostrado[mask_bal]

        with col_bf_m1:
            st.metric("Total Uds Compradas", f"{df_balance_mostrado['unidades_compradas'].sum():,}")
        with col_bf_m2:
            st.metric("Total Uds Vendidas", f"{df_balance_mostrado['unidades_vendidas'].sum():,}")
        with col_bf_m3:
            st.metric("Stock Actual Total", f"{df_balance_mostrado['stock_actual'].sum():,}")

        # Ordenar por mayor volumen de movimiento (compras + ventas)
        df_balance_mostrado["movimiento_total"] = df_balance_mostrado["unidades_compradas"] + df_balance_mostrado["unidades_vendidas"]
        df_balance_mostrado = df_balance_mostrado.sort_values("movimiento_total", ascending=False)

        cols_mostrar_bal = [
            "codigo_articulo", "codigo_barras", "nombre_producto", "nombre_laboratorio", "descripcion_linea"
        ]
        if "descripcion_sublinea" in df_balance_mostrado.columns:
            cols_mostrar_bal.append("descripcion_sublinea")
        cols_mostrar_bal.extend([
            "unidades_compradas", "monto_comprado", "unidades_vendidas", "monto_vendido",
            "balance_unidades", "stock_actual"
        ])

        cfg_bal = {
            "codigo_articulo": "Cód. Artículo",
            "codigo_barras": "Código Barras",
            "nombre_producto": "Descripción del Producto",
            "nombre_laboratorio": "Laboratorio",
            "descripcion_linea": "Línea",
            "unidades_compradas": st.column_config.NumberColumn("Uds Compradas", format="%d"),
            "monto_comprado": st.column_config.NumberColumn("Monto Compra ($)", format="$%.2f"),
            "unidades_vendidas": st.column_config.NumberColumn("Uds Vendidas", format="%d"),
            "monto_vendido": st.column_config.NumberColumn("Monto Venta ($)", format="$%.2f"),
            "balance_unidades": st.column_config.NumberColumn("Dif. (Ent - Sal)", format="%d"),
            "stock_actual": st.column_config.NumberColumn("Stock Actual", format="%d")
        }
        if "descripcion_sublinea" in df_balance_mostrado.columns:
            cfg_bal["descripcion_sublinea"] = "Sublínea"

        MivoDataTable(
            df_balance_mostrado[cols_mostrar_bal],
            column_config=cfg_bal
        , key="tbl_16", title="Maestro de inventario valorizado")
    else:
        st.info("Sin registros para generar el balance de compras y ventas de productos.")

    st.divider()

    # --- NUEVO MÓDULO: COMPARADOR DE PRECIOS Y STOCK ENTRE SUCURSALES ---
    st.markdown("#### Comparador de Precios y Stock entre Sucursales")
    st.caption("Auditoría de dispersión de precios, costos, márgenes y disponibilidad física en toda la red de farmacias.")

    if not df_inv.empty:
        # Buscador predictivo optimizado para 40.000 artículos
        col_b_txt, col_b_sel = st.columns([1, 2])
        
        with col_b_txt:
            termino_busqueda = st.text_input(
                "Buscar por Nombre, Código o Barra:",
                value="",
                placeholder="Ej: Atorvastatina, Losartan, 7591001...",
                key="filtro_busqueda_art_comp",
                help="Escribe parte del nombre del medicamento o su código para filtrar el catálogo rápidamente."
            ).strip().lower()

        # Filtrar el universo de artículos según el término escrito
        df_art_unicos = df_inv[["codigo_articulo", "codigo_barras", "nombre_producto", "nombre_laboratorio"]].drop_duplicates()
        
        if termino_busqueda:
            mask_busqueda = (
                df_art_unicos["nombre_producto"].str.lower().str.contains(termino_busqueda, na=False) |
                df_art_unicos["codigo_articulo"].str.lower().str.contains(termino_busqueda, na=False) |
                df_art_unicos["codigo_barras"].str.lower().str.contains(termino_busqueda, na=False) |
                df_art_unicos["nombre_laboratorio"].str.lower().str.contains(termino_busqueda, na=False)
            )
            df_art_filtrados = df_art_unicos[mask_busqueda].sort_values("nombre_producto").head(50)
        else:
            # Mostrar los primeros 50 ordenados para que no colapse la interfaz si no ha escrito nada
            df_art_filtrados = df_art_unicos.sort_values("nombre_producto").head(50)

        with col_b_sel:
            if not df_art_filtrados.empty:
                dict_articulos = {
                    f"{row['nombre_producto']} [{row['codigo_articulo']}] - {row['nombre_laboratorio']}": row["codigo_articulo"] 
                    for _, row in df_art_filtrados.iterrows()
                }
                art_seleccionado_label = st.selectbox(
                    f"Seleccionar Artículo Coincidente ({len(df_art_filtrados)} encontrados):",
                    options=list(dict_articulos.keys()),
                    key="comparador_art_inv"
                )
                cod_art_comparar = dict_articulos[art_seleccionado_label]
            else:
                st.warning("No se encontraron artículos que coincidan con la búsqueda.")
                cod_art_comparar = None

        # Si hay un artículo seleccionado, procesar comparativa
        if cod_art_comparar:
            df_comp_art = df_inv[df_inv["codigo_articulo"] == cod_art_comparar].copy()

            if not df_comp_art.empty:
                p_min = df_comp_art["precio_unitario"].min()
                p_max = df_comp_art["precio_unitario"].max()
                p_avg = df_comp_art["precio_unitario"].mean()
                stock_red = df_comp_art["stock_actual"].sum()
                suc_con_quiebre = len(df_comp_art[df_comp_art["stock_actual"] <= df_comp_art["stock_minimo"]])

                col_cp1, col_cp2, col_cp3, col_cp4, col_cp5 = st.columns(5)
                col_cp1.metric("Precio Mínimo en Red", f"${p_min:,.2f}")
                col_cp2.metric("Precio Máximo en Red", f"${p_max:,.2f}")
                col_cp3.metric("Precio Promedio", f"${p_avg:,.2f}")
                col_cp4.metric("Stock Total en Red", f"{int(stock_red):,} uds")
                col_cp5.metric("Sucursales en Riesgo/Quiebre", f"{suc_con_quiebre} de {len(df_comp_art)}")

                # Gráfica de barras comparativa de Precios por Sucursal
                col_g_comp, col_t_comp = st.columns([3, 2])
                with col_g_comp:
                    fig_comp_p = px.bar(
                        df_comp_art.sort_values("precio_unitario", ascending=False),
                        x="precio_unitario",
                        y="nombre",
                        orientation="h",
                        labels={"precio_unitario": "Precio Venta ($)", "nombre": "Farmacia / Sucursal"},
                        title=f"Comparativa de PVP por Farmacia - {art_seleccionado_label}",
                        color="precio_unitario",
                        color_continuous_scale="Viridis",
                        custom_data=["costo_unitario", "stock_actual"]
                    )
                    fig_comp_p.update_traces(
                        hovertemplate="<b>Farmacia:</b> %{y}<br>" +
                                      "<b>Precio PVP:</b> $%{x:,.2f}<br>" +
                                      "<b>Costo Reposición:</b> $%{customdata[0]:,.2f}<br>" +
                                      "<b>Stock Disponible:</b> %{customdata[1]} uds<extra></extra>"
                    )
                    fig_comp_p.update_layout(yaxis={'categoryorder':'total ascending'})
                    st.plotly_chart(aplicar_estilo_farma(fig_comp_p), width="stretch")

                with col_t_comp:
                    tabla_comparativa = df_comp_art[["nombre", "zona", "costo_unitario", "precio_unitario", "stock_actual", "stock_minimo"]].copy()
                    tabla_comparativa["margen_pct"] = round((tabla_comparativa["precio_unitario"] - tabla_comparativa["costo_unitario"]) / tabla_comparativa["precio_unitario"] * 100, 1)
                    
                    MivoDataTable(
                        tabla_comparativa.rename(columns={"nombre": "Sucursal", "zona": "Zona"}),
                        column_config={
                            "costo_unitario": st.column_config.NumberColumn("Costo", format="$%.2f"),
                            "precio_unitario": st.column_config.NumberColumn("PVP", format="$%.2f"),
                            "margen_pct": st.column_config.NumberColumn("Margen %", format="%.1f%%"),
                            "stock_actual": st.column_config.NumberColumn("Stock", format="%d"),
                            "stock_minimo": st.column_config.NumberColumn("Mín.", format="%d")
                        }
                    , key="tbl_17", title="Desglose por Farmacia")

    st.divider()

    if not df_quiebres.empty:
        vista_inv = df_quiebres[["nombre", "codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea", "nombre_laboratorio", "stock_actual", "stock_minimo", "costo_unitario", "valor_total_inventario", "faltante"]]
        MivoDataTable(
            vista_inv.rename(columns={"nombre": "Sucursal"}),
            column_config={
                "codigo_articulo": "Cód. Artículo",
                "stock_actual": st.column_config.NumberColumn("Stock Actual", format="%d"),
                "stock_minimo": st.column_config.NumberColumn("Stock Mínimo", format="%d"),
                "costo_unitario": st.column_config.NumberColumn("Costo Unit.", format="$%.2f"),
                "valor_total_inventario": st.column_config.NumberColumn("Valor Actual ($)", format="$%.2f"),
                "faltante": st.column_config.NumberColumn("Faltante Sugerido", format="%d")
            }
        , key="tbl_18", title="Reposición Inmediata: Productos Bajo Stock Mínimo")
    else:
        st.success("Todo el inventario está por encima del stock mínimo.")

# =========================================================================
# TAB 4: EQUIPO DE VENTAS
# =========================================================================
elif modulo_activo == "vendedores":
    st.subheader("Desempeño y Productividad por Asesor")

    if not df_vend.empty:
        df_v_agg = df_vend.groupby("nombre_vendedor").agg({
            "total_vendido": "sum",
            "cantidad_operaciones": "sum"
        }).reset_index()
        df_v_agg["ticket_promedio"] = round(df_v_agg["total_vendido"] / df_v_agg["cantidad_operaciones"], 2)
        df_v_agg = df_v_agg.sort_values("total_vendido", ascending=False)

        col_v1, col_v2 = st.columns([3, 2])
        with col_v1:
            fig_v = px.bar(
                df_v_agg,
                x="total_vendido",
                y="nombre_vendedor",
                orientation="h",
                labels={"total_vendido": "Total Vendido ($)", "nombre_vendedor": "Asesor"},
                title="Ranking de Vendedores por Monto",
                color="total_vendido",
                color_continuous_scale=["#BAE6FD", "#0099CD", "#323366"]
            )
            fig_v.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(aplicar_estilo_farma(fig_v), width="stretch")

        with col_v2:
            MivoDataTable(
                df_v_agg,
                column_config={
                    "total_vendido": st.column_config.NumberColumn("Total Vendido", format="$%.2f"),
                    "cantidad_operaciones": st.column_config.NumberColumn("Operaciones", format="%d"),
                    "ticket_promedio": st.column_config.NumberColumn("Ticket Promedio", format="$%.2f")
                }
            , key="tbl_19", title="Desglose de Productividad")
    else:
        st.info("Sin datos de vendedores en este período.")

# =========================================================================
# TAB 5: TESORERÍA & FINANZAS
# =========================================================================
elif modulo_activo == "finanzas":
    st.subheader("Gestión Financiera, Tesorería, Cajas y Bancos")

    tot_bancos = df_bancos["saldo_disponible"].sum() if not df_bancos.empty else 0
    tot_cajas_usd = df_cajas[df_cajas["moneda"] == "USD"]["saldo_efectivo"].sum() if not df_cajas.empty else 0
    tot_cajas_ves = df_cajas[df_cajas["moneda"] == "VES"]["saldo_efectivo"].sum() if not df_cajas.empty else 0

    _fin_s_cob = df_pagos.groupby("fecha")["total_ingresado"].sum().sort_index().tolist() if not df_pagos.empty else []
    _fin_b_bars = df_bancos.groupby("nombre_banco")["saldo_disponible"].sum().tolist() if not df_bancos.empty else []

    col_t1, col_t2, col_t3, col_t4 = st.columns(4, gap="small")
    with col_t1:
        st.markdown(render_kpi_card(
            "Disponibilidad Bancos", f"${tot_bancos:,.2f}", MV["cyan"],
            icono_key="bank", subtexto=f"{df_bancos['nombre_banco'].nunique() if not df_bancos.empty else 0} cuentas registradas", subtexto_color="#0070e0",
            valores_spark=_fin_b_bars, tipo_spark="barras", card_id="fin_ban"
        ), unsafe_allow_html=True)
    with col_t2:
        st.markdown(render_kpi_card(
            "Efectivo Cajas (USD)", f"${tot_cajas_usd:,.2f}", "#16a34a",
            icono_key="cash", subtexto="Disponible en divisas", subtexto_color="#16a34a",
            valores_spark=_fin_s_cob, tipo_spark="linea", card_id="fin_usd"
        ), unsafe_allow_html=True)
    with col_t3:
        st.markdown(render_kpi_card(
            "Efectivo Cajas (VES)", f"Bs. {tot_cajas_ves:,.2f}", "#7e22ce",
            icono_key="coins", subtexto="Disponible en bolívares", subtexto_color="#7e22ce",
            valores_spark=_fin_s_cob, tipo_spark="linea", card_id="fin_ves"
        ), unsafe_allow_html=True)
    with col_t4:
        st.markdown(render_kpi_card(
            "Liquidez Total (USD)", f"${(tot_bancos + tot_cajas_usd):,.2f}", "#0891b2",
            icono_key="trend", subtexto="Bancos + Cajas USD", subtexto_color="#0891b2",
            valores_spark=_fin_b_bars, tipo_spark="barras", card_id="fin_liq"
        ), unsafe_allow_html=True)

    st.divider()

    col_cajas_v, col_bancos_v = st.columns(2)

    with col_cajas_v:
        if not df_cajas.empty:
            df_cajas_agg = df_cajas.groupby(["tipo_caja", "moneda"])["saldo_efectivo"].sum().reset_index()
            MivoDataTable(
                df_cajas_agg,
                column_config={
                    "tipo_caja": "Tipo de Caja",
                    "moneda": "Moneda",
                    "saldo_efectivo": st.column_config.NumberColumn("Saldo Físico en Caja", format="%.2f")
                }
            , key="tbl_20", title="Cajas de Efectivo por Tipo y Moneda")
        else:
            st.info("Sin registros de cajas de efectivo.")

    with col_bancos_v:
        if not df_bancos.empty:
            df_b_agg = df_bancos.groupby(["nombre_banco", "numero_cuenta_oculto"])["saldo_disponible"].sum().reset_index()
            MivoDataTable(
                df_b_agg,
                column_config={
                    "nombre_banco": "Banco",
                    "numero_cuenta_oculto": "Cuenta (Últimos 4)",
                    "saldo_disponible": st.column_config.NumberColumn("Saldo Disponible ($)", format="$%.2f")
                }
            , key="tbl_21", title="Cuentas Bancarias")
        else:
            st.info("Sin cuentas bancarias registradas.")

    st.divider()

    st.markdown("#### Canales de Cobro y Flujo de Ingresos")
    if not df_pagos.empty:
        # Enriquecer con sucursal si está disponible
        df_p_data = df_pagos.copy()
        if "codigo_sucursal" not in df_p_data.columns and "id_sucursal" in df_p_data.columns:
            cols_s_merge = [c for c in ["id_sucursal", "codigo_sucursal", "nombre"] if c in df_sucursales.columns]
            df_p_data = df_p_data.merge(
                df_sucursales[cols_s_merge].rename(columns={"nombre": "nombre_sucursal"}),
                on="id_sucursal",
                how="left"
            )

        df_p_agg = df_p_data.groupby("forma_pago")["total_ingresado"].sum().reset_index()
        tot_general_cobros = df_p_agg["total_ingresado"].sum()
        df_p_agg["participacion"] = (df_p_agg["total_ingresado"] / tot_general_cobros * 100) if tot_general_cobros > 0 else 0
        df_p_agg = df_p_agg.sort_values("total_ingresado", ascending=False)

        col_g_pago, col_t_pago = st.columns([1, 1])

        with col_g_pago:
            fig_p = px.pie(
                df_p_agg, 
                names="forma_pago", 
                values="total_ingresado", 
                hole=0.52, 
                title="Distribución de Métodos de Pago",
                color_discrete_sequence=MV_COLORWAY
            )
            fig_p.update_traces(
                hovertemplate="<b>Canal:</b> %{label}<br><b>Ingreso Total:</b> $%{value:,.2f}<br><b>Participación:</b> %{percent}<extra></extra>"
            )
            st.plotly_chart(aplicar_estilo_farma(fig_p), width="stretch")

        with col_t_pago:
            MivoDataTable(
                df_p_agg,
                column_config={
                    "forma_pago": "Canal de Cobro",
                    "total_ingresado": st.column_config.NumberColumn("Monto Ingresado ($)", format="$%.2f"),
                    "participacion": st.column_config.NumberColumn("% Participación", format="%.2f%%")
                }
            , key="tbl_22", title="Resumen Detallado por Canal de Cobro")

        # Si hay datos de varias sucursales o desglose de fecha, mostrar tabla desglosada
        if "codigo_sucursal" in df_p_data.columns and df_p_data["id_sucursal"].nunique() > 1:
            with st.expander("Desglose de Canales de Cobro por Sucursal", expanded=False):
                df_p_suc = df_p_data.groupby(["codigo_sucursal", "nombre_sucursal", "forma_pago"])["total_ingresado"].sum().reset_index()
                df_p_suc = df_p_suc.sort_values(["nombre_sucursal", "total_ingresado"], ascending=[True, False])
                MivoDataTable(
                    df_p_suc,
                    column_config={
                        "codigo_sucursal": "Cód. Sucursal",
                        "nombre_sucursal": "Sucursal / Farmacia",
                        "forma_pago": "Canal de Cobro",
                        "total_ingresado": st.column_config.NumberColumn("Monto Total ($)", format="$%.2f")
                    }
                , key="tbl_23", title="Desglose de canales de cobro por sucursal")
    else:
        st.info("Sin registros de formas de pago.")

    st.divider()

    col_cxc, col_cxp = st.tabs(["Cuentas por cobrar (CxC)", "Cuentas por pagar (CxP)"])
    with col_cxc:
        if not df_cxc.empty:
            df_cxc_agg = df_cxc.groupby(["codigo_cliente", "nombre_cliente", "identificacion", "tipo_cliente"])["saldo_pendiente"].sum().reset_index()
            tot_cxc_monto = df_cxc_agg['saldo_pendiente'].sum()
            st.metric("Cartera Total por Cobrar", f"${tot_cxc_monto:,.2f}")
            MivoDataTable(
                df_cxc_agg.sort_values("saldo_pendiente", ascending=False),
                column_config={
                    "codigo_cliente": "Cód. Cliente",
                    "nombre_cliente": "Cliente / Razón Social",
                    "identificacion": "Identificación (CI/RIF)",
                    "tipo_cliente": "Tipo",
                    "saldo_pendiente": st.column_config.NumberColumn("Saldo Pendiente", format="$%.2f")
                }
            , key="tbl_24", title="Cuentas por Cobrar por Cliente (CxC)")
        else:
            st.info("Sin cuentas por cobrar pendientes.")

    with col_cxp:
        if not df_cxp.empty:
            df_cxp_agg = df_cxp.groupby(["codigo_proveedor", "nombre_proveedor", "rif_proveedor"])["saldo_por_pagar"].sum().reset_index()
            st.metric("Deuda Total a Proveedores", f"${df_cxp_agg['saldo_por_pagar'].sum():,.2f}")
            MivoDataTable(
                df_cxp_agg.sort_values("saldo_por_pagar", ascending=False),
                column_config={
                    "codigo_proveedor": "Cód. Prov.",
                    "nombre_proveedor": "Proveedor / Droguería",
                    "rif_proveedor": "RIF",
                    "saldo_por_pagar": st.column_config.NumberColumn("Saldo por Pagar", format="$%.2f")
                }
            , key="tbl_25", title="Cuentas por Pagar (CxP Proveedores)")
        else:
            st.info("Sin deudas pendientes registradas.")

# =========================================================================
# MÓDULO: MIVO VISION IA — CENTRO DE INTELIGENCIA EMPRESARIAL
# =========================================================================
elif modulo_activo == "sugerencias":
    dias_periodo = max((f_fin - f_ini).days, 1)
    _periodo_lbl = f"{f_ini:%d/%m/%Y} – {f_fin:%d/%m/%Y}"

    # -------------------------------------------------------------
    # 1. MOTOR DE ANÁLISIS DE INVENTARIO (fórmulas intactas)
    # -------------------------------------------------------------
    df_analisis_inv = pd.DataFrame()
    if not df_inv.empty:
        cols_inv_prod = ["codigo_articulo", "codigo_barras", "nombre_producto", "descripcion_linea", "nombre_laboratorio"]
        if "descripcion_sublinea" in df_inv.columns:
            cols_inv_prod.append("descripcion_sublinea")

        df_inv_res = df_inv.groupby(cols_inv_prod).agg(
            stock_actual=("stock_actual", "sum"),
            stock_minimo=("stock_minimo", "sum"),
            costo_unitario=("costo_unitario", "mean"),
            precio_unitario=("precio_unitario", "mean"),
            valor_total_inventario=("valor_total_inventario", "sum")
        ).reset_index()

        if not df_v_prod.empty:
            df_v_uds = df_v_prod.groupby("codigo_articulo").agg(
                unidades_vendidas=("unidades_vendidas", "sum"),
                monto_vendido=("total_venta_monto", "sum")
            ).reset_index()
            df_analisis_inv = df_inv_res.merge(df_v_uds, on="codigo_articulo", how="left")
        else:
            df_analisis_inv = df_inv_res.copy()
            df_analisis_inv["unidades_vendidas"] = 0
            df_analisis_inv["monto_vendido"] = 0.0

        df_analisis_inv["unidades_vendidas"] = df_analisis_inv["unidades_vendidas"].fillna(0)
        df_analisis_inv["monto_vendido"] = df_analisis_inv["monto_vendido"].fillna(0.0)
        df_analisis_inv["venta_diaria_promedio"] = df_analisis_inv["unidades_vendidas"] / dias_periodo
        df_analisis_inv["dias_cobertura"] = df_analisis_inv.apply(
            lambda r: (r["stock_actual"] / r["venta_diaria_promedio"]) if r["venta_diaria_promedio"] > 0 else (999 if r["stock_actual"] > 0 else 0),
            axis=1
        )
        df_analisis_inv["sugerido_compra_30d"] = df_analisis_inv.apply(
            lambda r: max(int(np.ceil((r["venta_diaria_promedio"] * 30) + r["stock_minimo"] - r["stock_actual"])), 0),
            axis=1
        )
        df_analisis_inv["inversion_sugerida"] = df_analisis_inv["sugerido_compra_30d"] * df_analisis_inv["costo_unitario"]

    df_quiebres_inminentes = pd.DataFrame()
    df_sobrestock = pd.DataFrame()
    df_hueso = pd.DataFrame()

    if not df_analisis_inv.empty:
        df_quiebres_inminentes = df_analisis_inv[
            ((df_analisis_inv["stock_actual"] <= df_analisis_inv["stock_minimo"]) | (df_analisis_inv["dias_cobertura"] <= 7)) &
            (df_analisis_inv["unidades_vendidas"] > 0)
        ].sort_values("dias_cobertura", ascending=True)

        df_sobrestock = df_analisis_inv[
            (df_analisis_inv["dias_cobertura"] > 60) &
            (df_analisis_inv["dias_cobertura"] < 999) &
            (df_analisis_inv["stock_actual"] > df_analisis_inv["stock_minimo"] * 2)
        ].sort_values("valor_total_inventario", ascending=False)

        df_hueso = df_analisis_inv[
            (df_analisis_inv["unidades_vendidas"] == 0) &
            (df_analisis_inv["stock_actual"] > 0)
        ].sort_values("valor_total_inventario", ascending=False)

    # -------------------------------------------------------------
    # 2. MOTOR DE ANÁLISIS DE COMPRAS & PROVEEDORES (fórmulas intactas)
    # -------------------------------------------------------------
    df_oportunidad_compras = pd.DataFrame()
    if not df_comp.empty and "id_proveedor" in df_comp.columns:
        df_costos_comp = df_comp.groupby(["codigo_articulo", "nombre_producto", "nombre_proveedor"]).agg(
            costo_promedio=("total_compra_monto", lambda x: (x.sum() / df_comp.loc[x.index, "unidades_compradas"].sum()) if df_comp.loc[x.index, "unidades_compradas"].sum() > 0 else 0),
            unidades_compradas=("unidades_compradas", "sum"),
            inversion_total=("total_compra_monto", "sum")
        ).reset_index()

        prov_count = df_costos_comp.groupby("codigo_articulo")["nombre_proveedor"].nunique()
        articulos_multiproveedor = prov_count[prov_count > 1].index.tolist()

        if articulos_multiproveedor:
            df_multi = df_costos_comp[df_costos_comp["codigo_articulo"].isin(articulos_multiproveedor)]
            filas_oportunidad = []
            for cod_art, g_art in df_multi.groupby("codigo_articulo"):
                g_art_sorted = g_art.sort_values("costo_promedio")
                mejor_fila = g_art_sorted.iloc[0]
                peor_fila = g_art_sorted.iloc[-1]
                c_min = mejor_fila["costo_promedio"]
                c_max = peor_fila["costo_promedio"]
                dif = c_max - c_min
                if dif > 0.05:
                    uds_tot = g_art["unidades_compradas"].sum()
                    ahorro_pct = (dif / c_max * 100) if c_max > 0 else 0
                    ahorro_monto = dif * uds_tot
                    filas_oportunidad.append({
                        "codigo_articulo": cod_art,
                        "nombre_producto": mejor_fila["nombre_producto"],
                        "mejor_proveedor": mejor_fila["nombre_proveedor"],
                        "costo_min": c_min,
                        "proveedor_costoso": peor_fila["nombre_proveedor"],
                        "costo_max": c_max,
                        "diferencia_costo": dif,
                        "ahorro_potencial_pct": ahorro_pct,
                        "unidades_totales": uds_tot,
                        "ahorro_potencial_monto": ahorro_monto
                    })
            if filas_oportunidad:
                df_oportunidad_compras = pd.DataFrame(filas_oportunidad).sort_values("ahorro_potencial_monto", ascending=False)

    # -------------------------------------------------------------
    # 3. MOTOR DE ANÁLISIS DE VENTAS, MIX Y PARETO 80/20 (fórmulas intactas)
    # -------------------------------------------------------------
    tot_ventas_periodo = df_v_dia["total_facturado"].sum() if not df_v_dia.empty else 0.0
    tot_contado_periodo = df_v_dia["ventas_contado"].sum() if "ventas_contado" in df_v_dia and not df_v_dia.empty else 0.0
    tot_credito_periodo = df_v_dia["ventas_credito"].sum() if "ventas_credito" in df_v_dia and not df_v_dia.empty else 0.0
    tot_cashea_periodo = df_v_dia["ventas_cashea"].sum() if "ventas_cashea" in df_v_dia and not df_v_dia.empty else 0.0
    pct_contado_actual = (tot_contado_periodo / tot_ventas_periodo * 100) if tot_ventas_periodo > 0 else 0.0
    pct_credito_actual = (tot_credito_periodo / tot_ventas_periodo * 100) if tot_ventas_periodo > 0 else 0.0
    pct_cashea_actual = (tot_cashea_periodo / tot_ventas_periodo * 100) if tot_ventas_periodo > 0 else 0.0

    df_pareto = pd.DataFrame()
    top_80 = pd.DataFrame()
    pct_catalogo_80 = 0.0
    if not df_v_prod.empty:
        cols_pareto = ["codigo_articulo", "nombre_producto", "nombre_laboratorio", "descripcion_linea"]
        cols_disp = [c for c in cols_pareto if c in df_v_prod.columns]
        df_pareto = df_v_prod.groupby(cols_disp).agg(
            total_venta=("total_venta_monto", "sum"),
            unidades=("unidades_vendidas", "sum")
        ).reset_index().sort_values("total_venta", ascending=False)
        tot_ventas_p = df_pareto["total_venta"].sum()
        df_pareto["pct_individual"] = (df_pareto["total_venta"] / tot_ventas_p * 100) if tot_ventas_p > 0 else 0.0
        df_pareto["pct_acumulado"] = (df_pareto["total_venta"].cumsum() / tot_ventas_p * 100) if tot_ventas_p > 0 else 0.0
        df_pareto["precio_promedio"] = round(df_pareto["total_venta"] / df_pareto["unidades"], 2)
        top_80 = df_pareto[df_pareto["pct_acumulado"] <= 85].copy()
        if top_80.empty and not df_pareto.empty:
            top_80 = df_pareto.head(min(5, len(df_pareto))).copy()
        pct_catalogo_80 = (len(top_80) / len(df_pareto) * 100) if len(df_pareto) > 0 else 0.0

    cap_sobrestock = df_sobrestock["valor_total_inventario"].sum() if not df_sobrestock.empty else 0.0
    cap_hueso_tot = df_hueso["valor_total_inventario"].sum() if not df_hueso.empty else 0.0
    inv_total_reorden = df_quiebres_inminentes["inversion_sugerida"].sum() if not df_quiebres_inminentes.empty else 0.0
    ahorro_total_estimado = df_oportunidad_compras["ahorro_potencial_monto"].sum() if not df_oportunidad_compras.empty else 0.0

    # Helper visual estandarizado para tarjetas de insight IA
    _IA_TONOS = {
        "verde":   (MV["green_text"], "#ecfdf3", "#c7ecd7"),
        "cyan":    (MV["cyan"],       "#e6f5fb", "#bae6fd"),
        "ambar":   (MV["amber"],      "#fff7ed", "#fed7aa"),
        "rojo":    (MV["red"],        "#fef2f2", "#fecaca"),
        "purpura": (MV["purple"],     "#f3e8f5", "#e4cbe8"),
    }

    def _render_ia_insight(titulo, mensaje, tono="purpura", icono="sparkles", modulo="", prioridad="", periodo=_periodo_lbl):
        fg, bg, bdr = _IA_TONOS.get(tono, _IA_TONOS["purpura"])
        tags = []
        if prioridad:
            tags.append(f'<span class="mv-ia-tag" style="background:{bg};color:{fg};border:1px solid {bdr};">{prioridad}</span>')
        if modulo:
            tags.append(f'<span class="mv-ia-tag mv-ia-tag-mod">{modulo}</span>')
        if periodo:
            tags.append(f'<span class="mv-ia-tag mv-ia-tag-date">{periodo}</span>')
        st.markdown(
            f'<div class="mv-ia-insight" style="border-left-color:{fg};">'
            f'<div class="mv-ia-insight-top">'
            f'<div class="mv-ia-insight-left">'
            f'<div class="mv-ia-insight-ico" style="background:{bg};">{icono_lucide(icono, fg, 18)}</div>'
            f'<div class="mv-ia-insight-title">{titulo}</div>'
            f'</div>'
            f'<div class="mv-ia-insight-meta">{"".join(tags)}</div>'
            f'</div>'
            f'<div class="mv-ia-insight-body">{mensaje}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # Conteos reales para las 4 categorías
    n_alertas_activas = (1 if not df_quiebres_inminentes.empty else 0) + (1 if not df_hueso.empty else 0) + (1 if not df_sobrestock.empty else 0) + (1 if pct_credito_actual > 40 else 0)
    n_oportunidades = len(df_oportunidad_compras) + (1 if (pct_credito_actual < 10 and pct_cashea_actual < 5 and tot_ventas_periodo > 0) or (pct_cashea_actual > 25) else 0)
    n_recs = (1 if not df_quiebres_inminentes.empty else 0) + (1 if not df_hueso.empty else 0) + (1 if not df_oportunidad_compras.empty else 0) + (1 if not top_80.empty else 0) + (1 if tot_ventas_periodo > 0 else 0)

    # -------------------------------------------------------------
    # TARJETAS DE LAS 4 CATEGORÍAS (Concepto MIVO Vision IA)
    # -------------------------------------------------------------
    _c_cat1, _c_cat2 = st.columns(2, gap="small")
    with _c_cat1:
        st.markdown(
            f'<div class="mv-ia-cat-card">'
            f'<div class="mv-ia-cat-head">'
            f'<div class="mv-ia-cat-ico" style="background:#f3e8f5;">{icono_lucide("activity", MV["purple"], 22)}</div>'
            f'<span class="mv-ia-cat-metric" style="background:#f3e8f5;color:{MV["purple"]};">{len(df_pareto):,} SKU analizados</span>'
            f'</div>'
            f'<div><div class="mv-ia-cat-title">Diagnóstico empresarial</div>'
            f'<div class="mv-ia-cat-desc">Comprende el comportamiento de tu negocio: mix comercial, concentración Pareto 80/20 y distribución de compras.</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with _c_cat2:
        st.markdown(
            f'<div class="mv-ia-cat-card">'
            f'<div class="mv-ia-cat-head">'
            f'<div class="mv-ia-cat-ico" style="background:#e6f5fb;">{icono_lucide("trending_up", MV["cyan"], 22)}</div>'
            f'<span class="mv-ia-cat-metric" style="background:#e6f5fb;color:{MV["cyan"]};">{n_oportunidades:,} {"hallazgo" if n_oportunidades == 1 else "hallazgos"} · ${ahorro_total_estimado:,.0f}</span>'
            f'</div>'
            f'<div><div class="mv-ia-cat-title">Oportunidades</div>'
            f'<div class="mv-ia-cat-desc">Identifica posibilidades de crecimiento y ahorro por arbitraje entre proveedores y modalidades de pago.</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    _c_cat3, _c_cat4 = st.columns(2, gap="small")
    with _c_cat3:
        _al_col = MV["red"] if not df_quiebres_inminentes.empty else (MV["amber"] if n_alertas_activas > 0 else MV["green_text"])
        _al_bg = "#fef2f2" if not df_quiebres_inminentes.empty else ("#fff7ed" if n_alertas_activas > 0 else "#ecfdf3")
        st.markdown(
            f'<div class="mv-ia-cat-card">'
            f'<div class="mv-ia-cat-head">'
            f'<div class="mv-ia-cat-ico" style="background:{_al_bg};">{icono_lucide("shield_alert", _al_col, 22)}</div>'
            f'<span class="mv-ia-cat-metric" style="background:{_al_bg};color:{_al_col};">{len(df_quiebres_inminentes):,} {"crítico" if len(df_quiebres_inminentes) == 1 else "críticos"} · {n_alertas_activas} {"foco" if n_alertas_activas == 1 else "focos"}</span>'
            f'</div>'
            f'<div><div class="mv-ia-cat-title">Alertas inteligentes</div>'
            f'<div class="mv-ia-cat-desc">Detecta situaciones que requieren atención: quiebres inminentes (&lt;7 d), sobrestock (&gt;60 d) y capital inmovilizado.</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with _c_cat4:
        st.markdown(
            f'<div class="mv-ia-cat-card">'
            f'<div class="mv-ia-cat-head">'
            f'<div class="mv-ia-cat-ico" style="background:#ecfdf3;">{icono_lucide("lightbulb", MV["green_text"], 22)}</div>'
            f'<span class="mv-ia-cat-metric" style="background:#ecfdf3;color:{MV["green_text"]};">{n_recs} {"acción sugerida" if n_recs == 1 else "acciones sugeridas"}</span>'
            f'</div>'
            f'<div><div class="mv-ia-cat-title">Recomendaciones</div>'
            f'<div class="mv-ia-cat-desc">Transforma el análisis en decisiones concretas de reposición, negociación con droguerías y blindaje comercial.</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # -------------------------------------------------------------
    # NAVEGACIÓN POR LAS 4 CATEGORÍAS DE MIVO VISION IA
    # -------------------------------------------------------------
    with st.container(key="mv_ia_section"):
        tab_ia_diag, tab_ia_opp, tab_ia_alrt, tab_ia_rec = st.tabs([
            "Diagnóstico empresarial",
            f"Oportunidades ({n_oportunidades})",
            f"Alertas inteligentes ({n_alertas_activas})",
            f"Recomendaciones ({n_recs})",
        ])

        # =========================================================
        # CATEGORÍA 1: DIAGNÓSTICO EMPRESARIAL
        # =========================================================
        with tab_ia_diag:
            kpi1, kpi2, kpi3, kpi4 = st.columns(4, gap="small")
            with kpi1:
                st.markdown(render_kpi_card(
                    "Riesgo de quiebre", f"{len(df_quiebres_inminentes):,}", MV["red"],
                    icono_key="alert", subtexto="Cobertura < 7 días o mínimo", subtexto_color=MV["red"],
                    valores_spark=None, tipo_spark="barras", card_id="sug_qbr"
                ), unsafe_allow_html=True)
            with kpi2:
                st.markdown(render_kpi_card(
                    "Capital sobrestock", f"${cap_sobrestock:,.2f}", MV["amber"],
                    icono_key="box", subtexto=f"{len(df_sobrestock):,} productos (>60 d)", subtexto_color=MV["amber"],
                    valores_spark=None, tipo_spark="barras", card_id="sug_sob"
                ), unsafe_allow_html=True)
            with kpi3:
                st.markdown(render_kpi_card(
                    "Capital inmovilizado", f"${cap_hueso_tot:,.2f}", MV["purple"],
                    icono_key="coins", subtexto=f"{len(df_hueso):,} productos sin venta", subtexto_color=MV["purple"],
                    valores_spark=None, tipo_spark="barras", card_id="sug_hue"
                ), unsafe_allow_html=True)
            with kpi4:
                st.markdown(render_kpi_card(
                    "Oportunidades compra", f"{len(df_oportunidad_compras):,}", MV["green"],
                    icono_key="bulb", subtexto=f"Ahorro est. ${ahorro_total_estimado:,.0f}", subtexto_color=MV["green_text"],
                    valores_spark=None, tipo_spark="barras", card_id="sug_opp"
                ), unsafe_allow_html=True)

            st.write("")
            col_d1, col_d2 = st.columns([1.15, 1], gap="medium")
            with col_d1:
                if pct_credito_actual > 40:
                    _mix_tono, _mix_prio = "ambar", "Advertencia"
                    _mix_nota = f"El crédito tradicional alcanza <b>{pct_credito_actual:.1f}%</b> de la venta; conviene revisar plazos de cobranza."
                elif pct_cashea_actual > 25:
                    _mix_tono, _mix_prio = "cyan", "Informativo"
                    _mix_nota = f"Cashea representa <b>{pct_cashea_actual:.1f}%</b> de la facturación, impulsando la rotación de ticket alto."
                elif pct_credito_actual < 10 and pct_cashea_actual < 5 and tot_ventas_periodo > 0:
                    _mix_tono, _mix_prio = "cyan", "Oportunidad"
                    _mix_nota = f"Crédito ({pct_credito_actual:.1f}%) y Cashea ({pct_cashea_actual:.1f}%) bajos; existe margen para convenios comerciales."
                else:
                    _mix_tono, _mix_prio = "verde", "Favorable"
                    _mix_nota = "Distribución equilibrada y saludable entre Contado, Crédito y Cashea."

                _render_ia_insight(
                    "Composición de facturación por modalidad de cobro",
                    f"Facturación total: <b>${tot_ventas_periodo:,.2f}</b> · "
                    f"Contado: <b>${tot_contado_periodo:,.2f}</b> ({pct_contado_actual:.1f}%) · "
                    f"Crédito: <b>${tot_credito_periodo:,.2f}</b> ({pct_credito_actual:.1f}%) · "
                    f"Cashea: <b>${tot_cashea_periodo:,.2f}</b> ({pct_cashea_actual:.1f}%).<br>{_mix_nota}",
                    tono=_mix_tono, icono="activity", modulo="Ventas · Finanzas", prioridad=_mix_prio,
                )

                if not df_pareto.empty:
                    _render_ia_insight(
                        "Concentración comercial Pareto 80/20 (Clase A)",
                        f"De <b>{len(df_pareto):,}</b> artículos activos con venta, <b>{len(top_80):,}</b> productos "
                        f"(<b>{pct_catalogo_80:.1f}%</b> del catálogo) concentran la mayor tracción de la facturación del período.",
                        tono="purpura", icono="activity", modulo="Ventas", prioridad="Análisis IA",
                    )

            with col_d2:
                if not df_comp.empty and "descripcion_linea" in df_comp.columns:
                    df_linea_comp = df_comp.groupby("descripcion_linea").agg(
                        inversion=("total_compra_monto", "sum"),
                        unidades=("unidades_compradas", "sum")
                    ).reset_index().sort_values("inversion", ascending=False)

                    fig_bar_cmp = px.bar(
                        df_linea_comp,
                        x="inversion",
                        y="descripcion_linea",
                        orientation="h",
                        labels={"inversion": "Inversión ($)", "descripcion_linea": "Línea"},
                        title="Concentración de compras por línea",
                        color="inversion",
                        color_continuous_scale=["#BAE6FD", MV["cyan"], MV["navy"]],
                    )
                    fig_bar_cmp.update_layout(
                        yaxis={"categoryorder": "total ascending"},
                        xaxis=dict(tickprefix="$", tickformat=",.0f"),
                        height=max(280, len(df_linea_comp) * 34 + 90),
                        margin=dict(l=20, r=24, t=44, b=32),
                    )
                    st.plotly_chart(aplicar_estilo_farma(fig_bar_cmp), width="stretch")
                else:
                    st.info("Sin registros de compras por línea en el período.")

            if not top_80.empty:
                MivoDataTable(
                    top_80[[
                        "codigo_articulo", "nombre_producto", "nombre_laboratorio",
                        "unidades", "total_venta", "pct_individual", "pct_acumulado"
                    ]],
                    column_config={
                        "codigo_articulo": "Código",
                        "nombre_producto": "Producto Estrella (Tracción)",
                        "nombre_laboratorio": "Laboratorio",
                        "unidades": st.column_config.NumberColumn("Uds Vendidas", format="%d"),
                        "total_venta": st.column_config.NumberColumn("Facturación ($)", format="$%.2f"),
                        "pct_individual": st.column_config.NumberColumn("% Venta", format="%.2f%%"),
                        "pct_acumulado": st.column_config.NumberColumn("% Acumulado", format="%.1f%%")
                    },
                    key="tbl_29",
                    title="Productos estrella Pareto 80/20 (Clase A)",
                )
            else:
                st.info("Sin registros de venta para calcular Pareto.")

        # =========================================================
        # CATEGORÍA 2: OPORTUNIDADES
        # =========================================================
        with tab_ia_opp:
            if not df_oportunidad_compras.empty:
                _render_ia_insight(
                    f"Arbitraje de costos entre proveedores ({len(df_oportunidad_compras):,} artículos)",
                    f"Se detectaron diferencias de costo unitario superiores a $0.05 en artículos adquiridos a múltiples droguerías. "
                    f"Centralizar pedidos en la tarifa más competitiva representa un ahorro potencial estimado de <b>${ahorro_total_estimado:,.2f}</b>.",
                    tono="cyan", icono="trending_up", modulo="Compras", prioridad="Oportunidad",
                )
                MivoDataTable(
                    df_oportunidad_compras[[
                        "codigo_articulo", "nombre_producto",
                        "mejor_proveedor", "costo_min",
                        "proveedor_costoso", "costo_max",
                        "ahorro_potencial_pct", "ahorro_potencial_monto"
                    ]],
                    column_config={
                        "codigo_articulo": "Cód.",
                        "nombre_producto": "Descripción del Producto",
                        "mejor_proveedor": "Mejor Proveedor",
                        "costo_min": st.column_config.NumberColumn("Mejor Costo ($)", format="$%.2f"),
                        "proveedor_costoso": "Prov. Más Costoso",
                        "costo_max": st.column_config.NumberColumn("Costo Mayor ($)", format="$%.2f"),
                        "ahorro_potencial_pct": st.column_config.NumberColumn("Ahorro %", format="%.1f%%"),
                        "ahorro_potencial_monto": st.column_config.NumberColumn("Ahorro Estimado ($)", format="$%.2f")
                    },
                    key="tbl_28",
                    title="Comparativa de precios entre proveedores",
                )
            else:
                _render_ia_insight(
                    "Estabilidad de costos de adquisición",
                    "Los costos de adquisición se encuentran estables o los artículos del período fueron comprados a un único proveedor.",
                    tono="verde", icono="trending_up", modulo="Compras", prioridad="Favorable",
                )

            if pct_cashea_actual > 25:
                _render_ia_insight(
                    "Tracción destacada en modalidad Cashea",
                    f"La modalidad Cashea aporta el <b>{pct_cashea_actual:.1f}%</b> (${tot_cashea_periodo:,.2f}) de la facturación, "
                    f"consolidándose como catalizador de rotación en artículos de mayor valor.",
                    tono="cyan", icono="trending_up", modulo="Ventas", prioridad="Oportunidad",
                )
            elif pct_credito_actual < 10 and pct_cashea_actual < 5 and tot_ventas_periodo > 0:
                _render_ia_insight(
                    "Margen de crecimiento en facilidades de pago",
                    f"El crédito tradicional (<b>{pct_credito_actual:.1f}%</b>) y Cashea (<b>{pct_cashea_actual:.1f}%</b>) tienen baja participación. "
                    f"Existe espacio para activar convenios o financiamiento que impulsen el ticket promedio.",
                    tono="cyan", icono="trending_up", modulo="Ventas", prioridad="Oportunidad",
                )

        # =========================================================
        # CATEGORÍA 3: ALERTAS INTELIGENTES
        # =========================================================
        with tab_ia_alrt:
            if not df_quiebres_inminentes.empty:
                _render_ia_insight(
                    f"Quiebres inminentes y cobertura crítica ({len(df_quiebres_inminentes):,} artículos)",
                    f"Artículos con demanda activa cuya existencia cubre menos de 7 días o se encuentra en stock mínimo. "
                    f"Inversión estimada para reposición a 30 días: <b>${inv_total_reorden:,.2f}</b>.",
                    tono="rojo", icono="shield_alert", modulo="Inventario", prioridad="Crítica",
                )
                MivoDataTable(
                    df_quiebres_inminentes[[
                        "codigo_articulo", "nombre_producto", "nombre_laboratorio",
                        "stock_actual", "venta_diaria_promedio", "dias_cobertura", "sugerido_compra_30d", "inversion_sugerida"
                    ]],
                    column_config={
                        "codigo_articulo": "Código",
                        "nombre_producto": "Producto",
                        "nombre_laboratorio": "Laboratorio",
                        "stock_actual": st.column_config.NumberColumn("Stock Hoy", format="%d"),
                        "venta_diaria_promedio": st.column_config.NumberColumn("Venta/Día", format="%.1f"),
                        "dias_cobertura": st.column_config.NumberColumn("Días Rest.", format="%.1f d"),
                        "sugerido_compra_30d": st.column_config.NumberColumn("Pedir (30d)", format="%d uds"),
                        "inversion_sugerida": st.column_config.NumberColumn("Inversión Est. ($)", format="$%.2f")
                    },
                    key="tbl_26",
                    title="Quiebres inminentes de stock",
                )
            else:
                _render_ia_insight(
                    "Sin quiebres críticos de inventario",
                    "No se detectan artículos con demanda activa por debajo del stock mínimo o con cobertura menor a 7 días.",
                    tono="verde", icono="shield_alert", modulo="Inventario", prioridad="Favorable",
                )

            if not df_hueso.empty:
                _render_ia_insight(
                    f"Inventario inmovilizado sin rotación ({len(df_hueso):,} artículos)",
                    f"Existen <b>${cap_hueso_tot:,.2f}</b> en capital retenido en productos con existencia física y cero ventas durante el período.",
                    tono="ambar", icono="shield_alert", modulo="Inventario", prioridad="Advertencia",
                )
                MivoDataTable(
                    df_hueso[[
                        "codigo_articulo", "nombre_producto", "nombre_laboratorio",
                        "stock_actual", "costo_unitario", "valor_total_inventario"
                    ]],
                    column_config={
                        "codigo_articulo": "Código",
                        "nombre_producto": "Producto",
                        "nombre_laboratorio": "Laboratorio",
                        "stock_actual": st.column_config.NumberColumn("Stock Físico", format="%d"),
                        "costo_unitario": st.column_config.NumberColumn("Costo Prom.", format="$%.2f"),
                        "valor_total_inventario": st.column_config.NumberColumn("Capital Atrapado ($)", format="$%.2f")
                    },
                    key="tbl_27",
                    title="Inventario inmovilizado (capital atrapado)",
                )
            else:
                _render_ia_insight(
                    "Rotación activa de inventario",
                    "Todo el inventario con existencias físicas registró rotación durante el período analizado.",
                    tono="verde", icono="shield_alert", modulo="Inventario", prioridad="Favorable",
                )

            if not df_sobrestock.empty:
                _render_ia_insight(
                    f"Sobrestock detectado con cobertura superior a 60 días ({len(df_sobrestock):,} artículos)",
                    f"Se identificaron <b>${cap_sobrestock:,.2f}</b> en productos cuya existencia supera el doble del mínimo y cubre más de 60 días de venta.",
                    tono="ambar", icono="shield_alert", modulo="Inventario", prioridad="Advertencia",
                )
                MivoDataTable(
                    df_sobrestock[[
                        "codigo_articulo", "nombre_producto", "nombre_laboratorio",
                        "stock_actual", "dias_cobertura", "valor_total_inventario"
                    ]],
                    column_config={
                        "codigo_articulo": "Código",
                        "nombre_producto": "Producto",
                        "nombre_laboratorio": "Laboratorio",
                        "stock_actual": st.column_config.NumberColumn("Stock Actual", format="%d"),
                        "dias_cobertura": st.column_config.NumberColumn("Días Cobertura", format="%.0f d"),
                        "valor_total_inventario": st.column_config.NumberColumn("Capital Sobrestock ($)", format="$%.2f")
                    },
                    key="tbl_30",
                    title="Productos en sobrestock (>60 días)",
                )

            if pct_credito_actual > 40:
                _render_ia_insight(
                    "Exposición elevada en ventas a crédito tradicional",
                    f"El crédito tradicional representa <b>{pct_credito_actual:.1f}%</b> (${tot_credito_periodo:,.2f}) de la facturación total. "
                    f"Monitoree los plazos de cobranza en el módulo Finanzas para proteger el flujo de caja.",
                    tono="ambar", icono="shield_alert", modulo="Ventas · Finanzas", prioridad="Advertencia",
                )

        # =========================================================
        # CATEGORÍA 4: RECOMENDACIONES
        # =========================================================
        with tab_ia_rec:
            if not df_quiebres_inminentes.empty:
                _render_ia_insight(
                    "Emitir órdenes de reposición prioritaria (cobertura 30 días)",
                    f"Se recomienda generar órdenes de compra por un estimado de <b>${inv_total_reorden:,.2f}</b> para reponer "
                    f"<b>{len(df_quiebres_inminentes):,}</b> artículos críticos y blindar la operación de los próximos 30 días.",
                    tono="purpura", icono="lightbulb", modulo="Inventario · Compras", prioridad="Alta",
                )

            if not df_hueso.empty:
                _render_ia_insight(
                    "Activar plan de liberación de capital inmovilizado",
                    f"Existen <b>${cap_hueso_tot:,.2f}</b> retenidos en <b>{len(df_hueso):,}</b> productos sin rotación. "
                    f"Se aconseja implementar combos comerciales, descuentos dirigidos o evaluar devoluciones con proveedores.",
                    tono="purpura", icono="lightbulb", modulo="Inventario", prioridad="Media",
                )

            if not df_oportunidad_compras.empty:
                _render_ia_insight(
                    "Centralizar pedidos en proveedores con menor costo unitario",
                    f"Consolidar las reposiciones de <b>{len(df_oportunidad_compras):,}</b> artículos multiproveedor en la mejor tarifa "
                    f"detectada podría generar un ahorro estimado de <b>${ahorro_total_estimado:,.2f}</b>.",
                    tono="purpura", icono="lightbulb", modulo="Compras", prioridad="Oportunidad",
                )

            if not top_80.empty:
                _render_ia_insight(
                    "Blindar stock de seguridad en productos estrella (Pareto 80/20)",
                    f"Asegurar disponibilidad permanente y acuerdos comerciales preferentes en los <b>{len(top_80):,}</b> productos Clase A "
                    f"(<b>{pct_catalogo_80:.1f}%</b> del catálogo activo) que sostienen la mayor parte de la facturación.",
                    tono="purpura", icono="lightbulb", modulo="Ventas", prioridad="Estratégica",
                )

            if tot_ventas_periodo > 0:
                if pct_credito_actual > 40:
                    _rec_mix = f"Revisar límites y plazos de cobranza del crédito tradicional ({pct_credito_actual:.1f}% de las ventas) para preservar liquidez."
                    _rec_tono, _rec_pr = "ambar", "Atención"
                elif pct_credito_actual < 10 and pct_cashea_actual < 5:
                    _rec_mix = f"Evaluar convenios y planes de financiamiento (crédito {pct_credito_actual:.1f}% y Cashea {pct_cashea_actual:.1f}%) para elevar el ticket promedio."
                    _rec_tono, _rec_pr = "cyan", "Crecimiento"
                else:
                    _rec_mix = f"Mantener la política comercial actual: el mix Contado ({pct_contado_actual:.1f}%), Crédito ({pct_credito_actual:.1f}%) y Cashea ({pct_cashea_actual:.1f}%) es equilibrado."
                    _rec_tono, _rec_pr = "verde", "Favorable"
                _render_ia_insight(
                    "Gestión del mix de modalidades de cobro",
                    _rec_mix,
                    tono=_rec_tono, icono="lightbulb", modulo="Ventas · Finanzas", prioridad=_rec_pr,
                )

            with st.expander("Alcance actual del motor analítico MIVO Vision IA", expanded=False, icon=":material/info:"):
                st.markdown(
                    "- **Capacidades activas (datos reales filtrados):** cobertura de inventario y punto de reorden a 30 días, detección de quiebres (<7 d), sobrestock (>60 d), inventario inmovilizado, arbitraje de precios entre proveedores, análisis de mix de cobro y clasificación Pareto 80/20.\n"
                    "- **Capacidades no disponibles aún en el motor actual (pendientes de desarrollo futuro):** pronósticos predictivos de demanda por series temporales, alertas automáticas de morosidad/anomalías en CxC y CxP, y consultas en lenguaje natural asistidas por LLM."
                )


# =========================================================================
# MÓDULO: CONFIGURACIÓN TECNOLÓGICA (Fuente de datos y parámetros seguros)
# =========================================================================
elif modulo_activo == "configuracion":
    st.info(
        "La aplicación no dispone aún de autenticación de usuarios ni control de roles. "
        "Esta sección concentra las opciones técnicas fuera del panel de navegación y no expone credenciales. "
        "Para restringir su acceso únicamente al perfil tecnológico/administrador, se requiere autorizar un mecanismo de inicio de sesión.",
        title="Control de acceso pendiente",
        icon=":material/lock_open:",
    )

    def _cambiar_fuente():
        val = st.session_state.get("_widget_fuente_datos")
        if val in OPCIONES_FUENTE:
            st.session_state["modo_datos"] = val
        else:
            st.session_state["_widget_fuente_datos"] = st.session_state["modo_datos"]

    c_cfg1, c_cfg2 = st.columns([1.1, 1], gap="medium")
    with c_cfg1:
        with st.container(border=True):
            st.markdown("#### Fuente de datos")
            st.caption("Seleccione el origen de la información que alimenta todos los módulos de MIVO Vision.")
            st.segmented_control(
                "Origen de datos",
                options=OPCIONES_FUENTE,
                default=modo_datos_solicitado,
                key="_widget_fuente_datos",
                on_change=_cambiar_fuente,
                label_visibility="collapsed",
                width="stretch",
            )
            st.write("")
            if modo_datos_solicitado == "Conexión MySQL en Vivo":
                st.caption("Consulta en tiempo real la base de datos configurada en `.streamlit/secrets.toml`.")
            else:
                st.caption("Utiliza el generador interno de datos de prueba para demostración o verificación sin conexión.")

            st.write("")
            c_act1, c_act2 = st.columns(2, gap="small")
            with c_act1:
                if st.button("Limpiar caché de datos", key="cfg_clear_cache", icon=":material/refresh:", width="stretch"):
                    st.cache_data.clear()
                    st.toast("Caché de datos limpiada.", icon=":material/check_circle:")
                    st.rerun()
            with c_act2:
                if st.button("Reiniciar pool MySQL", key="cfg_reset_pool", icon=":material/database:", width="stretch"):
                    try:
                        eng = get_db_engine()
                        if eng is not None:
                            eng.dispose()
                    except Exception:
                        pass
                    st.cache_resource.clear()
                    st.toast("Pool de conexiones reiniciado.", icon=":material/check_circle:")
                    st.rerun()

    with c_cfg2:
        with st.container(border=True):
            st.markdown("#### Estado y parámetros de conexión")
            if modo_datos_solicitado == "Conexión MySQL en Vivo" and error_conexion_mysql is None:
                st.success("Conectado a MySQL en vivo.", icon=":material/check_circle:")
            elif modo_datos_solicitado == "Conexión MySQL en Vivo":
                st.error("Sin conexión con MySQL. Se muestran datos de prueba como respaldo.", icon=":material/database_off:")
                with st.expander("Detalle técnico del error"):
                    st.code(error_conexion_mysql)
            else:
                st.warning("Modo simulación activo.", icon=":material/science:")

            _sec_ok = False
            try:
                _sec_ok = ("mysql" in st.secrets)
            except Exception:
                _sec_ok = False

            st.markdown(
                f'<div class="mv-cfg-kv"><span class="mv-cfg-k">Credenciales (.streamlit/secrets.toml)</span>'
                f'<span class="mv-cfg-v">{"Configurado (oculto)" if _sec_ok else "No detectado"}</span></div>'
                f'<div class="mv-cfg-kv"><span class="mv-cfg-k">Verificación previa (pool_pre_ping)</span><span class="mv-cfg-v">Activo</span></div>'
                f'<div class="mv-cfg-kv"><span class="mv-cfg-k">Reciclaje de conexiones (pool_recycle)</span><span class="mv-cfg-v">240 s</span></div>'
                f'<div class="mv-cfg-kv"><span class="mv-cfg-k">Tamaño de pool / overflow</span><span class="mv-cfg-v">5 / 5</span></div>'
                f'<div class="mv-cfg-kv"><span class="mv-cfg-k">Timeouts (conexión / lectura)</span><span class="mv-cfg-v">15 s / 120 s</span></div>',
                unsafe_allow_html=True,
            )
