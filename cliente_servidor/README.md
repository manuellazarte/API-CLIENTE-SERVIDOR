# MarkItDown API - Proyecto Final Redes de Datos

**Universidad Nacional de Rosario**  
**Facultad de Ciencias Exactas, Ingeniería y Agrimensura**  
**Asignatura:** IA3.5 Redes de Datos  
**Carrera:** Tecnicatura Universitaria en Inteligencia Artificial  
**Proyecto:** "Comunicación API Cliente-Servidor"  

## Descripción General
El objetivo del trabajo es desarrollar una comunicación API Cliente-Servidor entre dos host, donde el host utilizado como servidor pueda almacenar datos en un archivo tipo JSON y procesar consulta y modificaciones a los mismos y el host utilizado como cliente realizar esas consultas y modificaciones. 

El servidor implementa medidas de seguridad que incluyen autenticación Basic para acceder a los métodos POST y DELETE, y una política de limitación de solicitudes (Rate Limiting). 

---

## Requisitos Previos

Para evaluar el proyecto en dos hosts distintos (computadoras separadas en la misma red local), se requiere el siguiente software:

* **Host 1 (Servidor):** Docker y Docker Compose instalados (con integración a WSL 2 habilitada si se utiliza Windows WSL2).
* **Host 2 (Cliente):** Python 3.11 o superior.
* **Red:** Ambos equipos deben estar conectados a la misma red de área local (LAN / Wi-Fi).

---

## HOST 1: Configuración del Servidor

El servidor se ejecuta en un contenedor Docker, exponiendo una API construida con FastAPI en el puerto 8000.

### 1. Despliegue del contenedor
Abra una terminal en la raíz del proyecto y ejecute el siguiente comando para construir y levantar el servicio en segundo plano:

```bash
docker compose up -d --build
```

El servidor quedara escuchando en el puerto 8000

### 2. Obtención de la Dirección IP
Para que el cliente pueda conectarse, se debe identificar la dirección IP física de la máquina host, no la IP virtual de WSL o Docker:

* En la consola nativa de Windows (CMD o PowerShell), ejecute el comando `ipconfig`.
* Busque el adaptador de red activo (Wi-Fi o Ethernet) y anote la **Dirección IPv4** (por ejemplo, `192.168.0.50`).
* En Linux o macOS, utilice el comando `ip a` o `ifconfig`.

### 3. Configuración de Red y Firewall (Importante)
Para evitar el rechazo de la conexión apagar el Firewall para conexiones privadas.

---

## HOST 2: Configuración del Cliente
El cliente es una aplicación de línea de comandos en Python que consume la API remota.

### 1. Preparación del entorno
Copie la carpeta `client` al segundo equipo. Abra una terminal dentro de esa carpeta y configure el entorno virtual:

```bash
# Crear entorno virtual
python -m venv .venv

# Activar entorno (Linux/macOS)
source .venv/bin/activate

# Activar entorno (Windows)
.venv\Scripts\activate

# Instalar dependencias
pip install requests
```

### 2. Configuración del Endpoint
Abra el archivo `cliente.py` en un editor de texto. Busque la variable `BASE_URL` en las primeras líneas y reemplace la dirección con la IP IPv4 obtenida en el Host 1:

```python
# Reemplace la IP de ejemplo por la del Servidor
BASE_URL = "http://192.168.0.50:8000"
```

### 3. Ejecución y Uso
Inicie el cliente ejecutando el siguiente comando:

```bash
python cliente.py
```