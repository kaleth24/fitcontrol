from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'fitcontrol_secret_2024'

DATABASE = 'database.db'

# ─── BASE DE DATOS ───────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario   INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre       TEXT    NOT NULL,
            correo       TEXT    NOT NULL UNIQUE,
            contrasena   TEXT    NOT NULL,
            peso         REAL,
            estatura     REAL,
            edad         INTEGER,
            sexo         TEXT,
            actividad    TEXT,
            fecha_reg    TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS rutinas (
            id_rutina    INTEGER PRIMARY KEY AUTOINCREMENT,
            id_usuario   INTEGER NOT NULL,
            nombre       TEXT    NOT NULL,
            descripcion  TEXT,
            fecha_creacion TEXT  DEFAULT (datetime('now')),
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
        );

        CREATE TABLE IF NOT EXISTS ejercicios (
            id_ejercicio INTEGER PRIMARY KEY AUTOINCREMENT,
            id_rutina    INTEGER NOT NULL,
            nombre       TEXT    NOT NULL,
            series       INTEGER,
            repeticiones INTEGER,
            peso_kg      REAL,
            notas        TEXT,
            FOREIGN KEY (id_rutina) REFERENCES rutinas(id_rutina)
        );

        CREATE TABLE IF NOT EXISTS progreso (
            id_progreso  INTEGER PRIMARY KEY AUTOINCREMENT,
            id_usuario   INTEGER NOT NULL,
            peso         REAL    NOT NULL,
            observacion  TEXT,
            fecha        TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
        );
    ''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ─── HELPERS ─────────────────────────────────────────────────────────────────

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── AUTENTICACIÓN ───────────────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form['correo']
        contrasena = hash_password(request.form['contrasena'])
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM usuarios WHERE correo=? AND contrasena=?',
            (correo, contrasena)
        ).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id_usuario']
            session['nombre']  = user['nombre']
            return redirect(url_for('dashboard'))
        flash('Correo o contraseña incorrectos', 'error')
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre    = request.form['nombre']
        correo    = request.form['correo']
        contrasena = hash_password(request.form['contrasena'])
        try:
            conn = get_db()
            conn.execute(
                'INSERT INTO usuarios (nombre, correo, contrasena) VALUES (?,?,?)',
                (nombre, correo, contrasena)
            )
            conn.commit()
            conn.close()
            flash('Cuenta creada exitosamente. Inicia sesión.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Ese correo ya está registrado.', 'error')
    return render_template('registro.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ─── DASHBOARD ───────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    uid = session['user_id']
    conn = get_db()
    total_rutinas   = conn.execute('SELECT COUNT(*) FROM rutinas WHERE id_usuario=?', (uid,)).fetchone()[0]
    total_ejercicios = conn.execute(
        'SELECT COUNT(*) FROM ejercicios e JOIN rutinas r ON e.id_rutina=r.id_rutina WHERE r.id_usuario=?', (uid,)
    ).fetchone()[0]
    ultimo_progreso = conn.execute(
        'SELECT * FROM progreso WHERE id_usuario=? ORDER BY fecha DESC LIMIT 1', (uid,)
    ).fetchone()
    historial = conn.execute(
        'SELECT peso, fecha FROM progreso WHERE id_usuario=? ORDER BY fecha DESC LIMIT 7', (uid,)
    ).fetchall()
    conn.close()
    return render_template('dashboard.html',
        total_rutinas=total_rutinas,
        total_ejercicios=total_ejercicios,
        ultimo_progreso=ultimo_progreso,
        historial=historial
    )

# ─── RUTINAS ─────────────────────────────────────────────────────────────────

@app.route('/rutinas')
@login_required
def rutinas():
    uid = session['user_id']
    conn = get_db()
    lista = conn.execute(
        'SELECT * FROM rutinas WHERE id_usuario=? ORDER BY fecha_creacion DESC', (uid,)
    ).fetchall()
    conn.close()
    return render_template('rutinas.html', rutinas=lista)

@app.route('/rutinas/crear', methods=['POST'])
@login_required
def crear_rutina():
    uid = session['user_id']
    nombre = request.form['nombre']
    descripcion = request.form.get('descripcion', '')
    conn = get_db()
    conn.execute('INSERT INTO rutinas (id_usuario, nombre, descripcion) VALUES (?,?,?)',
                 (uid, nombre, descripcion))
    conn.commit()
    conn.close()
    flash('Rutina creada correctamente.', 'success')
    return redirect(url_for('rutinas'))

@app.route('/rutinas/editar/<int:id>', methods=['POST'])
@login_required
def editar_rutina(id):
    uid = session['user_id']
    nombre = request.form['nombre']
    descripcion = request.form.get('descripcion', '')
    conn = get_db()
    conn.execute(
        'UPDATE rutinas SET nombre=?, descripcion=? WHERE id_rutina=? AND id_usuario=?',
        (nombre, descripcion, id, uid)
    )
    conn.commit()
    conn.close()
    flash('Rutina actualizada.', 'success')
    return redirect(url_for('rutinas'))

@app.route('/rutinas/eliminar/<int:id>')
@login_required
def eliminar_rutina(id):
    uid = session['user_id']
    conn = get_db()
    conn.execute('DELETE FROM ejercicios WHERE id_rutina=?', (id,))
    conn.execute('DELETE FROM rutinas WHERE id_rutina=? AND id_usuario=?', (id, uid))
    conn.commit()
    conn.close()
    flash('Rutina eliminada.', 'success')
    return redirect(url_for('rutinas'))

# ─── EJERCICIOS ──────────────────────────────────────────────────────────────

@app.route('/ejercicios/<int:id_rutina>')
@login_required
def ejercicios(id_rutina):
    uid = session['user_id']
    conn = get_db()
    rutina = conn.execute(
        'SELECT * FROM rutinas WHERE id_rutina=? AND id_usuario=?', (id_rutina, uid)
    ).fetchone()
    if not rutina:
        flash('Rutina no encontrada.', 'error')
        return redirect(url_for('rutinas'))
    lista = conn.execute(
        'SELECT * FROM ejercicios WHERE id_rutina=?', (id_rutina,)
    ).fetchall()
    conn.close()
    return render_template('ejercicios.html', rutina=rutina, ejercicios=lista)

@app.route('/ejercicios/agregar/<int:id_rutina>', methods=['POST'])
@login_required
def agregar_ejercicio(id_rutina):
    nombre = request.form['nombre']
    series = request.form.get('series', 0)
    reps   = request.form.get('repeticiones', 0)
    peso   = request.form.get('peso_kg', 0)
    notas  = request.form.get('notas', '')
    conn = get_db()
    conn.execute(
        'INSERT INTO ejercicios (id_rutina, nombre, series, repeticiones, peso_kg, notas) VALUES (?,?,?,?,?,?)',
        (id_rutina, nombre, series, reps, peso, notas)
    )
    conn.commit()
    conn.close()
    flash('Ejercicio agregado.', 'success')
    return redirect(url_for('ejercicios', id_rutina=id_rutina))

@app.route('/ejercicios/editar/<int:id>/<int:id_rutina>', methods=['POST'])
@login_required
def editar_ejercicio(id, id_rutina):
    nombre = request.form['nombre']
    series = request.form.get('series', 0)
    reps   = request.form.get('repeticiones', 0)
    peso   = request.form.get('peso_kg', 0)
    notas  = request.form.get('notas', '')
    conn = get_db()
    conn.execute(
        'UPDATE ejercicios SET nombre=?, series=?, repeticiones=?, peso_kg=?, notas=? WHERE id_ejercicio=?',
        (nombre, series, reps, peso, notas, id)
    )
    conn.commit()
    conn.close()
    flash('Ejercicio actualizado.', 'success')
    return redirect(url_for('ejercicios', id_rutina=id_rutina))

@app.route('/ejercicios/eliminar/<int:id>/<int:id_rutina>')
@login_required
def eliminar_ejercicio(id, id_rutina):
    conn = get_db()
    conn.execute('DELETE FROM ejercicios WHERE id_ejercicio=?', (id,))
    conn.commit()
    conn.close()
    flash('Ejercicio eliminado.', 'success')
    return redirect(url_for('ejercicios', id_rutina=id_rutina))

# ─── PROGRESO ────────────────────────────────────────────────────────────────

@app.route('/progreso')
@login_required
def progreso():
    uid = session['user_id']
    conn = get_db()
    historial = conn.execute(
        'SELECT * FROM progreso WHERE id_usuario=? ORDER BY fecha DESC', (uid,)
    ).fetchall()
    conn.close()
    return render_template('progreso.html', historial=historial)

@app.route('/progreso/registrar', methods=['POST'])
@login_required
def registrar_progreso():
    uid = session['user_id']
    peso = request.form['peso']
    obs  = request.form.get('observacion', '')
    conn = get_db()
    conn.execute('INSERT INTO progreso (id_usuario, peso, observacion) VALUES (?,?,?)',
                 (uid, peso, obs))
    conn.commit()
    conn.close()
    flash('Progreso registrado.', 'success')
    return redirect(url_for('progreso'))

@app.route('/progreso/eliminar/<int:id>')
@login_required
def eliminar_progreso(id):
    uid = session['user_id']
    conn = get_db()
    conn.execute('DELETE FROM progreso WHERE id_progreso=? AND id_usuario=?', (id, uid))
    conn.commit()
    conn.close()
    flash('Registro eliminado.', 'success')
    return redirect(url_for('progreso'))

# ─── PERFIL ──────────────────────────────────────────────────────────────────

@app.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    uid = session['user_id']
    conn = get_db()
    if request.method == 'POST':
        nombre    = request.form.get('nombre', '')
        peso      = request.form.get('peso') or None
        estatura  = request.form.get('estatura') or None
        edad      = request.form.get('edad') or None
        sexo      = request.form.get('sexo') or None
        actividad = request.form.get('actividad') or None
        conn.execute(
            'UPDATE usuarios SET nombre=?, peso=?, estatura=?, edad=?, sexo=?, actividad=? WHERE id_usuario=?',
            (nombre, peso, estatura, edad, sexo, actividad, uid)
        )
        conn.commit()
        session['nombre'] = nombre
        flash('Perfil actualizado.', 'success')
    user = conn.execute('SELECT * FROM usuarios WHERE id_usuario=?', (uid,)).fetchone()
    conn.close()
    if user is None:
        session.clear()
        flash('Sesion invalida. Inicia sesion nuevamente.', 'error')
        return redirect(url_for('login'))
    return render_template('perfil.html', user=user)

# ─── CALORÍAS ────────────────────────────────────────────────────────────────

@app.route('/calorias', methods=['GET', 'POST'])
@login_required
def calorias():
    uid = session['user_id']
    conn = get_db()
    user = conn.execute('SELECT * FROM usuarios WHERE id_usuario=?', (uid,)).fetchone()
    conn.close()

    resultado = None
    if request.method == 'POST':
        try:
            peso      = float(request.form['peso'])
            estatura  = float(request.form['estatura'])  # cm
            edad      = int(request.form['edad'])
            sexo      = request.form['sexo']
            actividad = request.form['actividad']

            # Harris-Benedict
            if sexo == 'M':
                tmb = 88.362 + (13.397 * peso) + (4.799 * estatura) - (5.677 * edad)
            else:
                tmb = 447.593 + (9.247 * peso) + (3.098 * estatura) - (4.330 * edad)

            factores = {
                'sedentario':     1.2,
                'ligero':         1.375,
                'moderado':       1.55,
                'activo':         1.725,
                'muy_activo':     1.9
            }
            factor = factores.get(actividad, 1.2)
            calorias_dia = round(tmb * factor)
            imc = round(peso / ((estatura / 100) ** 2), 1)

            if imc < 18.5:
                estado_imc = 'bajo_peso'
                mensaje = '⚠️ Tu peso está por debajo del rango saludable. Debes aumentar tu consumo calórico.'
                color   = '#f59e0b'
            elif imc < 25:
                estado_imc = 'normal'
                mensaje = '✅ ¡Estás en un rango saludable! Mantén tu alimentación actual.'
                color   = '#10b981'
            elif imc < 30:
                estado_imc = 'sobrepeso'
                mensaje = '⚠️ Tienes sobrepeso leve. Considera reducir ligeramente tu consumo calórico.'
                color   = '#f59e0b'
            else:
                estado_imc = 'obesidad'
                mensaje = '🔴 Tu IMC indica obesidad. Consulta un profesional y reduce calorías.'
                color   = '#ef4444'

            resultado = {
                'calorias': calorias_dia,
                'imc':      imc,
                'estado':   estado_imc,
                'mensaje':  mensaje,
                'color':    color,
                'tmb':      round(tmb),
                'deficit':  calorias_dia - 500,
                'superavit': calorias_dia + 300,
            }
        except Exception as e:
            flash(f'Error en el cálculo: {str(e)}', 'error')

    return render_template('calorias.html', user=user, resultado=resultado)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
