# 🏋️ FitControl – Sistema de Gestión de Entrenamiento

Aplicación web desarrollada con **Python (Flask)** y **SQLite** para gestionar rutinas de entrenamiento, ejercicios y seguimiento del progreso físico.

---

## 📁 Estructura del proyecto

```
fitcontrol/
│
├── app.py                  ← Backend Flask (rutas, lógica, BD)
├── requirements.txt        ← Dependencias
├── database.db             ← Se crea automáticamente al correr
│
├── templates/
│   ├── base.html           ← Layout con sidebar (reutilizable)
│   ├── login.html          ← Iniciar sesión
│   ├── registro.html       ← Crear cuenta
│   ├── dashboard.html      ← Panel principal
│   ├── rutinas.html        ← CRUD rutinas
│   ├── ejercicios.html     ← CRUD ejercicios por rutina
│   ├── progreso.html       ← Registrar y ver historial de peso
│   ├── perfil.html         ← Editar perfil de usuario
│   └── calorias.html       ← Módulo complementario: análisis calórico
│
└── static/
    └── css/
        └── style.css       ← Estilos globales
```

---

## ⚙️ Instalación y ejecución

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación
```bash
python app.py
```

### 3. Abrir en el navegador
```
http://127.0.0.1:5000
```

---

## 🗄️ Base de datos (SQLite)

Tabla `usuarios`:
| Campo | Tipo | Descripción |
|---|---|---|
| id_usuario | INTEGER PK | Identificador único |
| nombre | TEXT | Nombre completo |
| correo | TEXT UNIQUE | Correo electrónico |
| contrasena | TEXT | Contraseña hasheada (SHA-256) |
| peso | REAL | Peso en kg |
| estatura | REAL | Estatura en cm |
| edad | INTEGER | Edad |
| sexo | TEXT | M / F |
| actividad | TEXT | Nivel de actividad |
| fecha_reg | TEXT | Fecha de registro |

Tabla `rutinas`, `ejercicios`, `progreso` → ver app.py

---

## 🚀 Módulos

| Módulo | Descripción |
|---|---|
| 👤 Usuarios | Registro, login, logout, perfil |
| 🏋️ Rutinas | Crear, editar, eliminar, listar |
| 💪 Ejercicios | CRUD por rutina, series/reps/peso |
| 📈 Progreso | Historial de peso con observaciones |
| 🔥 Calorías | Módulo complementario: TMB + IMC + recomendaciones |

---

## 🔥 Rutas Flask

| Ruta | Método | Descripción |
|---|---|---|
| `/login` | GET/POST | Iniciar sesión |
| `/registro` | GET/POST | Crear cuenta |
| `/logout` | GET | Cerrar sesión |
| `/dashboard` | GET | Panel principal |
| `/rutinas` | GET | Listar rutinas |
| `/rutinas/crear` | POST | Crear rutina |
| `/rutinas/editar/<id>` | POST | Editar rutina |
| `/rutinas/eliminar/<id>` | GET | Eliminar rutina |
| `/ejercicios/<id_rutina>` | GET | Ver ejercicios de rutina |
| `/ejercicios/agregar/<id>` | POST | Agregar ejercicio |
| `/ejercicios/editar/<id>/<rutina>` | POST | Editar ejercicio |
| `/ejercicios/eliminar/<id>/<rutina>` | GET | Eliminar ejercicio |
| `/progreso` | GET | Historial de progreso |
| `/progreso/registrar` | POST | Registrar peso |
| `/progreso/eliminar/<id>` | GET | Eliminar registro |
| `/perfil` | GET/POST | Ver y editar perfil |
| `/calorias` | GET/POST | Análisis calórico |
