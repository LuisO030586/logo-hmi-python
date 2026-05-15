# LOGO! HMI with Python – Industrial Control Panel

**Controla y monitorea un PLC Siemens LOGO! 8 desde una interfaz gráfica hecha en Python.**
Proyecto real de IIoT que demuestra integración de hardware industrial con software moderno.

## Características

- Lectura en tiempo real de entradas digitales (I1..I4) con indicadores visuales.
- Control de salidas digitales (Q1..Q4) mediante botones ON/OFF.
- Comunicación S7 nativa usando librería `python-snap7`.
- Arquitectura multi-hilo: interfaz gráfica fluida sin bloqueos.
- Fácil de extender a más E/S, datos analógicos o dashboards.

## Tecnologías utilizadas

| Capa | Tecnología |
|------|-------------|
| Lenguaje | Python 3.12 |
| GUI | Tkinter (nativo) |
| Comunicación industrial | python-snap7 (S7 protocol) |
| Hardware | PLC Siemens LOGO! 8 (6ED1052-1MD08-0BA0) |

## Demostración

![HMI en acción](docs/hmi_screenshot.png)


## Diagrama de conexión

![Conexión](docs/connection_diagram.png)

El PC y el PLC se conectan mediante un simple cable Ethernet (red local). No se requiere hardware adicional.

## 🚀 Cómo ejecutarlo

1. Clona el repositorio:
   ```bash
   git clone https://github.com/LuisO030586/logo-hmi-python.git
   cd logo-hmi-python
2. Instala la librería necesaria:

    bash
    pip install python-snap7
3. Ajusta la IP del PLC en src/main_gui.py:

    python
    self.plc_ip = "192.168.1.100"   # La IP que configuraste en tu LOGO!
4. Ejecuta la aplicación:

        bash
        python src/main_gui.py

🧠 Arquitectura interna
    Hilo principal (GUI): Responsable de dibujar la ventana y responder a clics.

    Hilo de comunicación: Bucle que lee el PLC cada 100 ms y envía comandos de escritura.

    Colas thread-safe: Para intercambiar datos entre hilos sin bloqueos.

    Esto evita que la interfaz se congele mientras se esperan respuestas del PLC.

📊 Mapeo de direcciones (LOGO! 8)
    Señal física	Dirección VM en Python
    I1 (entrada)	V1024.0
    I2 (entrada)	V1024.1
    Q1 (salida)	V1064.0
    Q2 (salida)	V1064.1
    Este mapeo es específico para LOGO! 8. Para otros modelos, consulta el manual.

🎯 Resultados y valor aportado
    Tiempo de desarrollo: 2 días (incluyendo curva de aprendizaje de snap7).

    Reducción de costos: Solución 100% software, sin necesidad de HMI comercial (ahorro > $500 USD).

    Escalabilidad: El mismo patrón puede usarse para supervisar decenas de variables o añadir gráficas.

👤 Autor
    Luis Olivares – LinkedIn – GitHub

📄 Licencia
|MIT – libre para usar y modificar.