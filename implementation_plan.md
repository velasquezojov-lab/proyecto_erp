# Plan de Implementación: Soporte Multi-Proveedor (Gmail + Outlook)

Para convertir el script actual en una plataforma capaz de conectar con Google y Microsoft (incluyendo cuentas personales como Hotmail/Outlook y corporativas de Office 365), necesitamos:

1.  **Refactorizar el código:** Pasar de un script único a una arquitectura modular con conectores (uno para Gmail, otro para Outlook).
2.  **Configurar Azure (Microsoft):** Registrar una aplicación en el portal de Azure para obtener acceso a la API de Microsoft Graph.

## 1. Requisitos Microsoft (Acciones del Usuario)

Para conectar tu cuenta `velasquezo.jov@hotmail.com` (y futuras cuentas corporativas), necesitamos registrar una aplicación en Azure.

Sigue estos pasos cuidadosamente:

1.  **Ir al Portal de Azure:**
    *   Entra en [Azure Portal - App Registrations](https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade).
    *   Inicia sesión (puedes usar tu misma cuenta de Hotmail).

2.  **Registrar una nueva aplicación:**
    *   Haz clic en **"Nuevo registro" (New registration)**.
    *   **Nombre:** `Plataforma Email` (o lo que gustes).
    *   **Tipos de cuenta compatibles (CRÍTICO):** Selecciona la opción:
        *   *"Cuentas en cualquier directorio organizativo (Cualquier directorio de Azure AD: multiinquilino) y cuentas de Microsoft personales (como Skype o Xbox)"*.
        *   *(En inglés: Accounts in any organizational directory (Any Azure AD directory - Multitenant) and personal Microsoft accounts)*.
        *   Esto es lo que permitirá conectar tanto tu Hotmail como correos de empresas.
    *   **URI de redirección (Opcional):**
        *   Selecciona "Web" (o "Public client/native (mobile & desktop)"). Para este script de Python, selecciona **"Cliente público/nativo (móvil y escritorio)"**.
        *   URL: `http://localhost:8080` (Asegúrate de que no haya espacios).
    *   Haz clic en **Registrar**.

3.  **Obtener IDs:**
    *   Copia el **"Id. de aplicación (cliente)"** (Application (client) ID). Este será tu `CLIENT_ID`.
    *   (Para aplicaciones "Public client/native" usualmente no necesitamos Client Secret si usamos el flujo de código de dispositivo o flujo interactivo simple, pero si configuraste como "Web" sí. Como es un script de python local, usaremos el flujo de cliente público que es más sencillo para pruebas rápidas).

4.  **Configurar Permisos (API Permissions):**
    *   En el menú lateral, ve a **"Permisos de API"**.
    *   Haz clic en **"Agregar un permiso"** > **Microsoft Graph** > **Permisos delegados**.
    *   Busca y selecciona: `Mail.Read` (para leer correos) y `User.Read` (viene por defecto).
    *   Haz clic en **"Agregar permisos"**.

**Lo que necesito de ti:**
Solo el **Application (client) ID** que obtuviste en el paso 3. (Al ser una app nativa/desktop, para este flujo inicial con MSAL no es estrictamente obligatorio un Client Secret si se configura correctamente como cliente público, pero si Azure te obliga a crear uno, pásamelo también).

## 2. Cambios en el Código

Estructuraré el proyecto así:
```text
/gmail_platform
  /connectors
     google_connector.py    # Lógica de Gmail (ya la tenemos)
     microsoft_connector.py # Nueva lógica con MSAL y Graph API
  main.py                   # Script unificado
  requirements.txt          # Añadir msal
```

### Librerías nuevas
Necesitaremos instalar `msal` (Microsoft Authentication Library) y `requests`.
