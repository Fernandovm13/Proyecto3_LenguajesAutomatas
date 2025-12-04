# Proyecto 3: Analizador Silábico (Lenguajes y Autómatas)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-lightgrey?style=for-the-badge&logo=flask&logoColor=black)
![Status](https://img.shields.io/badge/Estado-Terminado-success?style=for-the-badge)

Este proyecto es una aplicación web desarrollada en **Python** con **Flask** que implementa un algoritmo de separación silábica basado en reglas fonéticas y conceptos de **Autómatas Finitos Deterministas (DFA)**.

El sistema es capaz de analizar palabras en español, identificando fenómenos complejos como diptongos, hiatos, triptongos y grupos consonánticos inseparables.

---

## 🚀 Características Principales

- **Tokenización Inteligente:** Identifica dígrafos (`ch`, `ll`, `rr`) como unidades atómicas.
- **Análisis Fonético Completo:**
  - ✅ **Diptongos** (ej. *cien-cia*).
  - ✅ **Hiatos** simples y acentuales (ej. *te-a-tro*, *au-to-no-mí-a*).
  - ✅ **Triptongos**.
- **Reglas Consonánticas:** Manejo correcto de grupos de ataque (onsets) y reglas VCV / VCCV.
- **Generación de Reportes:** Crea automáticamente un archivo `tokens_salida.txt` con una tabla detallada de las reglas aplicadas por palabra.
- **Interfaz Web:** Sencilla y funcional para ingresar listas de palabras (una por línea).

---

## 🛠️ Pre-requisitos

Para ejecutar este proyecto necesitas tener instalado en tu sistema:

- **Python 3.8+**
- **Git** (opcional, para clonar el repositorio)

---

## 💻 Instalación y Ejecución

Sigue estos pasos para probar el proyecto en tu máquina local:

### 1. Clonar el repositorio
```bash
git clone https://github.com/Fernandovm13/Proyecto3_LenguajesAutomatas.git
cd Proyecto3_LenguajesAutomatas
```

### 2. Configurar el entorno (opcional pero recomendado)

**En Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**En macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install flask
```

### 4. Ejecutar la aplicación
Asegúrate de que el archivo principal se llame `app.py`. Luego, ejecuta:
```bash
python app.py
```

La aplicación quedará (por defecto) en: `http://127.0.0.1:5000`

### 5. Usar el analizador
- Abre tu navegador y ve a la dirección indicada.
- Ingresa las palabras a analizar (una por línea) en el cuadro de texto.
- Haz clic en **Analizar**.
- Descarga el archivo `tokens_salida.txt` generado para revisar la salida detallada.

---

## 🧠 Funcionamiento del Algoritmo (Resumen)

El núcleo del proyecto se comporta conceptualmente como un Autómata Finito. El flujo de procesamiento es:

1. **Normalización:** Se convierte el texto a minúsculas y se normaliza a Unicode NFC.
2. **Detección de Tokens:** Se agrupan caracteres especiales y dígrafos (`ch`, `ll`, `rr`) como tokens atómicos.
3. **Fase Vocálica (Núcleo):** Se identifican las vocales y se decide la unión (diptongo/triptongo) o ruptura (hiato).
4. **Fase Intervocálica (Ataque/Coda):** Se distribuyen las consonantes entre sílabas adyacentes respetando grupos inseparables (ej. `br`, `pl`, `tr`).
5. **Salida:** Se reconstruye la palabra con guiones (`-`) que marcan las sílabas y se registra qué reglas se aplicaron.

---

## 📂 Estructura del Proyecto

```
Proyecto3_LenguajesAutomatas/
├── static/              # Archivos CSS/JS (si aplica)
├── templates/           # Plantillas HTML (index.html)
├── app.py               # Código principal (Lógica del autómata y rutas Flask)
├── tokens_salida.txt    # Archivo de salida generado (ejemplo)
└── README.md            # Documentación
```

---

## 📄 Ejemplo de Salida

Al procesar la palabra **"murciélago"**, el sistema puede generar:

| Palabra     | Separación   | Reglas Aplicadas                 |
|-------------|--------------|----------------------------------|
| murciélago  | mur-cié-la-go| Diptongo: ié; VCCV separar: rc; VCV |

Salida en texto (ejemplo):
```
murciélago -> mur-cié-la-go
Reglas: Diptongo: ié; VCCV separar: rc; VCV
```

---

## 📁 Sobre `tokens_salida.txt`

El archivo `tokens_salida.txt` se genera automáticamente tras el análisis y contiene una tabla legible con:
- La palabra original
- La separación silábica propuesta
- Las reglas que se aplicaron (diptongo/hiato, distribución consonántica, notas)

Puedes abrirlo con cualquier editor de texto o importarlo en hojas de cálculo para análisis posterior.

---

## 🧪 Casos especiales y notas

- El analizador está diseñado para español y su comportamiento está sujeto a las reglas fonéticas modeladas.
- Palabras con grafías no estándar, abreviaturas o caracteres especiales pueden requerir preprocesamiento.
- La implementación prioriza reglas fonológicas comunes; algunas palabras raras o cultismos podrían necesitar ajustes puntuales.

---

 Proyecto realizado para la materia de Lenguajes y Autómatas.

---
