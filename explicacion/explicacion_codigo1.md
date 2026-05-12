# Documentación del Proyecto: Go-Goal

## 1. Visión General
**Go-Goal** es una aplicación web enfocada en la gestión de finanzas personales y ahorro por objetivos. La aplicación está construida utilizando **Flask** (un micro-framework de Python) para el backend y **HTML/CSS** estándar para el frontend. 

La arquitectura actual sigue un modelo monolítico ligero, sirviendo páginas estáticas y plantillas HTML a través de diferentes rutas.

---

## 2. Estructura del Proyecto
El proyecto tiene la siguiente estructura de archivos y directorios:

- `app.py`: El archivo principal de la aplicación donde se configura el servidor web y se definen las rutas.
- `requirements.txt`: Archivo que lista las dependencias de Python necesarias para ejecutar el proyecto (como Flask).
- `static/`: Directorio que contiene los archivos estáticos.
  - `css/style.css`: La hoja de estilos principal de la aplicación.
- `templates/`: Directorio que contiene las vistas de la interfaz de usuario.
  - `inicio.html`: El panel principal (Dashboard).
  - `escanear.html`: Pantalla para escanear tickets/recibos.
  - `auditoria.html`: Pantalla para revisar el desglose de gastos e ingresos.
  - `meta.html`: Pantalla para establecer y configurar nuevas metas financieras.

---

## 3. Análisis del Código Backend (`app.py`)

El archivo `app.py` es el núcleo de la aplicación. Su función principal es enrutar las solicitudes del usuario hacia las plantillas HTML correspondientes.

```python
from flask import Flask, render_template

app = Flask(__name__)
```
Se inicializa la aplicación Flask.

### Rutas Definidas:
1. **Ruta Principal y Dashboard (`/` y `/inicio`)**
   ```python
   @app.route('/')
   @app.route('/inicio')
   def inicio():
       return render_template('inicio.html')
   ```
   Carga la vista del "Dashboard" (panel de control) donde el usuario puede ver el resumen de su meta principal, salud financiera y actividad reciente.

2. **Ruta de Escaneo (`/escanear`)**
   ```python
   @app.route('/escanear')
   def escanear():
       return render_template('escanear.html')
   ```
   Carga la interfaz diseñada para capturar o ingresar nuevos gastos/tickets.

3. **Ruta de Auditoría (`/auditoria`)**
   ```python
   @app.route('/auditoria')
   def auditoria():
       return render_template('auditoria.html')
   ```
   Carga la vista de análisis detallado, gráficas o listados extensos del estado financiero del usuario.

4. **Ruta de Configuración de Metas (`/meta`)**
   ```python
   @app.route('/meta')
   def meta():
       return render_template('meta.html')
   ```
   Muestra el formulario interactivo para establecer un objetivo financiero (ej. "Auto Nuevo"), solicitando ingresos y gastos semanales para realizar estimaciones.

Al final del archivo, `app.run(debug=True)` asegura que la aplicación se ejecute en un servidor de desarrollo local con recarga automática activada.

---

## 4. Análisis del Código Frontend (Plantillas HTML)

Todas las plantillas comparten una estructura visual unificada impulsada por `style.css` y una barra de navegación inferior.

### `inicio.html` (Dashboard)
- **Header**: Muestra el logo y el avatar del usuario.
- **Tarjeta de Meta Principal**: Muestra el progreso actual hacia una meta específica, con una barra de progreso visual y los montos ahorrados vs. el objetivo final.
- **Salud Financiera**: Muestra el "Ahorro Mensual" y los "Gastos Libres".
- **Actividad Reciente**: Una lista de las últimas transacciones, diferenciando visualmente ingresos de egresos.

### `meta.html` (Configuración)
- Es un formulario interactivo dividido en tarjetas.
- **La Meta**: Solicita al usuario el "Nombre de la Meta" y el "Monto Objetivo".
- **Finanzas Base**: Solicita el "Ingreso Semanal Promedio" y los "Gastos Fijos Semanales".
- **Estimación Inteligente**: Un panel informativo que indica al usuario que, una vez ingresados los datos, el sistema calculará una fecha de finalización sugiriendo un 20% de ahorro del ingreso disponible.

---

## 5. Resumen del Avance
Actualmente se tiene completada la **estructura base del servidor** y toda la **maquetación visual (UI/UX)** del frontend. El siguiente paso en el desarrollo será dotar de dinamismo a estas plantillas conectándolas con una base de datos para almacenar usuarios, transacciones y el progreso real de las metas.
