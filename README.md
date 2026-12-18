# Analítica Dash

Aplicación web de análisis de datos construida con **Dash + Plotly**, orientada a programas como Programación para Analítica de Datos.

Permite cargar un archivo CSV, explorar estadísticas descriptivas, generar gráficas interactivas, analizar correlaciones, detectar valores atípicos y evaluar la calidad de los datos.

---

# 🚀 Acceso a la aplicación en línea

### 📊 Analítica Dash — Visualización interactiva de datos

¿Listo para explorar los datos? Haz clic en la imagen para abrir la aplicación directamente en tu navegador:

👉 **[Haz clic aquí para abrir la aplicación](https://8d8e92b9-9412-45bc-87ad-771581b195d3.plotly.app/)**


---

## Requisitos

- **Git**
- **UV**
- **VS Code** *(opcional)*
- **Navegador web moderno**

> **Nota:** No es necesario tener Python instalado en el sistema. UV descarga e instala automáticamente la versión requerida.

---

## Estructura del proyecto

```text
analitica_dash/
├── .vscode/
│   └── launch.json
├── src/
│   ├── app.py
│   ├── assets/
│   │   └── style.css
│   └── pages/
│       ├── __init__.py
│       ├── home.py
│       ├── descriptive.py
│       ├── charts.py
│       ├── correlation.py
│       ├── outliers.py
│       └── quality.py
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Instalación

### 1. Instalar Git
Descárgalo desde [https://git-scm.com/downloads](https://git-scm.com/downloads) e instálalo con las opciones por defecto.

Verifica en la terminal:
```powershell
git --version
```

### 2. Instalar UV
En Windows PowerShell:
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
Cierra y vuelve a abrir la terminal para que `uv` quede disponible en el `PATH`.

Verifica:
```powershell
uv --version
```

### 3. Clonar el repositorio
```powershell
git clone https://github.com/Marbinseca/analitica_dash.git
cd analitica_dash
```

### 4. Crear el entorno e instalar dependencias
```powershell
uv sync
```
`uv sync` lee `pyproject.toml` y `uv.lock`, descarga la versión de Python necesaria y crea `.venv` con todas las dependencias exactas del proyecto.

Verifica:
```powershell
uv run python --version
uv run python -c "import dash, plotly, pandas; print('OK')"
```
*Debe imprimir la versión de Python y `OK`.*

### 5. Configurar VS Code
1. Abre la carpeta del proyecto en VS Code ejecutando `code .`
2. Presiona `Ctrl + Shift + P`
3. Selecciona **Python: Select Interpreter**
4. Elige el intérprete en `.venv` (`.venv\Scripts\python.exe`)
5. Verifica en la esquina inferior derecha que aparezca `3.12.x ('.venv')`

---

## Ejecución

Desde la terminal integrada de VS Code, en la raíz del proyecto:
```powershell
uv run python src/app.py
```

Abre en el navegador:
```text
http://127.0.0.1:8050/
```
> Para detener la aplicación: presiona `Ctrl + C` en la terminal.

---

## Páginas de la aplicación

| Ruta | Nombre | Descripción |
| :--- | :--- | :--- |
| `/` | **Cargar Datos** | Subida de CSV y vista previa de las primeras filas |
| `/descriptive` | **Estadísticas** | Resumen numérico, categórico y valores faltantes |
| `/charts` | **Gráficas** | Histograma, barras, dispersión, box y líneas |
| `/correlation` | **Correlación** | Matriz de correlación y pares más relacionados |
| `/outliers` | **Atípicos** | Detección con IQR o Z-score, visualización y eliminación |
| `/quality` | **Calidad** | Puntuación global, faltantes, duplicados y tipos de datos |

---

## Gestión de Datos

- La aplicación trabaja con archivos CSV cargados desde el equipo del usuario.
- Los datos se almacenan en memoria durante la sesión (`dcc.Store` con `storage_type="memory"`).
- Al recargar la página o reiniciar la aplicación, los datos cargados se pierden.
- No se envía información a servidores externos.

---

## Dependencias principales

| Paquete | Uso |
| :--- | :--- |
| `dash` | Framework principal de la aplicación |
| `dash-bootstrap-components` | Componentes de interfaz y estilos |
| `plotly` | Gráficas interactivas |
| `pandas` | Procesamiento y análisis de datos |

---

