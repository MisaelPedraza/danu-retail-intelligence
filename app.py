import glob
import os
from pathlib import Path

import altair as alt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="DanuStore · Dashboard", page_icon="🛍️", layout="wide",
                   initial_sidebar_state="expanded")

# ============================================================================
# SISTEMA VISUAL DANUSTORE (compartido por ambos dashboards)
# ============================================================================
# Marca
NAVY, NAVY_2 = "#1B2A4A", "#23406E"
# Paleta de datos (validada para daltonismo)
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
MAGENTA, GREEN, VIOLET, RED = "#e87ba4", "#008300", "#6250d6", "#e34948"
SLATE = "#64748B"
CATEGORICAL = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]
SEQ_BLUES = ["#cde2fb", "#86b6ef", "#2a78d6", "#104281"]
# Texto y superficies
INK, INK_2, INK_3 = "#1B2433", "#3A4458", "#5A6478"
GRID, BORDER, BG = "#E9ECF2", "#E3E7EF", "#F3F5F9"
STATUS = {"good": "#0ca30c", "warning": "#fab219", "critical": "#d03b3b"}
FONT = "Inter, system-ui, sans-serif"
MARGEN_EJE_Y = 0.10   # margen del eje Y en la tendencia mensual (10% del rango de los datos)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Inter', system-ui, sans-serif; }
.stApp { background: #F3F5F9; }
#MainMenu, footer, [data-testid="stDecoration"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeaderActionElements"], .sec-head h2 a { display: none !important; }
.block-container { padding-top: 3.2rem; padding-bottom: 2rem; max-width: 1480px; }

/* ---------- Banner de marca ---------- */
.brand {
  position: relative; overflow: hidden; border-radius: 18px; padding: 20px 26px; margin-bottom: 14px;
  background:
    radial-gradient(circle at 92% -20%, rgba(255,255,255,.18) 0 120px, transparent 121px),
    radial-gradient(circle at 78% 130%, rgba(42,120,214,.55) 0 140px, transparent 141px),
    linear-gradient(120deg, #1B2A4A 0%, #23406E 55%, #2a78d6 100%);
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  box-shadow: 0 8px 24px rgba(27,42,74,.18);
}
.brand-left { display: flex; align-items: center; gap: 14px; }
.logo { width: 46px; height: 46px; border-radius: 13px; background: #fff; color: #1B2A4A;
        display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1.35rem;
        box-shadow: 0 2px 6px rgba(0,0,0,.15); }
.logo span { color: #2a78d6; }
.brand-name { color: #fff; font-size: 1.6rem; font-weight: 800; letter-spacing: -.01em; line-height: 1.25; }
.brand-sub { color: #C9D7EE; font-size: .88rem; margin-top: 1px; }
.brand-right { text-align: right; color: #C9D7EE; font-size: .78rem; line-height: 1.5; }
.brand-right b { color: #fff; font-weight: 600; }

/* ---------- Encabezado de sección ---------- */
.sec-head { margin: 6px 0 4px; }
.sec-head .eyebrow { font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #2a78d6; }
.sec-head h2 { font-size: 1.45rem; font-weight: 800; color: #1B2433; margin: 2px 0 0; padding: 0; line-height: 1.3; }
.sec-head p { color: #5A6478; margin: 3px 0 0; font-size: .9rem; }
.hchip { display: inline-block; background: #fff; border: 1px solid #E3E7EF; border-radius: 999px;
         padding: 4px 11px; margin: 10px 6px 4px 0; font-size: .78rem; color: #3A4458; }
.hchip b { color: #1B2433; font-weight: 700; }
.hchip i { font-style: normal; display: inline-block; width: 8px; height: 8px; border-radius: 50%;
           margin-right: 6px; vertical-align: 1px; }

/* ---------- Tarjetas ---------- */
[class*="st-key-card"] {
  background: #fff; border: 1px solid #E3E7EF !important; border-radius: 16px !important;
  padding: 1rem 1.15rem 1.1rem; box-shadow: 0 1px 3px rgba(27,42,74,.06);
}
/* Tarjetas de una misma fila con la misma altura */
[data-testid="stHorizontalBlock"]:has([class*="st-key-card"]) { align-items: stretch !important; }
[data-testid="stColumn"]:has([class*="st-key-card"]) { align-self: stretch !important; }
[data-testid="stColumn"] div:has([class*="st-key-card"]) { height: 100%; }
[class*="st-key-card"] { height: 100%; display: flex; flex-direction: column; }
/* Los KPIs también ocupan toda la altura de su fila */
[data-testid="stHorizontalBlock"]:has(.kpi) { align-items: stretch !important; }
[data-testid="stColumn"]:has(.kpi) { align-self: stretch !important; }
[data-testid="stColumn"] div:has(.kpi) { height: 100%; }
/* Fila superior de ML alineada con las 3 gráficas de abajo: mismo espacio entre columnas y
   la columna de KPIs mide exactamente lo mismo que G3 */
@media (min-width: 640px) {
  .st-key-fila_top [data-testid="stHorizontalBlock"], .st-key-fila_graf [data-testid="stHorizontalBlock"],
  .st-key-fila_kpi [data-testid="stHorizontalBlock"] { gap: 1.5rem !important; }
  .st-key-fila_graf [data-testid="stColumn"], .st-key-fila_kpi [data-testid="stColumn"] { flex: 1 1 0 !important; width: auto !important; min-width: 0 !important; }
  .st-key-fila_top [data-testid="stColumn"]:first-child {
    flex: 0 0 calc((100% - 3rem) / 3) !important; width: calc((100% - 3rem) / 3) !important;
    max-width: calc((100% - 3rem) / 3) !important; min-width: 0 !important; }
  .st-key-fila_top [data-testid="stColumn"]:last-child { flex: 1 1 0 !important; width: auto !important; min-width: 0 !important; }
}
/* Streamlit resta 1rem bajo cada bloque de markdown; con HTML propio eso recortaba las tarjetas */
[data-testid="stMarkdownContainer"]:has(> div) { margin-bottom: 0 !important; }
/* La gráfica se ancla abajo: los ejes de las gráficas de una fila quedan alineados */
[class*="st-key-card"] div:has(> [class*="st-key-bottom"]), [class*="st-key-bottom"] { margin-top: auto; }
.titulo-g { font-size: 1rem; font-weight: 700; color: #1B2433; margin: 0; }
.sub-g { font-size: .8rem; color: #5A6478; margin: 2px 0 8px; }
.num { display: inline-block; background: linear-gradient(120deg, #1B2A4A, #2a78d6); color: #fff;
       font-size: .68rem; font-weight: 700; border-radius: 6px; padding: 2px 7px; margin-right: 8px;
       vertical-align: 2px; }

/* ---------- KPIs ---------- */
.kpi { position: relative; background: #fff; border: 1px solid #E3E7EF; border-radius: 16px;
       padding: 16px 18px 14px; box-shadow: 0 1px 3px rgba(27,42,74,.06); min-height: 100%; overflow: hidden; }
/* Dos KPIs compactos apilados (fila superior del tablero de ML) */
.kpi-stack { display: flex; flex-direction: column; gap: 14px; height: 100%; }
.kpi-stack .kpi { min-height: 0; flex: 1 1 0; padding: 14px 16px 12px; }
.kpi-stack .kpi .valor { font-size: 1.55rem; margin-top: 6px; }
.kpi::before { content: ""; position: absolute; left: 0; top: 0; right: 0; height: 4px; background: var(--accent); }
.kpi-top { display: flex; align-items: center; gap: 10px; }
.kpi-icon { width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center;
            font-size: 1.05rem; background: color-mix(in srgb, var(--accent) 14%, white); }
.kpi .tag { font-size: .7rem; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; color: #5A6478; }
.kpi .valor { font-size: 1.9rem; font-weight: 800; line-height: 1.2; margin-top: 10px; color: #1B2433; }
.kpi .nota { font-size: .8rem; color: #5A6478; margin-top: 4px; }
.chip { display: inline-block; font-weight: 700; font-size: .74rem; border-radius: 999px; padding: 2px 8px;
        margin-left: 8px; vertical-align: 6px; }
.chip-up { background: #E6F6EC; color: #17603B; }
.chip-down { background: #FBE7E7; color: #9B2C2C; }
.chip-neutral { background: #EEF1F6; color: #3A4458; }

/* ---------- Controles ---------- */
[data-testid="stWidgetLabel"] p { font-weight: 700 !important; font-size: .74rem !important; color: #1B2A4A !important;
                                  text-transform: uppercase; letter-spacing: .05em; }
section[data-testid="stSidebar"] { background: #fff; border-right: 1px solid #E3E7EF; }
section[data-testid="stSidebar"] h3 { font-size: .74rem; text-transform: uppercase; letter-spacing: .08em;
                                      color: #2a78d6; margin-top: .8rem; }
[data-testid="stExpander"] details { background: #fff; border-radius: 14px; border: 1px solid #E3E7EF; }

/* ---------- Meta ---------- */
.status { display: flex; align-items: center; gap: 8px; font-size: .85rem; font-weight: 600;
          padding: 7px 10px; border-radius: 10px; margin-top: 2px; }
.goal-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }
.goal-grid div { background: #F3F5F9; border-radius: 10px; padding: 8px 10px; }
.goal-grid span { display: block; font-size: .72rem; color: #5A6478; }
.goal-grid b { font-size: .95rem; color: #1B2433; }

/* ---------- Campañas y consulta de cliente (ML) ---------- */
.camp { border-radius: 14px; padding: 14px 16px; margin-bottom: 18px; border-left: 5px solid var(--accent); }
.camp .seg { font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--accent); }
.camp .nombre { font-size: 1.1rem; font-weight: 700; color: #1B2433; margin-top: 2px; }
.camp .det { font-size: .86rem; color: #3A4458; margin-top: 2px; }
.ficha { display: grid; grid-template-columns: .8fr 1.5fr 1.2fr; gap: 10px; margin-top: 4px; }
.ficha > div { background: #F3F5F9; border-radius: 12px; padding: 12px 14px; font-size: .86rem; color: #3A4458; }
.ficha .lbl { display: block; font-size: .68rem; font-weight: 700; letter-spacing: .05em; text-transform: uppercase;
              color: #5A6478; margin-bottom: 6px; }
.ficha .lbl:not(:first-child) { margin-top: 10px; }
.ficha b { color: #1B2433; }
.ficha small { display: block; color: #5A6478; font-size: .74rem; margin-top: 4px; }
.vacio { background: #F3F5F9; border: 1px dashed #D5DAE3; border-radius: 12px; padding: 18px; margin-top: 4px;
         color: #5A6478; font-size: .86rem; text-align: center; }
.prod { display: inline-block; background: #fff; border: 1px solid #E3E7EF; border-radius: 8px; padding: 2px 8px;
        margin: 2px 4px 2px 0; font-size: .82rem; color: #1B2433; }
.leyenda { display: flex; gap: 16px; font-size: .82rem; color: #3A4458; margin: 2px 0 4px; }
.leyenda i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
.contacto { display: flex; align-items: center; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
.contacto > span { font-size: .68rem; font-weight: 700; letter-spacing: .05em; text-transform: uppercase;
                   color: #5A6478; margin-right: 4px; }
.contacto .ico { width: 32px; height: 32px; border-radius: 50%; display: inline-flex; align-items: center;
                 justify-content: center; font-size: 1rem; background: color-mix(in srgb, var(--accent) 14%, white);
                 border: 1px solid color-mix(in srgb, var(--accent) 35%, white); cursor: default; }
.tcamp-wrap { border: 1px solid #E3E7EF; border-radius: 14px; overflow: hidden; margin: 4px 0 18px; }
.tcamp { width: 100%; border-collapse: collapse; font-size: .86rem; color: #3A4458; margin: 0; }
.tcamp th, .tcamp td { border: none !important; }
.tcamp thead tr { background: #F3F5F9; }
.tcamp th { text-align: left; font-size: .7rem; font-weight: 700; letter-spacing: .05em; text-transform: uppercase;
            color: #5A6478; padding: 8px 10px; border-bottom: 1px solid #E3E7EF; }
.tcamp td { padding: 12px 10px; border-bottom: 1px solid #EEF1F6 !important; vertical-align: middle; }
.tcamp tr:last-child td { border-bottom: none !important; }
.tcamp .r { text-align: right; white-space: nowrap; }
.tcamp b { color: #1B2433; }
.tcamp small { color: #5A6478; }
.tcamp em { font-style: normal; color: #17603B; font-weight: 700; }
.ficha-cli { display: flex; flex-wrap: wrap; gap: 8px 22px; margin-top: 8px; font-size: .84rem; color: #3A4458; }
.ficha-cli b { color: #1B2433; }
.prod-grande { display: flex; flex-direction: column; gap: 8px; }
.prod-grande div { display: flex; align-items: center; gap: 10px; background: #F3F5F9; border-radius: 10px;
                   padding: 10px 12px; font-size: .92rem; color: #1B2433; font-weight: 600; }
.prod-grande i { font-style: normal; display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px;
                 border-radius: 50%; color: #fff; font-size: .75rem; font-weight: 800; background: var(--accent); }
.prod-grande small { display: block; font-weight: 400; color: #5A6478; font-size: .74rem; }
.pill { display: inline-block; color: #fff; border-radius: 999px; padding: 1px 10px; font-size: .78rem; font-weight: 700; }
</style>
""", unsafe_allow_html=True)


# ---------- Componentes compartidos ----------
def brand_banner():
    st.markdown(
        '<div class="brand"><div class="brand-left"><div class="logo">D<span>S</span></div>'
        '<div><div class="brand-name">DanuStore</div>'
        '<div class="brand-sub">Panel de análisis comercial y recomendaciones personalizadas</div></div></div>'
        '<div class="brand-right"><b>Equipo 3</b><br>Atlantic Data Consulting</div></div>',
        unsafe_allow_html=True)


def section_header(eyebrow, title):
    st.markdown(f'<div class="sec-head"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2></div>',
                unsafe_allow_html=True)


def hchip(label, value, dot=None):
    dot_html = f'<i style="background:{dot}"></i>' if dot else ""
    return f"<span class='hchip'>{dot_html}{label}: <b>{value}</b></span>"


def titulo(num, texto, sub):
    # encabezado uniforme para cada gráfica (ambos dashboards)
    st.markdown(f'<p class="titulo-g"><span class="num">{num}</span>{texto}</p><p class="sub-g">{sub}</p>',
                unsafe_allow_html=True)


def kpi_html(etiqueta, valor, nota, accent=BLUE, chip="", icon="", chip_kind="up", size=None):
    # HTML de una tarjeta de dato duro; size permite reducir el valor si es un texto largo
    chip_html = f'<span class="chip chip-{chip_kind}">{chip}</span>' if chip else ""
    icon_html = f'<span class="kpi-icon">{icon}</span>' if icon else ""
    size_css = f' style="font-size:{size}"' if size else ""
    return (f'<div class="kpi" style="--accent:{accent}"><div class="kpi-top">{icon_html}'
            f'<span class="tag">{etiqueta}</span></div>'
            f'<div class="valor"{size_css}>{valor}{chip_html}</div>'
            f'<div class="nota">{nota}</div></div>')


def kpi(col, *args, **kwargs):
    # tarjeta de dato duro (ambos dashboards)
    col.markdown(kpi_html(*args, **kwargs), unsafe_allow_html=True)


# Plotly (dashboard descriptivo)
PLOT_CONFIG = {"displayModeBar": False}


def style_fig(fig, height, legend=False):
    fig.update_layout(
        height=height, margin=dict(l=0, r=8, t=8, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=INK_2),
        hoverlabel=dict(bgcolor="white", bordercolor=BORDER, font=dict(family=FONT, color=INK, size=12)),
        showlegend=legend, barcornerradius=4,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=BORDER, tickfont=dict(color=INK_3))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=BORDER, tickfont=dict(color=INK_3))
    return fig


# Altair (dashboard de ML) con la misma tipografía y colores que Plotly
def estilo(chart, alto=230):
    return (chart.properties(height=alto)
            .configure(font=FONT, background="transparent")
            .configure_view(strokeWidth=0)
            .configure_axis(grid=False, labelLimit=0, labelColor=INK_2, titleColor=INK_3, domainColor=BORDER,
                            tickColor=BORDER, labelFontSize=12, titleFontWeight=600)
            .configure_legend(labelColor=INK_2, orient='top', title=None, symbolType='circle', labelLimit=0))


# ============================================================================
# DATOS · DASHBOARD DESCRIPTIVO
# ============================================================================
MESES = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
         7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}

COORDS = {
    "Zona Metropolitana de Monterrey": (25.67, -100.31),
    "Ciudad de México": (19.43, -99.13),
    "Zona Metropolitana de Guadalajara": (20.67, -103.35),
    "Bajío": (21.12, -101.68),
    "Noroeste": (29.07, -110.96),
    "Sur": (17.06, -96.72),
    "Sureste": (20.97, -89.62),
}

SALES_COLS = ["transaction_id", "date", "client_id", "region",
              "product_id", "units_sold", "sales_amount"]


def money(x):
    if abs(x) >= 1e6:
        return f"${x / 1e6:,.2f} M"
    if abs(x) >= 1e4:
        return f"${x / 1e3:,.1f} K"
    return f"${x:,.0f}"


def parse_dates(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        out = pd.to_datetime(s, format=fmt, errors="coerce")
        if out.notna().mean() > 0.99:
            return out
    return pd.to_datetime(s, dayfirst=True, errors="coerce")


@st.cache_data(show_spinner="Cargando clientes...")
def load_clients(path):
    cols = ["cliente_id", "segmento_cliente", "categoria_favorita", "subcategoria_favorita"]
    c = pd.read_csv(path, usecols=cols)
    c[cols[1:]] = c[cols[1:]].fillna("Sin dato")
    return c.set_index("cliente_id")


@st.cache_data(show_spinner="Cargando ventas (la primera vez tarda)...")
def load_sales(patterns, clients_path, catalog_path):
    files = []
    for p in patterns.split(","):
        files += glob.glob(p.strip())
    files = sorted(set(files))
    if not files:
        return None, False

    parts = []
    for f in files:
        if f.endswith(".parquet"):
            parts.append(pd.read_parquet(f, columns=SALES_COLS))
        else:
            parts.append(pd.read_csv(f, usecols=SALES_COLS))
    df = pd.concat(parts, ignore_index=True)

    df["date"] = parse_dates(df["date"])
    df = df.dropna(subset=["date"])
    df["year"] = df["date"].dt.year.astype("int16")
    df["month"] = df["date"].dt.month.astype("int8")
    df["tid"] = pd.factorize(df["transaction_id"])[0].astype("int32")
    df["region"] = df["region"].astype("category")
    df["units_sold"] = df["units_sold"].astype("int32")
    df["sales_amount"] = df["sales_amount"].astype("float32")

    clients = load_clients(clients_path)
    df["segmento"] = (df["client_id"].map(clients["segmento_cliente"])
                      .fillna("Sin dato").astype("category"))

    has_catalog = bool(catalog_path) and os.path.exists(catalog_path)
    if has_catalog:
        cat = pd.read_csv(catalog_path).set_index("product_id")
        df["categoria"] = df["product_id"].map(cat["categoria"]).fillna("Sin dato")
        df["subcategoria"] = (df["product_id"].map(cat["subcategoria"]).fillna("Sin dato")
                              if "subcategoria" in cat.columns else df["categoria"])
    else:
        df["categoria"] = df["client_id"].map(clients["categoria_favorita"]).fillna("Sin dato")
        df["subcategoria"] = df["client_id"].map(clients["subcategoria_favorita"]).fillna("Sin dato")
    df["categoria"] = df["categoria"].astype("category")
    df["subcategoria"] = df["subcategoria"].astype("category")

    return df.drop(columns=["transaction_id", "date"]), has_catalog


@st.cache_data(show_spinner=False)
def filter_options(_df, key):
    pairs = _df[["categoria", "subcategoria"]].drop_duplicates().astype(str)
    subs = pairs.groupby("categoria")["subcategoria"].apply(lambda x: sorted(set(x))).to_dict()
    return {
        "regiones": sorted(map(str, _df["region"].cat.categories)),
        "segmentos": sorted(map(str, _df["segmento"].cat.categories)),
        "categorias": sorted(subs.keys()),
        "subs": subs,
    }


def kpis(d):
    total = float(d["sales_amount"].sum())
    n_tickets = d["tid"].nunique()
    return {
        "total": total,
        "ticket": total / n_tickets if n_tickets else 0.0,
        "units": int(d["units_sold"].sum()),
        "clients": int(d["client_id"].nunique()),
    }


def delta_chip(cur, prev):
    """Devuelve (texto, tipo) del chip de variación vs. el año anterior."""
    if not prev:
        return "", "neutral"
    d = (cur - prev) / prev
    if abs(d) < 0.0005:
        return f"● {d:+.1%}", "neutral"
    return (f"▲ {d:+.1%}", "up") if d > 0 else (f"▼ {d:+.1%}", "down")


# ============================================================================
# RUTAS
# ============================================================================
# Los datos van en la carpeta "data" junto a este archivo (ruta relativa, funciona en cualquier compu)
DATA_DIR = Path(__file__).parent / "data"
BASE = str(DATA_DIR) + os.sep
FILTER_KEYS = ["f_reg", "f_cat", "f_sub"]
# Rutas por defecto (las usan el descriptivo y, para la estacionalidad e historial, las otras secciones)
RUTA_VENTAS = BASE + "df_sales2024_limpio.csv, " + BASE + "sales.csv"
RUTA_CLIENTES = BASE + "base_final_final_final.csv"
RUTA_CATALOGO = BASE + "productos.xlxs"


def reset_filters():
    for k in FILTER_KEYS:
        st.session_state[k] = []


def buscar(nombre):
    """Busca un archivo del tablero de ML en la carpeta actual y, si no está, en la carpeta data/ (BASE)."""
    for ruta in (nombre, os.path.join(BASE, nombre)):
        if os.path.exists(ruta):
            return ruta
    return None


# ============================================================================
# SECCIÓN 1 · DASHBOARD DESCRIPTIVO
# ============================================================================
def dashboard_descriptivo():
    with st.sidebar:
        # Espacio reservado para los filtros: se llenan más abajo, pero aparecen antes de "Fuentes de datos"
        zona_filtros = st.container()
        st.write("")
        with st.expander("Fuentes de datos", icon=":material/database:"):
            sales_path = st.text_input("Ventas (CSV/Parquet, separa con coma, acepta *)", RUTA_VENTAS)
            clients_path = st.text_input("Clientes", RUTA_CLIENTES)
            catalog_path = st.text_input("Catálogo de productos (opcional)", RUTA_CATALOGO,
                                         help="Columnas: product_id, categoria, [subcategoria]")
    # Se guardan para que Campañas y Cliente usen las mismas fuentes de ventas
    st.session_state["_rutas"] = (sales_path, clients_path, catalog_path)

    if not os.path.exists(clients_path):
        st.error(f"No encuentro el archivo de clientes: `{clients_path}`")
        st.stop()

    df, has_catalog = load_sales(sales_path, clients_path, catalog_path)
    if df is None:
        st.error("No encontré archivos de ventas con esa ruta. Revisa *Fuentes de datos* en el panel lateral.")
        st.stop()

    years = sorted(df["year"].unique().tolist())
    opts = filter_options(df, sales_path)

    with zona_filtros:
        st.markdown("### Periodo")
        p1, p2 = st.columns(2)
        year_sel = p1.selectbox("Año", ["Todos"] + years, index=len(years))
        month_sel = p2.selectbox("Mes", ["Todos"] + list(range(1, 13)),
                                 format_func=lambda m: m if m == "Todos" else MESES[m])
        month_num = None if month_sel == "Todos" else month_sel

        st.markdown("### Filtros")
        reg_sel = st.multiselect("Región", opts["regiones"], placeholder="Todas", key="f_reg")
        cat_sel = st.multiselect("Categoría", opts["categorias"], placeholder="Todas", key="f_cat")
        sub_opts = sorted({x for c in (cat_sel or opts["categorias"]) for x in opts["subs"].get(c, [])})
        st.session_state["f_sub"] = [s for s in st.session_state.get("f_sub", []) if s in sub_opts]
        sub_sel = st.multiselect("Subcategoría", sub_opts, placeholder="Todas", key="f_sub")
        st.button("Limpiar filtros", on_click=reset_filters, icon=":material/filter_alt_off:",
                  width="stretch")

    # ---------- Aplicar filtros ----------
    dfb = df
    if reg_sel:
        dfb = dfb[dfb["region"].isin(reg_sel)]
    if cat_sel:
        dfb = dfb[dfb["categoria"].isin(cat_sel)]
    if sub_sel:
        dfb = dfb[dfb["subcategoria"].isin(sub_sel)]
    if dfb.empty:
        st.warning("Ningún registro cumple esos filtros.")
        st.stop()

    ref_year = year_sel if year_sel != "Todos" else max(years)
    prev_year = ref_year - 1

    def period_mask(d, year):
        m = d["year"] == year if year is not None else pd.Series(True, index=d.index)
        if month_num:
            m &= d["month"] == month_num
        return m

    cur = dfb[period_mask(dfb, None if year_sel == "Todos" else year_sel)]
    if cur.empty:
        st.warning("No hay datos para ese periodo.")
        st.stop()

    prev = dfb[period_mask(dfb, prev_year)] if year_sel != "Todos" else dfb.iloc[0:0]

    # ---------- Encabezado de sección ----------
    periodo = ("Todos los años" if year_sel == "Todos" else str(year_sel))
    if month_num:
        periodo = f"{MESES[month_num]} · {periodo}"
    section_header("Análisis descriptivo", "Desempeño de ventas")
    st.write("")

    # ---------- D1 · KPIs ----------
    k = kpis(cur)
    kp = kpis(prev) if not prev.empty else {key: None for key in k}
    nota_cmp = f"vs. {prev_year}" if not prev.empty else "Sin comparativo del año anterior"

    c1, c2, c3, c4 = st.columns(4)
    for col, label, icon, accent, value, key_ in [
        (c1, "Ventas totales", "💰", BLUE, money(k["total"]), "total"),
        (c2, "Ticket promedio", "🎫", VIOLET, f"${k['ticket']:,.2f}", "ticket"),
        (c3, "Unidades vendidas", "📦", ORANGE, f"{k['units']:,}", "units"),
        (c4, "Total de clientes", "👥", AQUA, f"{k['clients']:,}", "clients"),
    ]:
        chip, kind = delta_chip(k[key_], kp[key_])
        kpi(col, label, value, nota_cmp, accent=accent, chip=chip, icon=icon, chip_kind=kind)
    st.write("")

    # ---------- D2 tendencia | D3 meta ----------
    t_col, g_col = st.columns([2.2, 1], gap="medium")

    with t_col:
        with st.container(key="card_trend"):
            titulo("D2", "Tendencia mensual de ventas",
                   "Comparativo entre años · respeta región y categoría")
            comp = dfb.groupby(["year", "month"])["sales_amount"].sum().reset_index()
            comp["Mes"] = comp["month"].map(MESES)
            comp["Año"] = comp["year"].astype(str)
            # El año más reciente toma el azul de la marca; los anteriores, los siguientes colores
            year_colors = {str(y): CATEGORICAL[i % len(CATEGORICAL)]
                           for i, y in enumerate(sorted(years, reverse=True))}
            fig = px.line(comp, x="Mes", y="sales_amount", color="Año", markers=True,
                          category_orders={"Mes": list(MESES.values()), "Año": [str(y) for y in years]},
                          color_discrete_map=year_colors)
            for tr in fig.data:
                focus = tr.name == str(ref_year)
                tr.update(line=dict(width=3 if focus else 2, shape="spline", smoothing=0.6),
                          marker=dict(size=8 if focus else 6, line=dict(color="white", width=1.5)),
                          opacity=1 if focus else 0.6,
                          hovertemplate=f"<b>{tr.name}</b> · %{{x}}<br>$%{{y:,.0f}}<extra></extra>")
            if month_num:
                fig.add_vline(x=MESES[month_num], line=dict(color=INK_3, width=1, dash="dot"))
            style_fig(fig, 340, legend=True)
            fig.update_layout(hovermode="x unified",
                              legend=dict(orientation="h", y=1.08, x=0, title=None))
            fig.update_xaxes(title=None, showgrid=False)
            # Eje Y ajustado a los datos: un pequeño margen bajo el mínimo y sobre el máximo
            y_min, y_max = comp["sales_amount"].min(), comp["sales_amount"].max()
            pad = (y_max - y_min) * MARGEN_EJE_Y or y_max * 0.05
            fig.update_yaxes(title=None, tickprefix="$", tickformat="~s", range=[y_min - pad, y_max + pad])
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

    with g_col:
        with st.container(key="card_goal"):
            # El valor de la escala se lee de session_state para poder dibujar el indicador
            # arriba y la escala debajo de él
            growth = float(st.session_state.get("meta_growth", 0.0))
            titulo("D3", "Cumplimiento de meta",
                   f"Ventas {ref_year} vs. {prev_year} + {growth:g}%"
                   + (f" · {MESES[month_num]}" if month_num else ""))
            ref_cur = dfb[period_mask(dfb, ref_year)]
            ref_prev = dfb[period_mask(dfb, prev_year)]
            if ref_prev.empty:
                st.info(f"Sin datos de {prev_year} para calcular la meta.")
            else:
                actual = float(ref_cur["sales_amount"].sum())
                meta = float(ref_prev["sales_amount"].sum()) * (1 + growth / 100)
                idx = actual / meta * 100 if meta else 0
                if idx >= 100:
                    color, icon, label, bg, txt = STATUS["good"], "✅", "Meta alcanzada", "#E6F6EC", "#17603B"
                elif idx >= 80:
                    color, icon, label, bg, txt = STATUS["warning"], "⚠️", "Cerca de la meta", "#FEF4DC", "#8A5A00"
                else:
                    color, icon, label, bg, txt = STATUS["critical"], "🔻", "Por debajo de la meta", "#FBE7E7", "#9B2C2C"

                fig = go.Figure(go.Indicator(
                    mode="gauge+number", value=round(idx, 1),
                    number={"suffix": "%", "font": {"size": 38, "color": INK, "family": FONT}},
                    gauge={
                        "axis": {"range": [0, 150], "tickvals": [0, 80, 100, 150],
                                 "ticksuffix": "%", "tickfont": {"size": 11, "color": INK_3}},
                        "bar": {"color": color, "thickness": 0.32},
                        "bgcolor": "white", "borderwidth": 0,
                        "steps": [{"range": [0, 80], "color": "#F7EDED"},
                                  {"range": [80, 100], "color": "#FBF5E6"},
                                  {"range": [100, 150], "color": "#ECF6EC"}],
                        "threshold": {"line": {"color": NAVY, "width": 2}, "thickness": 0.85, "value": 100},
                    },
                ))
                style_fig(fig, 190)
                fig.update_layout(margin=dict(l=34, r=34, t=16, b=0))
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

                # Debajo del indicador: estado, meta y diferencia
                st.markdown(
                    f'<div class="status" style="background:{bg};color:{INK}"><span>{icon}</span><span>{label}</span></div>'
                    f'<div class="goal-grid">'
                    f'<div><span>Meta</span><b>{money(meta)}</b></div>'
                    f'<div style="background:{bg};box-shadow:inset 0 0 0 1px {color}"><span style="color:{txt}">Diferencia</span>'
                    f'<b style="color:{txt}">{money(actual - meta)}</b></div>'
                    f'</div>', unsafe_allow_html=True)
                st.write("")

                # Escala de la meta: de 0% a 10% en pasos de 0.5% (crecimiento típico: 3%, 5%, máx. 10%)
                st.slider("Crecimiento esperado vs. año anterior", 0.0, 10.0, 0.0, step=0.5,
                          format="%.1f%%", key="meta_growth")

    # ---------- D4 categorías | D5 regiones ----------
    a_col, b_col = st.columns(2, gap="medium")

    with a_col:
        with st.container(key="card_cat"):
            titulo("D4", "Top 10 categorías", "Lo más vendido en el periodo")
            o1, o2 = st.columns(2)
            nivel = o1.segmented_control("Nivel", ["Categoría", "Subcategoría"], default="Categoría",
                                         label_visibility="collapsed") or "Categoría"
            medida = o2.segmented_control("Medida", ["Unidades", "Ventas"], default="Unidades",
                                          label_visibility="collapsed") or "Unidades"
            col = "categoria" if nivel == "Categoría" else "subcategoria"
            val = "units_sold" if medida == "Unidades" else "sales_amount"
            top = (cur.groupby(col, observed=True)[val].sum()
                   .sort_values(ascending=False).head(10).sort_values().reset_index())
            top[col] = top[col].astype(str)
            top["lbl"] = top[val].map(money if val == "sales_amount" else (lambda v: f"{v:,.0f}"))
            fig = px.bar(top, x=val, y=col, orientation="h", text="lbl", color=val,
                         color_continuous_scale=SEQ_BLUES[1:])
            fig.update_traces(textposition="outside", cliponaxis=False,
                              textfont=dict(color=INK_2, size=11),
                              hovertemplate="<b>%{y}</b><br>%{text}<extra></extra>")
            style_fig(fig, 360)
            fig.update_layout(bargap=0.3, coloraxis_showscale=False)
            fig.update_xaxes(visible=False, range=[0, top[val].max() * 1.22])
            fig.update_yaxes(title=None, showgrid=False, tickfont=dict(color=INK_2))
            st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

    with b_col:
        with st.container(key="card_region"):
            titulo("D5", "Ventas por región", "Distribución geográfica del ingreso")
            reg = cur.groupby("region", observed=True)["sales_amount"].sum().reset_index()
            reg["region"] = reg["region"].astype(str)
            reg["share"] = reg["sales_amount"] / reg["sales_amount"].sum()
            tab_map, tab_rank = st.tabs(["Mapa", "Ranking"])
            with tab_map:
                geo = reg.copy()
                geo["lat"] = geo["region"].map(lambda r: COORDS.get(r, (None, None))[0])
                geo["lon"] = geo["region"].map(lambda r: COORDS.get(r, (None, None))[1])
                missing = geo[geo["lat"].isna()]["region"].tolist()
                geo = geo.dropna(subset=["lat"])
                fig = px.scatter_geo(geo, lat="lat", lon="lon", size="sales_amount", color="sales_amount",
                                     hover_name="region", size_max=40,
                                     color_continuous_scale=SEQ_BLUES,
                                     custom_data=["sales_amount", "share"])
                fig.update_traces(marker=dict(opacity=0.9, line=dict(color="white", width=2)),
                                  hovertemplate="<b>%{hovertext}</b><br>$%{customdata[0]:,.0f}"
                                                " · %{customdata[1]:.1%}<extra></extra>")
                fig.update_geos(lataxis_range=[14, 33], lonaxis_range=[-118, -86],
                                showcountries=True, countrycolor="#D5DAE3",
                                showland=True, landcolor="#EEF1F6",
                                showocean=True, oceancolor="#F5F9FE",
                                showcoastlines=True, coastlinecolor="#D5DAE3",
                                showframe=False, bgcolor="rgba(0,0,0,0)")
                style_fig(fig, 300)
                fig.update_layout(coloraxis_showscale=False)
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
                if missing:
                    st.caption(f"Regiones sin coordenadas (agrégalas en COORDS): {', '.join(missing)}")
            with tab_rank:
                rk = reg.sort_values("sales_amount")
                rk["lbl"] = rk.apply(lambda r: f"{money(r.sales_amount)} · {r.share:.0%}", axis=1)
                fig = px.bar(rk, x="sales_amount", y="region", orientation="h", text="lbl",
                             color="sales_amount", color_continuous_scale=SEQ_BLUES[1:])
                fig.update_traces(textposition="outside", cliponaxis=False,
                                  textfont=dict(color=INK_2, size=11),
                                  hovertemplate="<b>%{y}</b><br>%{text}<extra></extra>")
                style_fig(fig, 300)
                fig.update_layout(bargap=0.3, coloraxis_showscale=False)
                fig.update_xaxes(visible=False, range=[0, rk["sales_amount"].max() * 1.35])
                fig.update_yaxes(title=None, showgrid=False, tickfont=dict(color=INK_2))
                st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

    # ---------- Detalle ----------
    with st.expander("Ver detalle por región y categoría", icon=":material/table_view:"):
        det = (cur.groupby(["region", "categoria"], observed=True)
               .agg(ventas=("sales_amount", "sum"), unidades=("units_sold", "sum"),
                    tickets=("tid", "nunique"), clientes=("client_id", "nunique"))
               .reset_index())
        det["ticket_prom"] = det["ventas"] / det["tickets"]
        det["region"] = det["region"].astype(str)
        det["categoria"] = det["categoria"].astype(str)
        det = det.sort_values("ventas", ascending=False)
        st.dataframe(
            det, hide_index=True, width="stretch",
            column_config={
                "region": "Región", "categoria": "Categoría",
                "ventas": st.column_config.ProgressColumn(
                    "Ventas ($)", format="accounting", min_value=0, max_value=float(det["ventas"].max())),
                "unidades": st.column_config.NumberColumn("Unidades", format="accounting", step=1),
                "tickets": st.column_config.NumberColumn("Tickets", format="accounting", step=1),
                "clientes": st.column_config.NumberColumn("Clientes", format="accounting", step=1),
                "ticket_prom": st.column_config.NumberColumn("Ticket prom. ($)", format="accounting"),
            },
        )
        # CSV con formato legible: separador de miles, signo de dólar y encabezados en español
        det_csv = pd.DataFrame({
            "Región": det["region"],
            "Categoría": det["categoria"],
            "Ventas": det["ventas"].map(lambda v: f"${v:,.2f}"),
            "Unidades": det["unidades"].map(lambda v: f"{v:,.0f}"),
            "Tickets": det["tickets"].map(lambda v: f"{v:,.0f}"),
            "Clientes": det["clientes"].map(lambda v: f"{v:,.0f}"),
            "Ticket prom.": det["ticket_prom"].map(lambda v: f"${v:,.2f}"),
        })
        st.download_button("Descargar CSV", det_csv.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"danustore_ventas_detalle_{periodo.replace(' · ', '_')}.csv",
                           mime="text/csv", icon=":material/download:")


# ============================================================================
# SECCIÓN 2 · DASHBOARD DE MACHINE LEARNING
# ============================================================================
ORDEN_SEG = ['VIP', 'Regulares', 'Ocasionales', 'Inactivos']
# Mismos colores de la paleta compartida
COLORES = {'Todos': NAVY, 'VIP': BLUE, 'Regulares': AQUA, 'Ocasionales': ORANGE, 'Inactivos': SLATE}
# Medios de contacto por segmento (ícono HTML, nombre)
# El ícono oficial de WhatsApp se carga desde Simple Icons (si no hay internet se muestra el texto alternativo)
ICONO_WA = ('<img src="https://cdn.simpleicons.org/whatsapp/25D366" alt="WA" width="17" height="17" '
            'style="display:block">')
CONTACTO = {
    'VIP': [('✉️', 'Correo electrónico'), ('🌐', 'Página web de DanuStore')],
    'Regulares': [('✉️', 'Correo electrónico'), (ICONO_WA, 'WhatsApp')],
    'Ocasionales': [(ICONO_WA, 'WhatsApp')],
    'Inactivos': [(ICONO_WA, 'WhatsApp')],
}

# Impacto estimado de cada campaña (una ronda), con tasas de conversión típicas por canal.
# n = clientes del segmento; imp = clientes impactados (mín, máx); ing = ingreso adicional (mín, máx)
# mueve = KPI de la campaña: (texto actual, texto esperado, valor actual, (esperado mín, esperado máx))
IMPACTO = {
    'VIP': dict(n=7434, imp=(372, 743), ing=(181_000, 361_000), tasa='5% – 10%',
                mueve=('$441.80', '$444 – $446', 441.80, (444, 446))),
    'Regulares': dict(n=17834, imp=(892, 1783), ing=(356_000, 712_000), tasa='5% – 10%',
                      mueve=('0.82', '0.81', 0.82, (0.81,))),
    'Ocasionales': dict(n=14267, imp=(713, 1712), ing=(220_000, 528_000), tasa='5% – 12%',
                        mueve=('3.19 compras', '3.24 – 3.31', 3.19, (3.24, 3.31))),
    'Inactivos': dict(n=5452, imp=(164, 545), ing=(54_000, 178_000), tasa='3% – 10%',
                      mueve=('3.07 compras', '3.10 – 3.17', 3.07, (3.10, 3.17))),
}
PCT_VENTAS_2025 = '0.5% – 1.1%'   # ingreso total de una ronda vs. ventas 2025 (base completa)


def money_corto(x):
    """$181 K, $1.78 M: formato corto para rangos de ingreso."""
    return f"${x / 1e6:,.2f} M" if abs(x) >= 1e6 else f"${x / 1e3:,.0f} K"


def chip_rango(antes, despues):
    """Chip de variación (▲/▼) de un KPI: del valor actual al rango esperado."""
    d = [(v - antes) / antes for v in despues]
    txt = " – ".join(f"{x:+.1%}" for x in d)
    if all(x < 0 for x in d):
        return f"▼ {txt}", "down"
    return (f"▲ {txt}", "up") if any(x > 0 for x in d) else (f"● {txt}", "neutral")


def impacto(seg, n_clientes):
    """Clientes impactados e ingreso adicional, escalados a los clientes que quedan tras los filtros.
    Con la base completa del segmento devuelve exactamente las cifras del estudio."""
    i = IMPACTO[seg]
    f = n_clientes / i['n']
    return (round(i['imp'][0] * f), round(i['imp'][1] * f), i['ing'][0] * f, i['ing'][1] * f)
# Tono claro del color de cada segmento (G3: % de clientes)
TONO_CLARO = {'VIP': '#86b6ef', 'Regulares': '#8fdcbf', 'Ocasionales': '#f5b08f', 'Inactivos': '#b4bdcb'}
FONDOS = {'VIP': '#E6F0FB', 'Regulares': '#E3F5EE', 'Ocasionales': '#FDEDE5', 'Inactivos': '#EEF1F5'}

# Precisión@3 de la evaluación (sección 9 del notebook, promedio de 5 cortes)
PRECISION = {'Todos': 6.73, 'VIP': 6.25, 'Regulares': 6.28, 'Ocasionales': 6.84, 'Inactivos': 8.27}
PRECISION_BASE = 2.5                         # recomendar los productos más vendidos

CAMPANAS = {
    'VIP': ('Novedades y preventa exclusiva', 'Acceso anticipado a lanzamientos con sus productos recomendados, sin descuentos agresivos.', 'Ticket promedio'),
    'Regulares': ('Venta cruzada de categorías nuevas', 'Sugerir productos de categorías que todavía no compran.', 'Variedad de productos'),
    'Ocasionales': ('Cupón de segunda compra', 'Descuento por tiempo limitado sobre sus 3 productos recomendados.', 'Recurrencia'),
    'Inactivos': ('Campaña de reactivación', 'Recordatorio de su categoría favorita con una oferta para volver.', 'Recurrencia'),
}


@st.cache_data
def cargar(ruta_o_archivo):
    # lee las recomendaciones del notebook y agrega la zona si existe clientes.xlsx
    df = pd.read_csv(ruta_o_archivo)
    df = df.rename(columns={df.columns[0]: 'cliente_id'})
    ruta_cli = buscar('clientes.xlsx')
    if ruta_cli:
        try:
            cli = pd.read_excel(ruta_cli)
            col_id = [c for c in cli.columns if 'cliente' in c.lower() or 'client' in c.lower()][0]
            col_zona = [c for c in cli.columns if 'zona' in c.lower() or 'region' in c.lower()][0]
            df = df.merge(cli[[col_id, col_zona]].rename(columns={col_id: 'cliente_id', col_zona: 'zona'}),
                          on='cliente_id', how='left')
        except Exception:
            df['zona'] = 'Sin dato'                                       # sin openpyxl el tablero sigue funcionando
    else:
        df['zona'] = 'Sin dato'
    return df


def nueva_categoria(r, datos, prod_cols):
    """Producto de una subcategoría nueva para el cliente. Usa la columna del notebook si trae dato;
    si viene vacía ("—"), sugiere el producto más recomendado en su segmento cuya subcategoría
    no esté en su Top 3. Devuelve (texto, es_sugerida)."""
    v = r.get('producto_nueva_categoria')
    if pd.notna(v) and str(v).strip() not in ('', '—', '–', '-', '--', 'nan', 'None'):
        return str(v), False
    propias = {str(r[c]).split()[0] for c in prod_cols if pd.notna(r[c])}
    pares = datos.loc[datos['segmento'] == r['segmento'], prod_cols].stack().value_counts()
    for prod in pares.index:
        if str(prod).split()[0] not in propias:
            return str(prod), True
    return 'Sin sugerencia', False


def reset_filtros_ml():
    st.session_state['seg'] = 'Todos'
    st.session_state['ml_sub'] = 'Todas'
    st.session_state['ml_zona'] = 'Todas'


PROD_COLS = ['producto_1', 'producto_2', 'producto_3']
TABS_ML = ["👥 Clientes y recomendaciones", "📣 Campañas sugeridas"]
FRECUENCIAS = {"Una ronda": 12, "Semestral": 6, "Trimestral": 3, "Bimestral": 2, "Mensual": 1}
TRIMESTRES = {"T1 (Ene–Mar)": [1, 2, 3], "T2 (Abr–Jun)": [4, 5, 6], "T3 (Jul–Sep)": [7, 8, 9], "T4 (Oct–Dic)": [10, 11, 12]}


def cargar_recomendaciones():
    """Recomendaciones del notebook: se buscan en la carpeta y, si no están, se piden al usuario."""
    ruta_rec = buscar('recomendaciones_danustore.csv')
    if ruta_rec:
        return cargar(ruta_rec)
    archivo = st.file_uploader('Sube recomendaciones_danustore.csv (sale del notebook Evidencia 2_3)', type='csv')
    if archivo is None:
        st.stop()
    return cargar(archivo)


def ventas_historicas():
    """Ventas transaccionales (las mismas del descriptivo). Devuelve None si no se encuentran."""
    sales, clients, catalog = st.session_state.get("_rutas", (RUTA_VENTAS, RUTA_CLIENTES, RUTA_CATALOGO))
    if not os.path.exists(clients):
        return None
    try:
        df, _ = load_sales(sales, clients, catalog)
    except Exception:
        return None
    return df


@st.cache_data(show_spinner=False)
def ventas_por_mes(_df, clave):
    """Ventas por mes del año de referencia (2025 si está completo; si no, el último año completo)."""
    meses_por_anio = _df.groupby("year")["month"].nunique()
    completos = meses_por_anio[meses_por_anio == 12].index.tolist()
    anio = 2025 if 2025 in completos else (max(completos) if completos else int(_df["year"].max()))
    m = _df[_df["year"] == anio].groupby("month")["sales_amount"].sum().reindex(range(1, 13), fill_value=0)
    return anio, m.astype(float)


def chip_vs(valor, ref, menor_es_mejor=False):
    """Chip de comparación del cliente contra el promedio de su segmento."""
    if not ref:
        return "", "neutral"
    d = (valor - ref) / ref
    bueno = d < 0 if menor_es_mejor else d > 0
    flecha = "▲" if d > 0 else "▼"
    if abs(d) < 0.005:
        return f"● {d:+.0%}", "neutral"
    return f"{flecha} {d:+.0%} vs. segmento", ("up" if bueno else "down")


# ============================================================================
# SECCIÓN 2 · RECOMENDACIONES (pestañas: clientes y recomendaciones | campañas)
# ============================================================================
def dashboard_ml():
    datos = cargar_recomendaciones()
    subcats = sorted({p.split()[0] for c in PROD_COLS for p in datos[c].dropna()})   # "Sneakers Product 96" -> "Sneakers"

    # ---------- Interacción entre gráficas ----------
    # Un clic en una barra de G2 cambia el filtro de segmento de todo el tablero
    st.session_state.setdefault('seg', 'Todos')
    evento = st.session_state.get('g2')
    clic = None
    if evento:
        puntos = evento.get('selection', {}).get('sel_seg', [])
        clic = puntos[0].get('segmento') if puntos else None
    if clic != st.session_state.get('_ultimo_clic'):
        st.session_state['_ultimo_clic'] = clic
        if clic:
            st.session_state['seg'] = clic

    section_header("Recomendaciones", "Clientes, recomendaciones y campañas")
    st.write("")

    # Filtros en el panel lateral (aplican a las dos pestañas)
    with st.sidebar:
        st.markdown("### Filtros")
        seg = st.segmented_control('Segmento de clientes', ['Todos'] + ORDEN_SEG, key='seg') or 'Todos'
        sub = st.selectbox('Subcategoría recomendada', ['Todas'] + subcats, key='ml_sub')
        zona = st.selectbox('Zona geográfica', ['Todas'] + sorted(datos['zona'].dropna().unique().tolist()),
                            key='ml_zona')
        st.button("Limpiar filtros", on_click=reset_filtros_ml, icon=":material/filter_alt_off:",
                  width="stretch", key="ml_reset")
        st.caption("Tip: también puedes hacer clic en un segmento de la gráfica G2.")

    base = datos.copy()
    if sub != 'Todas':
        base = base[base[PROD_COLS].apply(lambda fila: fila.str.startswith(sub)).any(axis=1)]   # clientes con esa subcategoría recomendada
    if zona != 'Todas':
        base = base[base['zona'] == zona]
    vista = base if seg == 'Todos' else base[base['segmento'] == seg]
    if vista.empty:
        st.warning('No hay clientes con esa combinación de filtros.')
        st.stop()
    filtrado = zona != 'Todas' or sub != 'Todas'

    # Pestañas dentro del tablero
    pestana = st.segmented_control("Pestaña", TABS_ML, default=TABS_ML[0], key="ml_tab",
                                   label_visibility="collapsed") or TABS_ML[0]
    st.write('')
    if pestana == TABS_ML[0]:
        pestana_clientes(datos, base, vista, seg, sub, zona)
    else:
        pestana_campanas(base, vista, seg, filtrado)


def pestana_clientes(datos, base, vista, seg, sub, zona):
    color_seg = COLORES[seg]

    # ---------- G1 · Datos duros ----------
    k1, k2, k3 = st.container(key="fila_kpi").columns(3, gap="medium")
    kpi(k1, 'Clientes', f'{len(vista):,}', f'{len(vista) / len(base):.1%} del total filtrado',
        accent=color_seg, icon='👥')
    kpi(k2, 'Gasto promedio por cliente', f'${vista["gasto_total"].mean():,.0f}',
        f'{vista["num_transacciones"].mean():.1f} compras en promedio', accent=BLUE, icon='💳')
    kpi(k3, 'Días desde la última compra', f'{vista["recencia_dias"].mean():,.1f}',
        f'Promedio · DanuStore: {base["recencia_dias"].mean():,.1f} días', accent=ORANGE, icon='🕒')
    st.write('')

    # ---------- Fila principal: G2, G3, G4 ----------
    g2, g3, g4 = st.container(key="fila_graf").columns(3, gap="medium")

    with g2:
        with st.container(key="card_g2"):
            titulo('G2', '¿Quiénes son mis clientes y cuánto aportan?', 'Haz clic en un segmento para filtrar el tablero')
            res = base.groupby('segmento').agg(clientes=('cliente_id', 'size'), gasto=('gasto_total', 'sum')).reindex(ORDEN_SEG)
            # Cada segmento conserva su color: tono claro = % de clientes, tono intenso = % del gasto
            largo = pd.concat([
                pd.DataFrame({'segmento': ORDEN_SEG, 'medida': '% de clientes', 'valor': (res['clientes'] / res['clientes'].sum() * 100).values,
                              'color': [TONO_CLARO[s] for s in ORDEN_SEG]}),
                pd.DataFrame({'segmento': ORDEN_SEG, 'medida': '% del gasto', 'valor': (res['gasto'] / res['gasto'].sum() * 100).values,
                              'color': [COLORES[s] for s in ORDEN_SEG]}),
            ])
            sel = alt.selection_point(name='sel_seg', fields=['segmento'])
            graf2 = (alt.Chart(largo).mark_bar(cornerRadiusEnd=4,
                                               tooltip={'expr': "datum.segmento + ' · ' + datum.medida + ': ' + format(datum.valor, '.1f') + '%'"})
                     .encode(y=alt.Y('segmento:N', sort=ORDEN_SEG, title=None),
                             yOffset=alt.YOffset('medida:N', sort=['% de clientes', '% del gasto']),
                             x=alt.X('valor:Q', title='%'),
                             color=alt.Color('color:N', scale=None, legend=None),
                             opacity=alt.condition(sel, alt.value(1), alt.value(0.35)))
                     .add_params(sel))
            with st.container(key="bottom_g2"):
                # Leyenda propia (en HTML): el tono indica la medida
                st.markdown(f'<div class="leyenda"><span><i style="background:{TONO_CLARO["Inactivos"]}"></i>% de clientes (tono claro)</span>'
                            f'<span><i style="background:{SLATE}"></i>% del gasto (tono intenso)</span></div>',
                            unsafe_allow_html=True)
                st.altair_chart(estilo(graf2), width="stretch", on_select='rerun', key='g2')

    with g3:
        with st.container(key="card_g3"):
            titulo('G3', f'¿Cómo compra el segmento? · {seg}', 'Índice: 100 = cliente promedio de DanuStore')
            vars_ = {'Días desde la última compra': 'recencia_dias', 'Número de compras': 'num_transacciones', 'Gasto total': 'gasto_total'}
            # Formato con unidades para el tooltip
            unidades = {'recencia_dias': lambda v: f'{v:,.1f} días',
                        'num_transacciones': lambda v: f'{v:,.1f} compras',
                        'gasto_total': lambda v: f'${v:,.0f} USD'}
            perfil = pd.DataFrame({'variable': list(vars_),
                                   'indice': [vista[c].mean() / base[c].mean() * 100 for c in vars_.values()],
                                   'valor': [unidades[c](vista[c].mean()) for c in vars_.values()],
                                   'promedio': [unidades[c](base[c].mean()) for c in vars_.values()]})
            barras = alt.Chart(perfil).mark_bar(color=color_seg, cornerRadiusEnd=4).encode(
                y=alt.Y('variable:N', title=None, sort=list(vars_),
                        axis=alt.Axis(labelExpr="datum.label == 'Días desde la última compra' ? ['Días desde la', 'última compra']"
                                                " : datum.label == 'Número de compras' ? ['Número de', 'compras']"
                                                " : datum.label", labelLineHeight=15)),
                x=alt.X('indice:Q', title='Índice'),
                tooltip=[alt.Tooltip('variable:N', title='Variable'),
                         alt.Tooltip('valor:N', title=f'Promedio {seg}'),
                         alt.Tooltip('promedio:N', title='Promedio DanuStore'),
                         alt.Tooltip('indice:Q', title='Índice', format='.0f')])
            regla = alt.Chart(pd.DataFrame({'x': [100]})).mark_rule(color=INK_3, strokeDash=[4, 3]).encode(x='x:Q')
            with st.container(key="bottom_g3"):
                st.altair_chart(estilo(barras + regla), width="stretch")

    with g4:
        with st.container(key="card_g4"):
            titulo('G4', f'Productos más recomendados · {seg}', 'Productos con mayor aparición dentro del Top 3 favorito de los clientes')
            top = vista[PROD_COLS].stack().value_counts().head(5).rename_axis('producto').reset_index(name='veces')
            graf4 = alt.Chart(top).mark_bar(color=color_seg, cornerRadiusEnd=4).encode(
                y=alt.Y('producto:N', sort='-x', title=None), x=alt.X('veces:Q', title='Clientes'),
                tooltip=[alt.Tooltip('producto:N', title='Producto'),
                         alt.Tooltip('veces:Q', title='Clientes', format=',')])
            with st.container(key="bottom_g4"):
                st.altair_chart(estilo(graf4), width="stretch")

    # ---------- Detalle por cliente (respeta segmento, subcategoría y zona) ----------
    st.write('')
    with st.expander(f"Ver detalle por cliente · {len(vista):,} clientes", icon=":material/table_view:"):
        cols_det = {'cliente_id': 'ID cliente', 'segmento': 'Segmento', 'zona': 'Zona',
                    'gasto_total': 'Gasto total ($)', 'num_transacciones': 'Compras',
                    'recencia_dias': 'Días desde la última compra',
                    'producto_1': 'Recomendación 1', 'producto_2': 'Recomendación 2', 'producto_3': 'Recomendación 3',
                    'campana': 'Campaña'}
        det_ml = vista[[c for c in cols_det if c in vista.columns]].sort_values('gasto_total', ascending=False)
        st.dataframe(
            det_ml, hide_index=True, width="stretch",
            column_config={
                **{c: n for c, n in cols_det.items() if c in det_ml.columns},
                'cliente_id': st.column_config.TextColumn('ID cliente'),
                'gasto_total': st.column_config.NumberColumn('Gasto total ($)', format='accounting'),
                'num_transacciones': st.column_config.NumberColumn('Compras', format='accounting', step=1),
                'recencia_dias': st.column_config.NumberColumn('Días desde la última compra', format='%.1f'),
            },
        )
        # CSV con formato legible (comas de miles y signo de dólar)
        det_ml_csv = det_ml.copy()
        det_ml_csv['gasto_total'] = det_ml_csv['gasto_total'].map(lambda v: f"${v:,.2f}")
        det_ml_csv['num_transacciones'] = det_ml_csv['num_transacciones'].map(lambda v: f"{v:,.0f}")
        det_ml_csv['recencia_dias'] = det_ml_csv['recencia_dias'].map(lambda v: f"{v:,.1f}")
        det_ml_csv = det_ml_csv.rename(columns=cols_det)
        nombre_csv = '_'.join(x.replace(' ', '-') for x in (seg, sub, zona))
        st.download_button("Descargar CSV", det_ml_csv.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"danustore_clientes_{nombre_csv}.csv",
                           mime="text/csv", icon=":material/download:", key="ml_csv")


def pestana_campanas(base, vista, seg, filtrado):
    color_seg = COLORES[seg]
    segs = ORDEN_SEG if seg == 'Todos' else [seg]
    n_por_seg = {s: int((base['segmento'] == s).sum()) for s in segs}

    # ---------- G5 · Campaña sugerida ----------
    with st.container(key="card_g5"):
        titulo('G5', 'Campaña sugerida', 'Acción comercial, KPI que busca mover e ingreso estimado de una ronda')
        if seg == 'Todos':
            filas, tot = [], [0, 0, 0.0, 0.0]
            for s in ORDEN_SEG:
                i_lo, i_hi, g_lo, g_hi = impacto(s, n_por_seg[s])
                tot = [tot[0] + i_lo, tot[1] + i_hi, tot[2] + g_lo, tot[3] + g_hi]
                antes, despues, _, _ = IMPACTO[s]['mueve']
                iconos = ''.join(f'<span class="ico" title="{n}">{i}</span>' for i, n in CONTACTO[s])
                filas.append(
                    f'<tr><td><span class="pill" style="background:{COLORES[s]}">{s}</span></td>'
                    f'<td><b>{CAMPANAS[s][0]}</b></td>'
                    f'<td>{CAMPANAS[s][2]}<br><small>{antes} → <em>{despues}</em></small></td>'
                    f'<td class="r">{n_por_seg[s]:,}</td><td class="r">{i_lo:,} – {i_hi:,}</td>'
                    f'<td class="r"><b>{money_corto(g_lo)} – {money_corto(g_hi)}</b></td>'
                    f'<td><div class="contacto" style="--accent:{COLORES[s]};margin:0">{iconos}</div></td></tr>')
            # 1) Resumen de una ronda completa de campañas
            r1, r2, r3 = st.columns(3, gap="medium")
            kpi(r1, 'Clientes impactados (total)', f'{tot[0]:,} – {tot[1]:,}', 'Una ronda de campañas',
                accent=NAVY, icon='🎯', size='1.6rem')
            kpi(r2, 'Ingreso adicional (total)', f'{money_corto(tot[2])} – {money_corto(tot[3])}',
                'Suma de los cuatro segmentos', accent=GREEN, icon='💰', size='1.6rem')
            kpi(r3, '% de las ventas 2025', PCT_VENTAS_2025 if not filtrado else '—',
                'Base completa de clientes' if not filtrado else 'Solo disponible sin filtros de zona o subcategoría',
                accent=AQUA, icon='📊', size='1.6rem')
            st.write('')
            # 2) Tabla por segmento
            st.markdown(
                '<div class="tcamp-wrap"><table class="tcamp"><thead><tr><th>Segmento</th><th>Campaña</th><th>KPI que mueve</th>'
                '<th class="r">Clientes</th><th class="r">Clientes impactados</th><th class="r">Ingreso estimado</th>'
                '<th>Contacto</th></tr></thead><tbody>' + ''.join(filas) + '</tbody></table></div>',
                unsafe_allow_html=True)
        else:
            nombre, detalle, kpi_obj = CAMPANAS[seg]
            i_lo, i_hi, g_lo, g_hi = impacto(seg, len(vista))
            a, b, c = st.columns(3, gap="medium")
            # 1) Clientes a contactar
            iconos = ''.join(f'<span class="ico" title="{n}">{i}</span>' for i, n in CONTACTO[seg])
            kpi(a, 'Clientes a contactar', f'{len(vista):,}',
                f'<div class="contacto"><span>Medio de contacto</span>{iconos}</div>',
                accent=color_seg, icon='📣', size='1.6rem')
            # 2) KPI que mueve: valor esperado + variación vs. el valor actual
            antes, despues, v_antes, v_desp = IMPACTO[seg]['mueve']
            chip, kind = chip_rango(v_antes, v_desp)
            kpi(b, f'KPI que mueve · {kpi_obj}', despues, f'Actual: <b>{antes}</b> · esperado tras la campaña',
                accent=VIOLET, icon='📈', chip=chip, chip_kind=kind, size='1.6rem')
            # 3) Ingreso estimado
            kpi(c, 'Ingreso estimado', f'{money_corto(g_lo)} – {money_corto(g_hi)}',
                f'<b>{i_lo:,} – {i_hi:,}</b> clientes impactados · conversión {IMPACTO[seg]["tasa"]}',
                accent=GREEN, icon='💰', size='1.6rem')
            st.write('')
            # La campaña recomendada va debajo de los recuadros
            st.markdown(f'<div class="camp" style="background:{FONDOS[seg]};--accent:{color_seg};margin-bottom:0">'
                        f'<div class="seg">Campaña recomendada · {seg}</div><div class="nombre">{nombre}</div>'
                        f'<div class="det">{detalle}</div></div>', unsafe_allow_html=True)
        st.write('')
        st.caption('Estimaciones con tasas de conversión típicas por canal (3% – 12%); '
                   'deben validarse con una prueba piloto.'
                   + (' El cambio del KPI corresponde al segmento completo.' if seg != 'Todos' else ''))
    st.write('')

    # ---------- G6 · Proyección del ingreso en el tiempo ----------
    with st.container(key="card_g6"):
        titulo('G6', 'Proyección del ingreso adicional',
               'Cuánto se ganaría según la frecuencia de las campañas y el periodo que quieras ver')
        c1, c2, c3, c4 = st.columns([1.5, 1, 1.3, 1.3], gap="medium")
        frecuencia = c1.segmented_control("Frecuencia de campañas", list(FRECUENCIAS), default="Trimestral",
                                          key="proy_frec") or "Trimestral"
        inicio = c2.selectbox("Primera ronda", list(MESES), format_func=lambda m: MESES[m], key="proy_inicio")
        escenario = c3.segmented_control("Escenario", ["Conservador", "Medio", "Optimista"], default="Medio",
                                         key="proy_esc") or "Medio"
        vista_t = c4.segmented_control("Ver", ["Año", "Trimestre", "Mes"], default="Año",
                                       key="proy_ver") or "Año"
        if vista_t == "Trimestre":
            q = st.selectbox("Trimestre", list(TRIMESTRES), key="proy_q")
            meses_sel = TRIMESTRES[q]
            etiqueta = q
        elif vista_t == "Mes":
            m_sel = st.selectbox("Mes", list(MESES), format_func=lambda m: MESES[m], key="proy_mes")
            meses_sel = [m_sel]
            etiqueta = MESES[m_sel]
        else:
            meses_sel = list(range(1, 13))
            etiqueta = "Año completo"

        # Estacionalidad: cada ronda rinde según el peso de su mes en las ventas del año de referencia
        df_v = ventas_historicas()
        if df_v is not None and not df_v.empty:
            anio_ref, vm = ventas_por_mes(df_v, str(st.session_state.get("_rutas")))
            idx = (vm / vm.mean()).to_dict() if vm.mean() else {m: 1.0 for m in range(1, 13)}
        else:
            anio_ref, vm, idx = None, None, {m: 1.0 for m in range(1, 13)}

        paso = FRECUENCIAS[frecuencia]
        rondas = list(range(inicio, 13, paso))
        filas = []
        for m in range(1, 13):
            for s in segs:
                i_lo, i_hi, g_lo, g_hi = impacto(s, n_por_seg[s])
                hay = m in rondas
                f = idx.get(m, 1.0) if hay else 0.0
                g_esc = {"Conservador": g_lo, "Medio": (g_lo + g_hi) / 2, "Optimista": g_hi}[escenario]
                filas.append({'mes': m, 'Mes': MESES[m], 'segmento': s,
                              'ingreso': g_esc * f, 'lo': g_lo * f, 'hi': g_hi * f,
                              'imp_lo': i_lo if hay else 0, 'imp_hi': i_hi if hay else 0,
                              'en_periodo': m in meses_sel})
        proy = pd.DataFrame(filas)
        per = proy[proy['en_periodo']]
        n_rondas = len([m for m in rondas if m in meses_sel])

        # KPIs del periodo
        st.write('')
        p1, p2, p3 = st.columns(3, gap="medium")
        kpi(p1, f'Ingreso estimado · {etiqueta}', money_corto(per['ingreso'].sum()),
            f'Rango: <b>{money_corto(per["lo"].sum())} – {money_corto(per["hi"].sum())}</b> · escenario {escenario.lower()}',
            accent=GREEN, icon='💰', size='1.6rem')
        kpi(p2, 'Rondas de campaña en el periodo', f'{n_rondas}',
            f'<b>{int(per["imp_lo"].sum()):,} – {int(per["imp_hi"].sum()):,}</b> compras adicionales estimadas',
            accent=NAVY, icon='📅', size='1.6rem')
        if vm is not None and vm[meses_sel].sum() > 0:
            pct = per['ingreso'].sum() / vm[meses_sel].sum()
            kpi(p3, '% de las ventas del periodo', f'{pct:.2%}',
                f'Ventas de {anio_ref} en ese periodo: {money(float(vm[meses_sel].sum()))}',
                accent=AQUA, icon='📊', size='1.6rem')
        else:
            kpi(p3, '% de las ventas del periodo', '—', 'Sin archivo de ventas para comparar',
                accent=AQUA, icon='📊', size='1.6rem')
        st.write('')

        # Gráficas: por mes (apilado por segmento) | por segmento (rango)
        v1, v2 = st.columns([1.7, 1], gap="medium")
        colores = alt.Scale(domain=segs, range=[COLORES[s] for s in segs])
        with v1:
            st.markdown('<p class="titulo-g">Ingreso estimado por mes</p>'
                        '<p class="sub-g">Las barras resaltadas son el periodo seleccionado</p>', unsafe_allow_html=True)
            g_mes = alt.Chart(proy).mark_bar(cornerRadiusEnd=3).encode(
                x=alt.X('Mes:N', sort=list(MESES.values()), title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y('sum(ingreso):Q', title='Ingreso adicional (USD)', axis=alt.Axis(format='$~s')),
                color=alt.Color('segmento:N', scale=colores, sort=segs),
                order=alt.Order('segmento:N'),
                opacity=alt.condition(alt.datum.en_periodo, alt.value(1), alt.value(0.25)),
                tooltip=[alt.Tooltip('Mes:N'), alt.Tooltip('segmento:N', title='Segmento'),
                         alt.Tooltip('ingreso:Q', title=f'Ingreso ({escenario.lower()})', format='$,.0f'),
                         alt.Tooltip('lo:Q', title='Mínimo', format='$,.0f'),
                         alt.Tooltip('hi:Q', title='Máximo', format='$,.0f')])
            st.altair_chart(estilo(g_mes, 260), width="stretch")
        with v2:
            st.markdown(f'<p class="titulo-g">Ingreso por segmento · {etiqueta}</p>'
                        '<p class="sub-g">Punto = escenario elegido · línea = rango mínimo–máximo</p>', unsafe_allow_html=True)
            por_seg = per.groupby('segmento', as_index=False)[['ingreso', 'lo', 'hi']].sum()
            rango = alt.Chart(por_seg).mark_rule(strokeWidth=10, opacity=0.35, strokeCap='round').encode(
                y=alt.Y('segmento:N', sort=segs, title=None), x=alt.X('lo:Q', title='USD', axis=alt.Axis(format='$~s')),
                x2='hi:Q', color=alt.Color('segmento:N', scale=colores, legend=None))
            punto = alt.Chart(por_seg).mark_point(filled=True, size=160, opacity=1, stroke='white', strokeWidth=2).encode(
                y=alt.Y('segmento:N', sort=segs), x='ingreso:Q',
                color=alt.Color('segmento:N', scale=colores, legend=None),
                tooltip=[alt.Tooltip('segmento:N', title='Segmento'),
                         alt.Tooltip('ingreso:Q', title=f'Ingreso ({escenario.lower()})', format='$,.0f'),
                         alt.Tooltip('lo:Q', title='Mínimo', format='$,.0f'),
                         alt.Tooltip('hi:Q', title='Máximo', format='$,.0f')])
            st.altair_chart(estilo(rango + punto, 230), width="stretch")
        st.caption('Supuestos: cada ronda rinde lo mismo que la estimación de una ronda (sin desgaste por repetición), '
                   + (f'ajustada por la estacionalidad de las ventas de {anio_ref}. ' if anio_ref else 'sin ajuste estacional. ')
                   + 'Es un escenario ilustrativo: hay que validarlo con una prueba piloto.')


# ============================================================================
# SECCIÓN 3 · CONSULTA DE UN CLIENTE
# ============================================================================
def cliente_azar(ids):
    st.session_state['cli_id'] = str(pd.Series(ids).sample(1).iloc[0])


def dashboard_cliente():
    datos = cargar_recomendaciones()
    section_header("Consulta individual", "Perfil del cliente")
    st.write("")

    with st.container(key="card_buscar"):
        titulo('C1', 'Consultar un cliente', 'Escribe el ID para ver su perfil, sus recomendaciones y su campaña')
        b1, b2 = st.columns([4, 1], vertical_alignment="bottom")
        cid = b1.text_input('ID de cliente', placeholder='Ej. 10234', key='cli_id', label_visibility='collapsed')
        b2.button('Cliente al azar', icon=':material/shuffle:', width='stretch',
                  on_click=cliente_azar, args=(datos['cliente_id'].tolist(),))
    st.write('')

    if not cid:
        st.markdown('<div class="vacio">🔎 Escribe un ID de cliente (o usa <b>Cliente al azar</b>) para ver su perfil.</div>',
                    unsafe_allow_html=True)
        return
    fila = datos[datos['cliente_id'].astype(str) == cid.strip()]
    if fila.empty:
        st.info('Cliente sin historial: se le recomiendan los productos más vendidos.')
        return

    r = fila.iloc[0]
    s = r['segmento']
    color_r = COLORES.get(s, NAVY)
    del_seg = datos[datos['segmento'] == s]

    # Categoría favorita (base de clientes), si está disponible
    fav = ''
    ruta_cli = st.session_state.get("_rutas", (RUTA_VENTAS, RUTA_CLIENTES, RUTA_CATALOGO))[1]
    if os.path.exists(ruta_cli):
        try:
            cl = load_clients(ruta_cli)
            key = r['cliente_id'] if r['cliente_id'] in cl.index else str(r['cliente_id'])
            if key in cl.index:
                fav = f"{cl.loc[key, 'categoria_favorita']} · {cl.loc[key, 'subcategoria_favorita']}"
        except Exception:
            pass

    # ---------- Encabezado del cliente ----------
    datos_ficha = [f'<span>Zona: <b>{r.get("zona", "Sin dato")}</b></span>',
                   f'<span>Confianza del segmento: <b>{r["prob_segmento"]:.0%}</b></span>']
    if fav:
        datos_ficha.append(f'<span>Categoría favorita: <b>{fav}</b></span>')
    if 'atipico' in r and int(r['atipico']) == 1:
        datos_ficha.append('<span>⚠️ <b>Cliente atípico</b></span>')
    st.markdown(f'<div class="camp" style="background:{FONDOS.get(s, "#EEF1F5")};--accent:{color_r};margin-bottom:0">'
                f'<div class="seg">{s}</div><div class="nombre">Cliente {r["cliente_id"]}</div>'
                f'<div class="ficha-cli">{"".join(datos_ficha)}</div></div>', unsafe_allow_html=True)
    st.write('')

    # ---------- KPIs del cliente vs. su segmento ----------
    ticket = r['gasto_total'] / r['num_transacciones'] if r['num_transacciones'] else 0
    ticket_seg = (del_seg['gasto_total'] / del_seg['num_transacciones'].replace(0, pd.NA)).mean()
    pctl = (del_seg['gasto_total'] < r['gasto_total']).mean()
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    chip, kind = chip_vs(r['gasto_total'], del_seg['gasto_total'].mean())
    kpi(k1, 'Gasto total', f'${r["gasto_total"]:,.0f}', f'Gasta más que el {pctl:.0%} de su segmento',
        accent=color_r, icon='💰', chip=chip, chip_kind=kind, size='1.6rem')
    chip, kind = chip_vs(r['num_transacciones'], del_seg['num_transacciones'].mean())
    kpi(k2, 'Compras', f'{r["num_transacciones"]:,.0f}', f'Promedio {s}: {del_seg["num_transacciones"].mean():,.1f}',
        accent=BLUE, icon='🛒', chip=chip, chip_kind=kind, size='1.6rem')
    chip, kind = chip_vs(r['recencia_dias'], del_seg['recencia_dias'].mean(), menor_es_mejor=True)
    kpi(k3, 'Días desde la última compra', f'{r["recencia_dias"]:,.0f}', f'Promedio {s}: {del_seg["recencia_dias"].mean():,.1f}',
        accent=ORANGE, icon='🕒', chip=chip, chip_kind=kind, size='1.6rem')
    chip, kind = chip_vs(ticket, ticket_seg)
    kpi(k4, 'Ticket promedio', f'${ticket:,.2f}', f'Promedio {s}: ${ticket_seg:,.2f}',
        accent=VIOLET, icon='🎫', chip=chip, chip_kind=kind, size='1.6rem')
    st.write('')

    # ---------- C2 comparación | C3 historial ----------
    a, b = st.columns([1, 1.4], gap="medium")
    with a:
        with st.container(key="card_c2"):
            titulo('C2', '¿Cómo se compara?', f'Índice: 100 = cliente promedio de DanuStore · cliente vs. promedio {s}')
            vars_ = {'Días desde la última compra': 'recencia_dias', 'Número de compras': 'num_transacciones', 'Gasto total': 'gasto_total'}
            fmt = {'recencia_dias': lambda v: f'{v:,.1f} días', 'num_transacciones': lambda v: f'{v:,.1f} compras',
                   'gasto_total': lambda v: f'${v:,.0f} USD'}
            comp = pd.DataFrame(
                [{'variable': n, 'quien': 'Este cliente', 'indice': r[c] / datos[c].mean() * 100, 'valor': fmt[c](r[c])}
                 for n, c in vars_.items()] +
                [{'variable': n, 'quien': f'Promedio {s}', 'indice': del_seg[c].mean() / datos[c].mean() * 100,
                  'valor': fmt[c](del_seg[c].mean())} for n, c in vars_.items()])
            orden = ['Este cliente', f'Promedio {s}']
            barras = alt.Chart(comp).mark_bar(cornerRadiusEnd=4).encode(
                y=alt.Y('variable:N', title=None, sort=list(vars_),
                        axis=alt.Axis(labelExpr="datum.label == 'Días desde la última compra' ? ['Días desde la', 'última compra']"
                                                " : datum.label == 'Número de compras' ? ['Número de', 'compras']"
                                                " : datum.label", labelLineHeight=15)),
                yOffset=alt.YOffset('quien:N', sort=orden),
                x=alt.X('indice:Q', title='Índice'),
                color=alt.Color('quien:N', sort=orden, scale=alt.Scale(domain=orden, range=[color_r, TONO_CLARO.get(s, GRID)])),
                tooltip=[alt.Tooltip('quien:N', title=' '), alt.Tooltip('variable:N', title='Variable'),
                         alt.Tooltip('valor:N', title='Valor'), alt.Tooltip('indice:Q', title='Índice', format='.0f')])
            regla = alt.Chart(pd.DataFrame({'x': [100]})).mark_rule(color=INK_3, strokeDash=[4, 3]).encode(x='x:Q')
            with st.container(key="bottom_c2"):
                st.altair_chart(estilo(barras + regla, 230), width="stretch")

    with b:
        with st.container(key="card_c3"):
            titulo('C3', 'Historial de compras', 'Ventas del cliente por mes (USD)')
            df_v = ventas_historicas()
            hist = None
            if df_v is not None and not df_v.empty:
                if pd.api.types.is_numeric_dtype(df_v['client_id']):
                    clave = pd.to_numeric(str(r['cliente_id']), errors='coerce')
                    mask = df_v['client_id'] == clave
                else:
                    mask = df_v['client_id'].astype(str) == str(r['cliente_id'])
                propio = df_v[mask]
                if not propio.empty:
                    hist = (propio.groupby(['year', 'month'])
                            .agg(ventas=('sales_amount', 'sum'), compras=('tid', 'nunique'), unidades=('units_sold', 'sum'))
                            .reset_index())
                    hist['fecha'] = pd.to_datetime(dict(year=hist['year'], month=hist['month'], day=1))
                    # meses sin compra en cero, para ver los huecos
                    rango = pd.date_range(f"{int(df_v['year'].min())}-01-01",
                                          f"{int(df_v['year'].max())}-12-01", freq='MS')
                    hist = hist.set_index('fecha').reindex(rango, fill_value=0).rename_axis('fecha').reset_index()
            with st.container(key="bottom_c3"):
                if hist is None:
                    st.info('No encontré compras de este cliente en el archivo de ventas '
                            '(revisa *Fuentes de datos* en la sección Descriptivo).')
                else:
                    st.markdown(f'<div class="leyenda"><span>Total: <b>{money(float(hist["ventas"].sum()))}</b></span>'
                                f'<span>Compras: <b>{int(hist["compras"].sum()):,}</b></span>'
                                f'<span>Unidades: <b>{int(hist["unidades"].sum()):,}</b></span></div>',
                                unsafe_allow_html=True)
                    g_hist = alt.Chart(hist).mark_bar(color=color_r, cornerRadiusEnd=3).encode(
                        x=alt.X('yearmonth(fecha):T', title=None, axis=alt.Axis(format='%b %y', labelAngle=0)),
                        y=alt.Y('ventas:Q', title='USD', axis=alt.Axis(format='$~s')),
                        tooltip=[alt.Tooltip('yearmonth(fecha):T', title='Mes', format='%B %Y'),
                                 alt.Tooltip('ventas:Q', title='Ventas', format='$,.2f'),
                                 alt.Tooltip('compras:Q', title='Compras'),
                                 alt.Tooltip('unidades:Q', title='Unidades')])
                    st.altair_chart(estilo(g_hist, 200), width="stretch")
    st.write('')

    # ---------- C4 recomendaciones | C5 campaña ----------
    c, d = st.columns([1, 1.4], gap="medium")
    with c:
        with st.container(key="card_c4"):
            titulo('C4', 'Productos recomendados', 'Top 3 del modelo y una subcategoría nueva para ampliar su canasta')
            nueva, sugerida = nueva_categoria(r, datos, PROD_COLS)
            prods = ''.join(f'<div><i>{k}</i>{r[col]}</div>' for k, col in enumerate(PROD_COLS, 1))
            nota = ('<small>Lo más recomendado en su segmento de una subcategoría que no está en su Top 3</small>'
                    if sugerida else '<small>Subcategoría que todavía no compra</small>')
            st.markdown(f'<div class="prod-grande" style="--accent:{color_r}">{prods}'
                        f'<div style="background:#E6F6EC"><i style="background:{GREEN}">+</i>'
                        f'<span>{nueva}{nota}</span></div></div>', unsafe_allow_html=True)
    with d:
        with st.container(key="card_c5"):
            titulo('C5', 'Campaña que le corresponde', 'Acción comercial, canal de contacto y KPI que busca mover')
            if s in CAMPANAS:
                nombre, detalle, kpi_obj = CAMPANAS[s]
                antes, despues, v_antes, v_desp = IMPACTO[s]['mueve']
                chip, kind = chip_rango(v_antes, v_desp)
                st.markdown(f'<div class="camp" style="background:{FONDOS[s]};--accent:{color_r}">'
                            f'<div class="seg">{s}</div><div class="nombre">{nombre}</div>'
                            f'<div class="det">{detalle}</div></div>', unsafe_allow_html=True)
                x1, x2 = st.columns(2, gap="medium")
                iconos = ''.join(f'<span class="ico" title="{n}">{i}</span>' for i, n in CONTACTO[s])
                kpi(x1, 'Medio de contacto', ' · '.join(n.split(' ')[0] for _, n in CONTACTO[s]),
                    f'<div class="contacto">{iconos}</div>', accent=color_r, icon='📣', size='1.15rem')
                kpi(x2, f'KPI que mueve · {kpi_obj}', despues, f'Actual del segmento: <b>{antes}</b>',
                    accent=VIOLET, icon='📈', chip=chip, chip_kind=kind, size='1.4rem')
            else:
                st.markdown(f'<div class="ficha"><div>{r.get("campana", "Sin campaña")}</div></div>',
                            unsafe_allow_html=True)


# ============================================================================
# PÁGINA: MARCA + NAVEGACIÓN ENTRE SECCIONES
# ============================================================================
brand_banner()

SECCIONES = ["📊 Descriptivo", "🎯 Recomendaciones", "👤 Cliente"]
if st.session_state.get("seccion") not in SECCIONES + [None]:
    del st.session_state["seccion"]          # por si quedó guardado el nombre anterior de la sección
with st.sidebar:
    st.markdown("### Dashboard")
    seccion = st.segmented_control("Dashboard", SECCIONES, default=SECCIONES[0], key="seccion",
                                   label_visibility="collapsed") or SECCIONES[0]

if seccion == SECCIONES[0]:
    dashboard_descriptivo()
elif seccion == SECCIONES[1]:
    dashboard_ml()
else:
    dashboard_cliente()

st.markdown(f'<p style="text-align:center;color:{INK_3};font-size:.75rem;margin-top:1.5rem">'
            f'DanuStore · Equipo 3 · Atlantic Data Consulting</p>', unsafe_allow_html=True)