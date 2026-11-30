# Michi Boutique Kawaii

## Descripción del proyecto

Michi Boutique Kawaii es una aplicación web de comercio electrónico orientada a la venta de productos para gatos, con una identidad visual inspirada en el estilo kawaii y Harajuku.

El proyecto comenzó como una landing page y evolucionó hacia una aplicación web full stack, incorporando un backend, una base de datos relacional, una API REST, un sistema de compras y un panel de administración.

La aplicación cuenta con un diseño responsivo, adaptable a computadores, tablets y dispositivos móviles.

## Aplicación en producción

- Tienda online: https://michi-boutique-kawaii-pi.vercel.app/
- Panel de administración: https://michi-boutique-kawaii-pi.vercel.app/admin
- Repositorio original: https://github.com/alejandradev00/michi-boutique-kawaii
- Rama de desarrollo: `desarrollo-backend`

## Tecnologías utilizadas

| Tecnología | Implementación |
|---|---|
| HTML5 | Estructura del frontend |
| CSS3 | Diseño visual y responsivo |
| JavaScript | Interactividad y consumo de la API REST |
| Python | Lógica del backend |
| Flask | Framework de desarrollo web |
| PostgreSQL | Base de datos relacional |
| Psycopg | Conexión entre Python y PostgreSQL |
| Neon | Alojamiento de la base de datos |
| Vercel | Despliegue de la aplicación |
| Git y GitHub | Control de versiones |
| Node.js | Ejecución de pruebas automatizadas |
| jsdom | Pruebas del DOM |
| Playwright | Pruebas en navegador |
| Visual Studio Code | Entorno de desarrollo |
| Claude Code y ChatGPT | Asistencia durante el desarrollo |

## Funcionalidades implementadas

### Módulo de clientes

- Visualización de un catálogo de 30 productos.
- Filtrado de productos por categoría.
- Visualización del detalle de productos.
- Consulta de precios y disponibilidad.
- Incorporación de productos al carrito de compras.
- Modificación de cantidades.
- Cálculo del total de la compra.
- Formulario de registro de pedidos.
- Validación de disponibilidad de stock.
- Diseño adaptable a dispositivos móviles.

### Módulo de administración

- Autenticación mediante usuario y contraseña.
- Gestión de sesiones.
- Panel de indicadores administrativos.
- Listado y edición de productos.
- Actualización de precios y categorías.
- Administración de inventario.
- Configuración de stock mínimo.
- Activación y desactivación de productos.
- Gestión de pedidos.
- Actualización del estado de los pedidos.
- Visualización de alertas de stock bajo.
- Cierre de sesión.

### Categorías de productos

- Comida.
- Juguetes.
- Camas y rascadores.
- Accesorios.

## Arquitectura del sistema

La aplicación utiliza una arquitectura cliente-servidor organizada en tres capas:

1. **Capa de presentación:** interfaz desarrollada con HTML, CSS y JavaScript.
2. **Capa de lógica de negocio:** backend desarrollado con Python y Flask, responsable de procesar solicitudes, validar datos y administrar las operaciones.
3. **Capa de persistencia:** base de datos PostgreSQL alojada en Neon.

El frontend se comunica con el backend mediante una API REST. El backend realiza las consultas y operaciones necesarias sobre la base de datos mediante Psycopg.

Flujo de comunicación:

Cliente web → API REST Flask → Psycopg → PostgreSQL (Neon).

## Base de datos

La base de datos relacional está compuesta por las siguientes entidades principales:

| Entidad | Descripción |
|---|---|
| categoria | Clasificación de los productos |
| producto | Información comercial e inventario |
| cliente | Datos de los compradores |
| pedido | Registro general de las compras |
| detalle_pedido | Productos y cantidades de cada pedido |
| administrador | Información de acceso administrativo |

Adicionalmente, se utiliza la vista `v_alerta_stock` para consultar productos con niveles bajos de inventario.

El registro de pedidos utiliza transacciones atómicas para mantener la integridad de los datos. Si ocurre un error durante una operación, los cambios asociados a la transacción se revierten.

## API REST

Principales endpoints públicos:

| Método | Endpoint | Funcionalidad |
|---|---|---|
| GET | `/api/health` | Verificación del estado del backend |
| GET | `/api/db-health` | Verificación de la conexión a PostgreSQL |
| GET | `/api/categorias` | Consulta de categorías |
| GET | `/api/productos` | Consulta del catálogo |
| GET | `/api/productos/{id}` | Consulta del detalle de un producto |
| POST | `/api/pedidos` | Registro de un pedido |

La aplicación también dispone de endpoints administrativos protegidos mediante autenticación para gestionar productos, pedidos e inventario.

## Estructura del proyecto

```text
michi-boutique-kawaii/
├── backend/
│   ├── app.py
│   └── database.py
├── database/
│   └── seed.sql
├── tests/
├── index.html
├── admin.html
├── styles.css
├── app.py
├── requirements.txt
├── package.json
├── package-lock.json
├── vercel.json
├── .gitignore
├── DESIGN.md
├── BITACORA_FRONTEND.md
└── README.md
```

## Instalación y ejecución local

### Requisitos

- Python 3.
- Node.js y npm.
- Git.
- Acceso a una base de datos PostgreSQL.

### 1. Clonar el repositorio

```bash
git clone https://github.com/alejandradev00/michi-boutique-kawaii.git
cd michi-boutique-kawaii
git checkout desarrollo-backend
```

### 2. Crear un entorno virtual

```powershell
python -m venv .venv
```

Activar el entorno virtual en Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar las dependencias

```powershell
pip install -r requirements.txt
npm install
```

### 4. Configurar las variables de entorno

Crear un archivo `backend/.env` con las siguientes variables:

```env
DATABASE_URL=postgresql://usuario:contraseña@servidor/base_de_datos?sslmode=require
SECRET_KEY=clave_secreta
COOKIE_SECURE=false
```

Los valores deben reemplazarse por las credenciales correspondientes al entorno de desarrollo.

Los archivos que contienen credenciales no deben publicarse en GitHub.

Para utilizar una base de datos nueva, se debe inicializar previamente su estructura y cargar los datos correspondientes mediante los scripts SQL del proyecto.

### 5. Ejecutar el backend

```powershell
python backend/app.py
```

Acceder a la aplicación local:

- Tienda: http://127.0.0.1:5000/
- Administración: http://127.0.0.1:5000/admin

## Pruebas y control de calidad

Durante el desarrollo se realizaron pruebas manuales y automatizadas para verificar el comportamiento de la aplicación.

Las pruebas del frontend pueden ejecutarse mediante:

```powershell
npm test
```

Durante la etapa inicial del frontend se registraron 43 pruebas automatizadas exitosas, utilizando jsdom y Playwright.

Posteriormente, durante el desarrollo del backend y el despliegue, se realizaron comprobaciones de:

- Conexión con la base de datos.
- Disponibilidad de la API REST.
- Validación de pedidos.
- Control de cantidades y disponibilidad de stock.
- Cálculo de totales desde la base de datos.
- Integridad de las transacciones.
- Reversión de operaciones ante errores.
- Carga del catálogo de 30 productos.
- Filtrado por categorías.
- Funcionamiento del carrito de compras.
- Autenticación administrativa.
- Gestión de productos y pedidos.
- Funcionamiento de la aplicación en producción.

La documentación histórica de las pruebas iniciales, los prompts utilizados y las correcciones del frontend se encuentra en `BITACORA_FRONTEND.md`.

## Despliegue en producción

La aplicación se encuentra desplegada en Vercel y utiliza Neon como proveedor de PostgreSQL.

Las variables de entorno configuradas en producción son:

| Variable | Descripción |
|---|---|
| DATABASE_URL | Cadena de conexión a PostgreSQL |
| SECRET_KEY | Clave utilizada para la seguridad de las sesiones |
| COOKIE_SECURE | Configuración de cookies seguras mediante HTTPS |

En producción, `COOKIE_SECURE` se configura con el valor `true`.

Para desplegar desde el entorno local mediante Vercel CLI:

```powershell
npm install -g vercel
vercel login
vercel link
vercel --prod
```

## Seguridad e integridad de datos

El proyecto incorpora mecanismos básicos de seguridad e integridad:

- Autenticación administrativa.
- Protección de endpoints administrativos.
- Gestión de sesiones.
- Variables de entorno para almacenar credenciales.
- Validación de datos en el backend.
- Consultas parametrizadas a PostgreSQL.
- Verificación de disponibilidad de productos.
- Transacciones atómicas.
- Bloqueo de registros durante operaciones de inventario.
- Comunicación mediante HTTPS en producción.
- Exclusión de archivos sensibles mediante `.gitignore`.

## Alcance y mejoras futuras

El proyecto corresponde a una aplicación académica de comercio electrónico.

Como posibles mejoras futuras se consideran:

- Integración de una pasarela de pagos.
- Registro e inicio de sesión de clientes.
- Historial de compras.
- Notificaciones automáticas.
- Incorporación de imágenes reales de productos.
- Reportes de ventas.
- Recuperación de contraseñas.
- Ampliación de las pruebas automatizadas.
- Configuración de enlaces comerciales y redes sociales.

## Conclusión

Michi Boutique Kawaii integra el desarrollo frontend y backend de una aplicación de comercio electrónico, incorporando persistencia de datos, servicios REST, gestión administrativa y despliegue en la nube.

El proyecto permite aplicar conocimientos de programación web, bases de datos relacionales, arquitectura cliente-servidor, control de versiones, pruebas de software y herramientas de despliegue.

**Proyecto académico — Analista Programador.**