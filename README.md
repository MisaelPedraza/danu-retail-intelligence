# Danu Retail Intelligence

**Retail analytics, customer segmentation and personalized product recommendations**

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/ML-GMM%20%7C%20SVD-blue)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://danu-retail-intelligence-dashboard.streamlit.app/)

> 🏆 **First place — Data Analytics & AI Challenge, Tecnológico de Monterrey (December 2026).** Our team was recognized for the best dashboard integrating the technical solution with a business-oriented perspective.

## Project overview

Developed during a 15-week Data Analytics and AI concentration, in collaboration with Danu Analítica as the educational industry partner. The DanuStore fashion retail case focused on converting transactional data into actionable customer intelligence: improving average order value, product variety and purchase recurrence through personalized recommendations and targeted campaigns.

| Dataset scope | Project scale |
| --- | ---: |
| Transaction records analyzed | 2.2M+ |
| Customer profiles | 44,981 |
| Products | 130 |
| Customer segments | 4 |

These figures describe the analytical project scope, not necessarily the exact population in every temporal evaluation.

## Solution architecture

```mermaid
flowchart TD
    A["Retail sales and product data"] --> B["Cleaning and integration"]
    B --> C["RFM feature engineering"]
    B --> D["Customer-product interactions"]
    C --> E["GMM segmentation"]
    D --> F["SVD and alternative recommenders"]
    E --> F
    F --> G["Temporal evaluation and model selection"]
    G --> H["Top-3 recommendations and new category"]
    E --> I["Segment-specific campaigns"]
    H --> J["Recommendation CSV"]
    I --> J
    B --> K["Streamlit dashboard"]
    J --> K
    K --> L["Business decision support"]
```

The dashboard consumes exported recommendations rather than training a machine learning model during each user interaction.

## Data engineering and analysis

- Integrate and standardize sales, customer, product and inventory sources.
- Clean inconsistent data types, dates and transaction records.
- Construct customer-level features and analyze purchase patterns, correlations and commercial indicators.
- Build customer-product interaction matrices from purchase frequency, applying log transformation.

## Customer segmentation

Gaussian Mixture Models (GMM) classify customers using standardized RFM features: recency, frequency and monetary value. The main notebook evaluates component count, covariance type and clustering stability using BIC, silhouette, adjusted Rand index and complementary metrics.

| Segment | Suggested business action | Target KPI |
| --- | --- | --- |
| VIP | Exclusive launches and product previews | Average order value |
| Regular | Cross-selling into unexplored categories | Product variety |
| Occasional | Second-purchase incentives | Purchase recurrence |
| Inactive | Reactivation campaigns | Purchase recurrence |

DBSCAN is also explored for outlier detection.

## Recommendation system

The project explores collaborative filtering using **Truncated SVD**, which learns latent customer-product affinities. The hybrid variant combines normalized rank scores from SVD with product popularity within the customer's GMM segment:

`hybrid_score = (1 - alpha) * affinity_rank + alpha * segment_popularity_rank`

Both global and segment-specific SVD models are evaluated. The final evaluation notebook additionally compares EASE, item-based kNN, personal purchase history, EASE + history and a segment-specific model selection strategy, alongside popularity and random baselines.

The exported output contains three product recommendations per customer, a suggested product from a previously unpurchased category where available, and a targeted campaign with its associated business KPI.

## Model evaluation and results

The main evaluation notebook uses chronological holdouts instead of random train/test splits. Model inputs are built from transactions before each cutoff; purchases in the following 30 days serve as evaluation targets.

| Stage | Date |
| --- | --- |
| Hyperparameter tuning | April 25, 2025 |
| Model selection | May 25, 2025 |
| Held-out evaluation | June 24, July 24, August 23, September 22 and October 22, 2025 |

Evaluation includes Precision@3, Recall@3, F1@3, hit rate, customer-level ROC-AUC and lift against baselines. Results are computed among customers who purchased during the evaluation window. The notebook also includes paired Wilcoxon tests and segment-level comparisons.

The current dashboard source includes a configured aggregate Precision@3 of **6.73%** and a popularity baseline of **2.5%** (approximately **2.69×** the baseline). These are dashboard-configured figures, not independently reproduced results. The notebooks are stored without execution outputs; rerun the evaluation to verify the selected model, final metrics and segment-level results.

Offline recommendation accuracy is not evidence of realized revenue uplift. Campaign projections are estimates, and commercial impact would need prospective validation.

## Interactive dashboard

[🚀 Launch the live dashboard](https://danu-retail-intelligence-dashboard.streamlit.app/)

The Streamlit application integrates descriptive analytics, machine learning outputs, and actionable business strategies into a unified interactive experience.

### Sales Performance & Business Intelligence

Monitor commercial KPIs, monthly sales trends, revenue growth, and business target achievement through interactive filters and visualizations.

![Sales Performance Dashboard](assets/sales-dashboard.webp)

### Customer Segmentation & Product Recommendations

Explore customer segments, purchasing behavior, spending patterns, and personalized product recommendations generated by the machine learning pipeline.

![Customer Segmentation and Recommendations](assets/recommendations-dashboard.webp)

### Targeted Campaigns & Estimated Business Impact

Translate machine learning insights into segment-specific marketing campaigns, connecting personalized recommendations with business KPIs, estimated customer reach, and potential additional revenue.

![Targeted Campaigns Dashboard](assets/campaigns-dashboard.webp)

> Campaign impact and revenue projections are estimates, not observed commercial results.

## Technology stack

| Layer | Tools |
| --- | --- |
| Data processing | Python, pandas, NumPy |
| Machine learning | scikit-learn, SciPy |
| Statistical analysis | SciPy, statsmodels |
| Visualization | Streamlit, Plotly, Altair, Matplotlib, Seaborn |
| Development | Jupyter, Google Colab, Git, GitHub |

## Repository structure

```text
├── app.py                          # Streamlit dashboard
├── assets/                         # Dashboard screenshots
│   ├── sales-dashboard.webp
│   ├── recommendations-dashboard.webp
│   └── campaigns-dashboard.webp
├── data/                           # Dashboard input files
├── notebooks/
│   └── exploracion_y_preparacion/   # Data cleaning, transformation and EDA
├── ml/
│   └── SVD_Pipeline/
│       ├── 01_preparar_gmm.ipynb     # Modular GMM/SVD workflow
│       ├── Etapa_6_2_modelo_v3.ipynb # Model evaluation and export
│       └── src/
│           ├── data/               # Loading and cleaning
│           ├── features/           # RFM and interactions
│           ├── segmentation/       # GMM
│           ├── recommenders/       # SVD
│           └── evaluation/         # Recommendation metrics
├── .streamlit/config.toml
├── requirements.txt
├── ejecutar_windows.bat
├── ejecutar_mac.command
└── EQUIPO.md                       # Team contributions
```

## Getting started / Guía de ejecución

> **Reproducibility and data notice:** This is an academic prototype. The exploratory notebooks retain manual loading steps and Google Drive paths; an end-to-end run in a clean environment has not been verified. Some source files are not included. The repository currently contains versioned dashboard data; authorization and anonymization should be confirmed before further distribution. Do not publish confidential information.

The detailed execution guide below is retained in Spanish for the original project team.

### 1. Prepare the environment

Necesitas Git, Python 3.12 o 3.13 y acceso a los archivos fuente. Clona el repositorio y entra en él:

```bash
git clone https://github.com/MisaelPedraza/danu-retail-intelligence.git
cd danu-retail-intelligence
python -m venv .venv
```

Activa el entorno con `.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en macOS/Linux. Después instala las dependencias del dashboard y las utilizadas en los notebooks:

```bash
python -m pip install -r requirements.txt
python -m pip install jupyterlab numpy scipy scikit-learn matplotlib seaborn statsmodels
python -m jupyter lab
```

Los notebooks de exploración se escribieron para Google Colab y usan `google.colab`. Para ejecutarlos localmente, sustituye las celdas de montaje de Drive y carga de archivos por rutas locales. También puedes abrirlos en [Google Colab](https://colab.research.google.com/), conectar Drive y ajustar las rutas.

### 2. Data preparation

Reúne los archivos originales de clientes, ventas, productos e inventario. Los notebooks hacen referencia, entre otros, a `clientes.xlsx`, `sales.csv`, `sales_2024.csv`, `products.xlsx`, `inventory.xlsx` e `inventory_2024.xlsx`; no todos están incluidos en el repositorio. Colócalos en una ubicación accesible y ajusta las rutas de cada celda. Los nombres y columnas deben coincidir con los esperados por cada análisis.

En `notebooks/exploracion_y_preparacion/`, revisa y ejecuta las secciones relevantes en este orden:

1. `3_1_Selección_y_limpieza_de_datos.ipynb`: selección, revisión y limpieza de las fuentes.
2. `3_2_Construcción_y_transformación_de_datos.ipynb`: integración y transformación de variables; utiliza las fuentes y tablas intermedias indicadas en sus celdas.
3. `TI3002C_Etapa 4.1-Base de Datos_#3.ipynb`: preparación de la base para el análisis posterior; revisa la tabla intermedia que solicita.
4. `TI3002C_Etapa_4_2__3.ipynb` y `Copia_de_4_3_Correlaciones_(Avance_Evidencia_2).ipynb`: exploración y correlaciones sobre la base integrada.

Hay secciones elaboradas por distintos integrantes, con rutas y versiones de tablas diferentes. No ejecutes todas las celdas a ciegas: identifica la fuente y la salida de cada sección, adapta las rutas y confirma que las tablas intermedias existen. No está verificado que estos notebooks produzcan automáticamente todos los archivos del dashboard.

### 3. Train and evaluate the models

#### Main evaluation notebook

Abre `ml/SVD_Pipeline/Etapa_6_2_modelo_v3.ipynb` en Jupyter o Colab. Para la carga local, coloca en el directorio de trabajo del notebook uno o más archivos de ventas cuyo nombre contenga `sale` o `venta` y un catálogo cuyo nombre contenga `product`; el notebook busca CSV o Excel. La base integrada que empieza por `base_final` es opcional para la validación. En Colab puedes utilizar la carga de archivos de la segunda sección. Comprueba los nombres de las columnas y ejecuta las celdas en orden.

El notebook compara métodos, calcula segmentos y genera `recomendaciones_danustore.csv`. La última celda de descarga usa Colab; en Jupyter el archivo queda en el directorio de trabajo. Para usarlo en el dashboard, revisa su contenido y cópialo a `data/recomendaciones_danustore.csv`, conservando una copia del archivo anterior si la necesitas.

#### Modular GMM/SVD workflow

Como alternativa, `ml/SVD_Pipeline/01_preparar_gmm.ipynb` usa las funciones de `src/`. Ejecuta el notebook con `ml/SVD_Pipeline/` como directorio de trabajo y coloca las entradas esperadas en `data/raw/sales_2024.csv`, `data/raw/sales.csv` y `data/raw/products.csv`, o adapta sus rutas y formatos en la primera celda de carga. Este flujo exporta un archivo Excel de recomendaciones; no se ha verificado su equivalencia con el CSV requerido por el dashboard.

### 4. Run the dashboard locally

Con el entorno activado, desde la raíz del repositorio:

```bash
python -m streamlit run app.py
```

Abre la dirección que muestre la terminal, normalmente http://localhost:8501. Para detenerlo, usa `Ctrl+C`. Como alternativa, ejecuta `ejecutar_windows.bat` en Windows o `bash ejecutar_mac.command` en macOS.

El dashboard busca en `data/` las ventas `df_sales2024_limpio.csv` y `sales.csv`, la base `base_final_final_final.csv` y las recomendaciones `recomendaciones_danustore.csv`; para algunas funciones también utiliza `clientes.xlsx`. Revisa los archivos y nombres esperados en `app.py` antes de reemplazarlos. La sección de recomendaciones también permite cargar el CSV desde la interfaz.

### 5. Deploy to Streamlit Community Cloud

1. Comprueba el dashboard localmente y sube a GitHub la versión autorizada de `app.py`, `requirements.txt` y los datos que la aplicación necesite. El servidor no puede leer los archivos que solo están en tu computadora. No subas datos confidenciales a un repositorio público.
2. Entra en [Streamlit Community Cloud](https://share.streamlit.io/) y conecta la cuenta de GitHub con acceso al repositorio.
3. Selecciona **Create app**, indica que ya tienes una aplicación y elige `MisaelPedraza/danu-retail-intelligence`, la rama que quieras desplegar y `app.py` como archivo principal.
4. En las opciones avanzadas, selecciona una versión de Python compatible con la probada localmente y configura los secretos solo si la aplicación los necesita. Pulsa **Deploy**.
5. Revisa los registros si falla el despliegue y verifica las páginas y datos en la URL generada. Los cambios posteriores en la rama desplegada se reflejan en la aplicación.

Consulta la [guía oficial de despliegue](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) y la [guía de dependencias](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies).



## Team and individual contributions

Created collaboratively by Génesis Vázquez, Misael Pedraza, Baruch Aviles, Julián Stanis and Alfredo Arriaga Morales.

**Misael Pedraza — Project Manager & Recommendation System Developer:** Led project planning, coordination, and progress tracking, ensuring alignment between technical development and business objectives. Developed and optimized the SVD-based recommendation system, combining purchase history with segment-level product popularity. Evaluated model performance and compared configurations to improve recommendation quality.

See [team contributions](EQUIPO.md) for the full division of work.

## Project status and limitations

- Academic proof of concept, not a production deployment.
- Full pipeline requires the appropriate input datasets and manual execution of some notebook cells.
- Dashboard dependencies are listed in `requirements.txt`; additional training dependencies are described above.
- No live commercial A/B test or independently reproduced final model evaluation is claimed.
- Confirm data-sharing permissions and anonymization before redistributing source datasets or dashboard screenshots.
