# Plan de Implementación: Backend Gmail

Este proyecto es una prueba de concepto para conectarse a Gmail y leer correos de las últimas 24 horas (solo remitente y asunto).

## Requisitos Previos (Acciones del Usuario)

Para que el backend pueda acceder a tu cuenta de Gmail, necesitamos credenciales de la API de Google. Sigue estos pasos:

1.  **Crear un proyecto en Google Cloud Console:**
    *   Ve a [Google Cloud Console](https://console.cloud.google.com/).
    *   Crea un nuevo proyecto.

2.  **Habilitar la Gmail API:**
    *   En el menú de navegación, ve a "APIs y servicios" > "Biblioteca".
    *   Busca "Gmail API" y selecciónala.
    *   Haz clic en "Habilitar".

3.  **Configurar la pantalla de consentimiento de OAuth:**
    *   Ve a "APIs y servicios" > "Pantalla de consentimiento de OAuth".
    *   Selecciona "Externo" (o "Interno" si tienes una organización de Google Workspace, pero "Externo" en modo "Prueba" es más fácil para pruebas personales).
    *   Rellena los campos obligatorios (Nombre de la app, correos de contacto).
    *   **Importante:** En "Usuarios de prueba", añade tu correo: `velasquezo.jov@gmail.com`.
    *   Guarda y continúa.

## 🚀 Roadmap y Futuros Módulos

Este proyecto es el módulo base de un sistema ERP más grande. Los siguientes pasos planificados incluyen:

- [ ] **Módulo de Interfaz Web (Dashboard)**: Visualización de gastos y aprobación de facturas.
- [ ] **Módulo de Automatización**: Ejecución programada (Crontab/Cloud Functions).
- [ ] **Módulo de Conciliación Bancaria**: Comparar facturas extraídas con movimientos bancarios.
- [ ] **Módulo de Compras**: Gestión de órdenes de compra y proveedores.

## 🤝 Contribución

1.  Hacer Fork del repositorio.
2.  Crear rama (`git checkout -b feature/nueva-funcionalidad`).
3.  Commit (`git commit -m 'Añadir nueva funcionalidad'`).
4.  Push (`git push origin feature/nueva-funcionalidad`).
5.  Abrir Pull Request.

4.  **Crear credenciales:**
    *   Ve a "APIs y servicios" > "Credenciales".
    *   Haz clic en "Crear credenciales" > "ID de cliente de OAuth".
    *   Tipo de aplicación: **Aplicación de escritorio**.
    *   Nombre: "Cliente Python" (o lo que prefieras).
    *   Haz clic en "Crear".

5.  **Descargar el archivo JSON:**
    *   Descarga el archivo JSON con tus credenciales.
    *   Renómbralo a `credentials.json`.
    *   Proporcióname este archivo o su contenido.

## Pasos Técnicos (Lo que haré yo)

1.  Configurar un entorno virtual de Python.
2.  Instalar las librerías de Google (`google-api-python-client`, `google-auth-httplib2`, `google-auth-oauthlib`).
3.  Crear un script `backend.py` que:
    *   Realice la autenticación OAuth 2.0 (abrirá una ventana de navegador para que inicies sesión).
    *   Guarde el token de acceso (`token.json`) para futuras ejecuciones.
    *   Calcule la fecha de hace 24 horas.
    *   Consulte la API de Gmail filtrando por fecha (`after:YYYY/MM/DD`).
    *   Imprima el remitente y asunto de los mensajes encontrados.
