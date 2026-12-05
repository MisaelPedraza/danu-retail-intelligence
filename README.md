# DANU: segmentación y recomendaciones de clientes

Proyecto de limpieza y exploración de datos, segmentación, recomendaciones y visualización en Streamlit.

> **Estado del flujo:** los notebooks conservan el trabajo exploratorio original. Algunos contienen rutas de Google Drive, cargas manuales y análisis alternativos; no existe un comando que ejecute todo de principio a fin. Es necesario revisar las celdas y adaptar las rutas y archivos de entrada. El flujo completo aún no se ha validado en un entorno nuevo.

## Estructura

```text
├── app.py                           # Dashboard Streamlit
├── data/                            # Archivos usados por el dashboard
├── notebooks/exploracion_y_preparacion/  # Limpieza, transformación y análisis
├── ml/SVD_Pipeline/
│   ├── src/                         # Funciones de preparación, GMM, SVD y evaluación
│   ├── 01_preparar_gmm.ipynb        # Flujo modular y exportación a Excel
│   └── Etapa_6_2_modelo_v3.ipynb    # Evaluación y exportación para el dashboard
└── requirements.txt                 # Dependencias del dashboard
```

Los notebooks se incluyen sin salidas guardadas. No publiques datos confidenciales, contraseñas ni llaves. `datos_locales/` y los datos del pipeline están excluidos de Git y no aparecen automáticamente al clonar. La carpeta `data/` del dashboard ya contiene archivos versionados: comprueba que exista autorización para compartirlos antes de publicar cambios.

## 1. Preparar el entorno

Necesitas Git, Python 3.12 o 3.13 y acceso a los archivos fuente. Clona el repositorio y entra en él:

```bash
git clone https://github.com/MisaelPedraza/danu-customer-segmentation.git
cd danu-customer-segmentation
python -m venv .venv
```

Activa el entorno con `.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en macOS/Linux. Después instala las dependencias del dashboard y las utilizadas en los notebooks:

```bash
python -m pip install -r requirements.txt
python -m pip install jupyterlab numpy scipy scikit-learn matplotlib seaborn statsmodels
python -m jupyter lab
```

Los notebooks de exploración se escribieron para Google Colab y usan `google.colab`. Para ejecutarlos localmente, sustituye las celdas de montaje de Drive y carga de archivos por rutas locales. También puedes abrirlos en [Google Colab](https://colab.research.google.com/), conectar Drive y ajustar las rutas.

## 2. Limpieza y preparación de datos

Reúne los archivos originales de clientes, ventas, productos e inventario. Los notebooks hacen referencia, entre otros, a `clientes.xlsx`, `sales.csv`, `sales_2024.csv`, `products.xlsx`, `inventory.xlsx` e `inventory_2024.xlsx`; no todos están incluidos en el repositorio. Colócalos en una ubicación accesible y ajusta las rutas de cada celda. Los nombres y columnas deben coincidir con los esperados por cada análisis.

En `notebooks/exploracion_y_preparacion/`, revisa y ejecuta las secciones relevantes en este orden:

1. `3_1_Selección_y_limpieza_de_datos.ipynb`: selección, revisión y limpieza de las fuentes.
2. `3_2_Construcción_y_transformación_de_datos.ipynb`: integración y transformación de variables; utiliza las fuentes y tablas intermedias indicadas en sus celdas.
3. `TI3002C_Etapa 4.1-Base de Datos_#3.ipynb`: preparación de la base para el análisis posterior; revisa la tabla intermedia que solicita.
4. `TI3002C_Etapa_4_2__3.ipynb` y `Copia_de_4_3_Correlaciones_(Avance_Evidencia_2).ipynb`: exploración y correlaciones sobre la base integrada.

Hay secciones elaboradas por distintos integrantes, con rutas y versiones de tablas diferentes. No ejecutes todas las celdas a ciegas: identifica la fuente y la salida de cada sección, adapta las rutas y confirma que las tablas intermedias existen. No está verificado que estos notebooks produzcan automáticamente todos los archivos del dashboard.

## 3. Segmentación y recomendaciones

### Modelo y archivo para el dashboard

Abre `ml/SVD_Pipeline/Etapa_6_2_modelo_v3.ipynb` en Jupyter o Colab. Para la carga local, coloca en el directorio de trabajo del notebook uno o más archivos de ventas cuyo nombre contenga `sale` o `venta` y un catálogo cuyo nombre contenga `product`; el notebook busca CSV o Excel. La base integrada que empieza por `base_final` es opcional para la validación. En Colab puedes utilizar la carga de archivos de la segunda sección. Comprueba los nombres de las columnas y ejecuta las celdas en orden.

El notebook compara métodos, calcula segmentos y genera `recomendaciones_danustore.csv`. La última celda de descarga usa Colab; en Jupyter el archivo queda en el directorio de trabajo. Para usarlo en el dashboard, revisa su contenido y cópialo a `data/recomendaciones_danustore.csv`, conservando una copia del archivo anterior si la necesitas.

### Flujo modular GMM y SVD

Como alternativa, `ml/SVD_Pipeline/01_preparar_gmm.ipynb` usa las funciones de `src/`. Ejecuta el notebook con `ml/SVD_Pipeline/` como directorio de trabajo y coloca las entradas esperadas en `data/raw/sales_2024.csv`, `data/raw/sales.csv` y `data/raw/products.csv`, o adapta sus rutas y formatos en la primera celda de carga. Este flujo exporta un archivo Excel de recomendaciones; no se ha verificado su equivalencia con el CSV requerido por el dashboard.

## 4. Ejecutar el dashboard localmente

Con el entorno activado, desde la raíz del repositorio:

```bash
python -m streamlit run app.py
```

Abre la dirección que muestre la terminal, normalmente http://localhost:8501. Para detenerlo, usa `Ctrl+C`. Como alternativa, ejecuta `ejecutar_windows.bat` en Windows o `bash ejecutar_mac.command` en macOS.

El dashboard busca en `data/` las ventas `df_sales2024_limpio.csv` y `sales.csv`, la base `base_final_final_final.csv` y las recomendaciones `recomendaciones_danustore.csv`; para algunas funciones también utiliza `clientes.xlsx`. Revisa los archivos y nombres esperados en `app.py` antes de reemplazarlos. La sección de recomendaciones también permite cargar el CSV desde la interfaz.

## 5. Desplegar en Streamlit Community Cloud

1. Comprueba el dashboard localmente y sube a GitHub la versión autorizada de `app.py`, `requirements.txt` y los datos que la aplicación necesite. El servidor no puede leer los archivos que solo están en tu computadora. No subas datos confidenciales a un repositorio público.
2. Entra en [Streamlit Community Cloud](https://share.streamlit.io/) y conecta la cuenta de GitHub con acceso al repositorio.
3. Selecciona **Create app**, indica que ya tienes una aplicación y elige `MisaelPedraza/danu-customer-segmentation`, la rama que quieras desplegar y `app.py` como archivo principal.
4. En las opciones avanzadas, selecciona una versión de Python compatible con la probada localmente y configura los secretos solo si la aplicación los necesita. Pulsa **Deploy**.
5. Revisa los registros si falla el despliegue y verifica las páginas y datos en la URL generada. Los cambios posteriores en la rama desplegada se reflejan en la aplicación.

Consulta la [guía oficial de despliegue](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) y la [guía de dependencias](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies).

## Trabajo en equipo

Haz pull antes de empezar, coordina quién modifica cada archivo y comprueba los cambios antes de hacer commit y push. No subas contraseñas, llaves ni datos confidenciales del cliente.
