# HabitTrack para la web

HabitTrack funciona como aplicación web local con Flask y SQLite. Reutiliza los modelos, la autenticación PBKDF2 y el archivo `habittrack.db` de la aplicación de escritorio. Las dos interfaces pueden conservarse en el mismo proyecto; el inicio web se hace con `run.bat`.

## Inicio en Windows

Haz doble clic en `run.bat`. El archivo comprueba Python, crea `.venv` si hace falta, instala Flask, genera una clave aleatoria de sesión para el proceso e inicia un único servidor local. Cuando `/healthz` confirma que está listo, abre el navegador en:

`http://127.0.0.1:5000`

Deja abierta la ventana de consola mientras uses HabitTrack. Presiona `Ctrl+C` en ella para detener el servidor. Si la dirección ya corresponde a una instancia de HabitTrack, el lanzador abre esa instancia en el navegador y no inicia otra.

También puedes iniciarlo manualmente desde PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:HABITTRACK_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python run_web.py
```

Se necesita Python 3.10 o posterior. Flask, Bootstrap 5 y Chart.js se usan localmente; la aplicación no carga bibliotecas desde CDN ni requiere servicios externos.

## Simulador de fechas para desarrollo

El simulador está desactivado de forma predeterminada. Para mostrar el control en **Configuración**, inicia HabitTrack con `HABITTRACK_ENV=development`. Detén primero la instancia abierta (Ctrl+C en su consola) y ejecuta desde PowerShell:

```powershell
$env:HABITTRACK_ENV = "development"
.\run.bat
```

En **Configuración → Simulador de fechas** puedes usar los controles para adelantar o retroceder días, introducir un desplazamiento o volver a la fecha real. También puedes activarlo desde PowerShell antes de iniciar la aplicación:

```powershell
$env:HABITTRACK_DATE_SIMULATION_ENABLED = "true"
$env:HABITTRACK_DATE_SIMULATION_DAYS = "1"
.\run.bat
```

Usa valores como `1`, `7`, `30` o `-1`. Desde la interfaz, «Volver a la fecha real» desactiva el simulador; por consola puedes establecer `HABITTRACK_DATE_SIMULATION_ENABLED=false` y `HABITTRACK_DATE_SIMULATION_DAYS=0`. Los cambios hechos en la interfaz solo duran hasta reiniciar Flask; al iniciar, se aplican las variables de entorno. El simulador y su ruta de control quedan deshabilitados si `HABITTRACK_ENV` no es `development`.

## Datos y seguridad

La aplicación usa `habittrack.db` en la carpeta del proyecto y conserva sus tablas `Users`, `Habits` y `HabitLogs`. No se eliminan ni se recrean las cuentas o los registros. Las contraseñas existentes se verifican con el mismo hash PBKDF2. Las rutas privadas requieren sesión, los cambios requieren token CSRF y las consultas de hábitos filtran por usuario.

Si la base ya tiene cuentas, inicia sesión con una de ellas. Si la base está vacía, crea una cuenta desde **Crear cuenta**. La clave de Flask se obtiene de `HABITTRACK_SECRET_KEY`; `run.bat` genera una clave aleatoria para cada ejecución del servidor.

## Funciones

- Inicio de sesión, registro y cierre de sesión.
- Crear, editar y eliminar hábitos, además de hábitos sugeridos.
- Agregar progreso diario acumulativo o corregir el total.
- Historial, rachas y estadísticas semanales con gráfica local.
- Diseño adaptable para escritorio y móvil.

Las páginas web están en `templates/`, los estilos y JavaScript en `static/`, las rutas Flask en `controllers/`, y los modelos y conexión SQLite existentes se reutilizan.
