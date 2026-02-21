from flask import Flask, make_response
from flaskext.mysql import MySQL
from flask import render_template, redirect, request, Response, session, url_for, flash, jsonify
import os
import io
import pandas as pd
from fpdf import FPDF
import webbrowser
from werkzeug.utils import secure_filename 
from datetime import date
from datetime import datetime
from werkzeug.utils import redirect
from werkzeug.security import generate_password_hash, check_password_hash
import hashlib 
import re
import pymysql

app = Flask(__name__)
app.secret_key = 'many random bytes'

#CONEXION CON LA BASE DE DATOS PARA EL INICIO DE SESION#

mysql = MySQL()
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = ''
app.config['MYSQL_DATABASE_DB'] = 'preescolar'
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
mysql.init_app(app)


@app.route('/principal')
def principal():
	return render_template('home.html')

#@app.route('/principal2')
#def principal2():
	#return render_template('principal2.html')


@app.route('/Login', methods=['GET', 'POST'])
def login():
	if request.method == 'POST':
		username = request.form['username']
		password = request.form['password']
		rol = request.form['rol']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute('SELECT * FROM usuarios WHERE username = %s AND password = %s AND rol = %s', (username, password, rol))
		if not cursor.fetchone():
			flash("¡Ha ocurrido un error. Los datos ingresados no coinciden!")
			return render_template('alerta3.html')
		elif not username or not password or not rol:
			flash("¡Los campos no deben estar vacios!")
			return render_template('alerta4.html')
		else:
			if(request.form["username"]=="admin123" and request.form["password"]=="123" and request.form["rol"]=="admin"):
				flash("¡Login Exitoso. Bienvenido Administrador!")
				return redirect(url_for('Usuarios'))
				#return render_template('usuarios.html')
			else:
				if(request.form["username"]=="director123" and request.form["password"]=="123" and request.form["rol"]=="director"):
					flash("¡Login Exitoso. Bienvenido Director!")
					return redirect(url_for('Usuarios'))
				else:
					if(request.form["username"]=="docente123" and request.form["password"]=="123" and request.form["rol"]=="docente"):
						flash("¡Login Exitoso. Bienvenido Docente!")
						return redirect(url_for('Planificacion2'))
	else:
		request.method == 'GET'
		return render_template('Login.html')


@app.route('/acceso_registro', methods=['GET','POST'])
def acceso_registro():
	conn = mysql.connect()
	cursor = conn.cursor()
	if request.method=='POST':
		if(request.form["username"]=="" and request.form["password"]=="" and request.form["rol"]==""):
			flash("¡Los campos no deben estar vacios!")
			return render_template('alerta2.html')
		else:
			if(request.form["username"]!="" and request.form["password"]!="" and request.form["rol"]!=""):
				username=request.form["username"]
				password=request.form["password"]
				rol = request.form['rol']
				cursor.execute('SELECT * FROM usuarios WHERE username = %s AND password = %s AND rol = %s', (username, password, rol))
				datos=cursor.fetchone()
				if datos:
					flash("¡Ha ocurrido un error. Los datos ingresados ya existen!")
					return render_template('alerta1.html')
				else:
					if not datos:
						flash("¡Registro exitoso. Inicie Sesión para ingresar!") 
						cursor.execute("INSERT INTO usuarios (username, password, rol) VALUES (%s, %s, %s)",(username, password, rol))
						conn.commit()
						conn.close()
						return render_template('Login.html')
	elif request.form=='GET':
		flash("Los campos no deben estar vacios. Ingrese de nuevo los datos!")
		return render_template('registro.html')
	return render_template('registro.html')


@app.route('/Usuarios')
def Usuarios():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM usuarios")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('usuarios.html', usuarios=data)
	#return redirect(url_for('Usuarios'))

@app.route('/Usuarios2')
def Usuarios2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM usuarios")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('usuarios2.html', usuarios=data)


@app.route('/crear_usuario', methods = ['POST'])
def crear_usuario():
	if request.method == "POST":
		flash("Cuenta de Usuario Creada Satisfactoriamente!!!")
		username=request.form["username"]
		password=request.form["password"]
		rol = request.form['rol']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO usuarios (username, password, rol) VALUES (%s, %s, %s)", (username, password, rol))
		conn.commit()
		return redirect(url_for('Usuarios'))


@app.route('/eliminar_usuario/<string:id_data>', methods = ['GET'])
def eliminar_usuario(id_data):
	flash("Datos del Usuario Eliminados Correctamente!!!")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM usuarios WHERE id_usuario=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Usuarios'))


@app.route('/editar_usuario', methods= ['POST', 'GET'])
def editar_usuario():
	if request.method == 'POST':
		id_data = request.form['id_usuario']
		username = request.form['username']
		password = request.form['password']
		rol = request.form['rol']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""
		UPDATE usuarios SET username=%s, password=%s, rol=%s
		WHERE id_usuario=%s
		""", (username, password, rol, id_data))
		conn.commit()
		cursor.close()
		conn.close()
		flash("Datos del Usuario Editados Correctamente!!!")
		return redirect(url_for('Usuarios'))

@app.route('/buscar_usuario', methods= ['POST', 'GET'])
def buscar_usuario():
	resultados = []
	busqueda = ""
	if request.method == 'POST':
		busqueda = request.form.get('query', '')
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("SELECT id_usuario, username, password, rol FROM usuarios")
		#cursor.execute("SELECT * FROM usuarios WHERE id_usuario LIKE %s OR username LIKE %s OR password LIKE %s OR rol LIKE %s", (f"%{busqueda}%", f"%{busqueda}%"))
		resultados = cursor.fetchall()
		cursor.close()
		conn.close()
	return render_template('buscar-usuarios.html', usuarios=resultados, query=busqueda)

@app.route('/exportarExcel_usuarios')
def exportarExcel_usuarios():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id_usuario, username, password, rol FROM usuarios")
    datos = cursor.fetchall() # Esto devuelve una lista de tuplas
    cursor.close()

    # VERIFICACIÓN: Si datos está vacío, detiene el proceso
    if not datos:
        return "Error: La base de datos no devolvió registros."

    # Crear el Excel
    df = pd.DataFrame(list(datos), columns=['ID', 'Usuario', 'Clave', 'Rol'])
    output = io.BytesIO()
    
    # Usar el engine openpyxl explícitamente
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    
    # CLAVE: Mover el puntero al inicio para que el navegador lea el contenido
    output.seek(0)
    
    return Response(
        output.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "inline; filename=reporteExcel_usuarios.xlsx"}
    )


#-----ADMINISTRAR USUARIOS-------------
@app.route('/administrar_usuarios', methods= ["GET", "POST"])
def administrar_usuarios():
	if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
		username = request.form['Username']
		password = request.form['Password']
		conn = mysql.connect()
		cursor = conn.cursor()
		current_time = datetime.datetime.now()
		cursor.execute("SELECT * FROM usuarios WHERE username = %s AND password = %s", [username, password])
		data = cursor.fetchall()
		conn.close()
	return render_template("administrar_usuarios.html", data=usuarios)
#----------------------------------


@app.route('/Representantes')
def Representantes():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM representantes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('representantes.html', representantes=data)

@app.route('/Representante2')
def Representante2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM representantes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('representantes2.html', representantes=data)


@app.route('/crear_representante', methods = ['POST'])
def crear_representante():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		cedula = request.form['cedula']
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		tlf = request.form['tlf']
		direccion = request.form['direccion']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO representantes (cedula, nombre, apellido, tlf, direccion, edad, sexo) VALUES (%s, %s, %s, %s, %s, %s, %s)", (cedula, nombre, apellido, tlf, direccion, edad, sexo))
		conn.commit()
		return redirect(url_for('Representantes'))

@app.route('/eliminar_representante/<string:id_data>', methods = ['GET'])
def eliminar_representante(id_data):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM representantes WHERE id_representante=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Representantes'))

@app.route('/editar_representante', methods= ['POST', 'GET'])
def editar_representante():
	if request.method == 'POST':
		id_data = request.form['id_representante']
		cedula = request.form['cedula']
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		tlf = request.form['tlf']
		direccion = request.form['direccion']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""UPDATE representantes SET cedula=%s, nombre=%s, apellido=%s, tlf=%s, direccion=%s, edad=%s, sexo=%s WHERE id_representante=%s""", (cedula, nombre, apellido, tlf, direccion, edad, sexo, id_data))
		flash("Datos modificados correctamente")
		return redirect(url_for('Representantes'))


@app.route('/Estudiantes')
def Estudiantes():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM estudiantes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('estudiantes.html', estudiantes=data)

@app.route('/Estudiantes2')
def Estudiantes2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM estudiantes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('estudiantes2.html', estudiantes=data)


@app.route('/crear_estudiante', methods = ['POST'])
def crear_estudiante():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		representante = request.form['representante']
		tlf_repre = request.form['tlf_repre']
		docente = request.form['docente']
		seccion = request.form['seccion']
		fecha_nac = request.form['fecha_nac']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO estudiantes (nombre, apellido, representante, tlf_repre, docente, seccion, fecha_nac, edad, sexo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", (nombre, apellido, representante, tlf_repre, docente, seccion, fecha_nac, edad, sexo))
		conn.commit()
		return redirect(url_for('Estudiantes'))

@app.route('/eliminar_estudiante/<string:id_data>', methods = ['GET'])
def eliminar_estudiante(id_data):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM estudiantes WHERE id_estudiante=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Estudiantes'))

@app.route('/editar_estudiante', methods= ['POST', 'GET'])
def editar_estudiante():
	if request.method == 'POST':
		id_data = request.form['id_estudiante']
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		representante = request.form['representante']
		tlf_repre = request.form['tlf_repre']
		docente = request.form['docente']
		seccion = request.form['seccion']
		fecha_nac = request.form['fecha_nac']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""UPDATE estudiantes SET nombre=%s, apellido=%s, representante=%s, tlf_representante=%s, docente=%s, seccion=%s, fecha_nac=%s, edad=%s, sexo=%s WHERE id_estudiante=%s""", (nombre, apellido, representante, tlf_repre, docente, seccion, fecha_nac, edad, sexo, id_data))
		flash("Datos modificados correctamente")
		return redirect(url_for('Estudiantes'))


@app.route('/Docentes')
def Docentes():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM docentes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('docentes.html', docentes=data)

@app.route('/Docentes2')
def Docentes2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM docentes")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('docentes2.html', docentes=data)


@app.route('/crear_docente', methods = ['POST'])
def crear_docente():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		cedula = request.form['cedula']
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		seccion = request.form['seccion']
		grado_instruccion = request.form['grado_instruccion']
		especialidad = request.form['especialidad']		
		tlf = request.form['tlf']
		direccion = request.form['direccion']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO docentes (cedula, nombre, apellido, seccion, grado_instruccion, especialidad, tlf, direccion, edad, sexo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", (cedula, nombre, apellido, seccion, grado_instruccion, especialidad, tlf, direccion, edad, sexo))
		conn.commit()
		return redirect(url_for('Docentes'))

@app.route('/eliminar_docente/<string:id_data>', methods = ['GET'])
def eliminar_docente(id_data):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM docentes WHERE id_docente=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Docentes'))

@app.route('/editar_docente', methods= ['POST', 'GET'])
def editar_docente():
	if request.method == 'POST':
		id_data = request.form['id_docente']
		cedula = request.form['cedula']
		nombre = request.form['nombre']
		apellido = request.form['apellido']
		seccion = request.form['seccion']
		grado_instruccion = request.form['grado_instruccion']
		especialidad = request.form['especialidad']	
		tlf = request.form['tlf']
		direccion = request.form['direccion']
		edad = request.form['edad']
		sexo = request.form['sexo']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""UPDATE docentes SET  cedula=%s, nombre=%s, apellido=%s, seccion=%s, grado_instruccion=%s, especialidad=%s, tlf=%s, direccion=%s, edad=%s, sexo=%s WHERE id_docente=%s""", (cedula, nombre, apellido, seccion, grado_instruccion, especialidad, tlf, direccion, edad, sexo, id_data))
		flash("Datos modificados correctamente")
		return redirect(url_for('Docentes'))

@app.route('/Secciones')
def Secciones():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM secciones") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('secciones.html', secciones=data)

@app.route('/Secciones2')
def Secciones2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM secciones") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('secciones2.html', secciones=data)

@app.route('/crear_seccion', methods = ['POST'])
def crear_seccion():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		docente = request.form['docente']
		grupo = request.form['grupo']
		varones = request.form['varones']
		hembras = request.form['hembras']
		matricula = request.form['matricula']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO secciones (docente, grupo, varones, hembras, matricula) VALUES (%s, %s, %s, %s, %s)", (docente, grupo, varones, hembras, matricula))
		conn.commit()
		return redirect(url_for('Secciones'))

@app.route('/eliminar_seccion/<string:id>', methods = ['GET'])
def eliminar_seccion(id):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM secciones WHERE id_seccion=%s", (id_seccion,))
	conn.commit()
	return redirect(url_for('Secciones'))

@app.route('/editar_seccion', methods= ['POST', 'GET'])
def editar_seccion():
	if request.method == 'POST':
		id_data = request.form['id_data']
		docente = request.form['docente']
		grupo = request.form['grupo']
		varones = request.form['varones']
		hembras = request.form['hembras']
		matricula = request.form['matricula']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""
			UPDATE secciones SET docente=%s, grupo=%s, varones=%s, hembras=%s, matricula=%s
			WHERE id_seccion=%s
			""", (docente, grupo, varones, hembras, matricula, id_seccion))
		flash("Datos modificados correctamente")
		return redirect(url_for('Secciones'))

@app.route('/Planificacion')
def Planificacion():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM contenidos") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('contenidos.html', contenidos=data)

@app.route('/Planificacion2')
def Planificacion2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM contenidos") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('contenidos2.html', contenidos=data)

@app.route('/crear_planificacion', methods = ['POST'])
def crear_planificacion():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		responsable = request.form['responsable']
		area = request.form['area']
		componente = request.form['componente']
		enfasis = request.form['enfasis']
		objetivo = request.form['objetivo']
		aprendizaje = request.form['aprendizaje']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO contenidos (responsable, area, componente, enfasis, objetivo, aprendizaje) VALUES (%s, %s, %s, %s, %s, %s)", (responsable, area, componente, enfasis, objetivo, aprendizaje))
		conn.commit()
		return redirect(url_for('Planificacion'))

@app.route('/eliminar_planificacion/<string:id_data>', methods = ['GET'])
def eliminar_planificacion(id_data):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM contenidos WHERE id_contenido=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Planificacion'))

@app.route('/editar_planificacion', methods= ['POST', 'GET'])
def editar_planificacion():
	if request.method == 'POST':
		id_data = request.form['id_data']
		responsable = request.form['responsable']
		area = request.form['area']
		componente = request.form['componente']
		enfasis = request.form['enfasis']
		objetivo = request.form['objetivo']
		aprendizaje = request.form['aprendizaje']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""
			UPDATE contenidos SET responsable=%s, area=%s, componente=%s, enfasis=%s, objetivo=%s, aprendizaje=%s 
			WHERE id=%s
			""", (responsable, area, componente, enfasis, objetivo, aprendizaje, id_data))
		flash("Datos modificados correctamente")
		return redirect(url_for('Planificacion'))

@app.route('/exportarPDF_planificacion')
def exportarPDF_planificacion():
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("SELECT id_contenido, responsable, area, componente, enfasis, objetivo, aprendizaje FROM contenidos")
		registros = cursor.fetchall()
		cursor.close()
		conn.close()

		pdf = FPDF(orientation = 'L' , unit = 'mm' , format = 'A4')
		pdf.add_page()
		pdf.set_font('Arial', '', 15)
		pdf.set_fill_color(r=96, g=181, b=218)
		pdf.text(90,30,"PREESCOLAR CARMEN YENDY DE GUEVARA")
		pdf.text(110,40,"Reporte de Planificacion Academica")

		pdf.image('logo1.jpg',
			x = 25, y = 20,
			w = 50, h = 30)

		pdf.image('planificacion1.png',
			x = 220, y = 20,
			w = 50, h = 30)

		pdf.cell(w = 0, h = 50, border = 1, ln =1,
			align = 'C', fill = 0)

		pdf.set_font('Arial', 'UB', 10)

		pdf.cell(w = 10, h = 15, txt = 'ID',  border = 1,
			align = 'C', fill = 1)

		pdf.cell(w = 40, h = 15, txt = 'Responsable',  border = 1,
			align = 'C', fill = 0)

		pdf.cell(w = 40, h = 15, txt = 'Area',  border = 1,
			align = 'C', fill = 1)

		pdf.cell(w = 60, h = 15, txt = 'Componente',  border = 1,
			align = 'C', fill = 0)

		pdf.cell(w = 50, h = 15, txt = 'Enfasis',  border = 1,
			align = 'C', fill = 1)

		pdf.cell(w = 50, h = 15, txt = 'Objetivo',  border = 1,
			align = 'C', fill = 0)

		pdf.multi_cell(w = 0, h = 15, txt = 'Aprendizaje',  border = 1,
			align = 'C', fill = 1)

		for fila in registros:
			pdf.set_font('Arial', 'I' , 10)
			DATO1=fila[0]
			DATO2=fila[1]
			DATO3=fila[2]
			DATO4=fila[3]
			DATO5=fila[4]
			DATO6=fila[5]
			DATO7=fila[6]

			pdf.cell(w = 10, h = 15, txt = str(fila[0]),  border = 1,
				align = 'C', fill = 1)

			pdf.cell(w = 40, h = 15, txt = str(fila[1]),  border = 1,
				align = 'C', fill = 0)

			pdf.cell(w = 40, h = 15, txt = str(fila[2]),  border = 1,
				align = 'C', fill = 1)

			pdf.cell(w = 60, h = 15, txt = str(fila[3]),  border = 1,
				align = 'C', fill = 0)

			pdf.cell(w = 50, h = 15, txt = str(fila[4]),  border = 1,
				align = 'C', fill = 1)

			pdf.cell(w = 50, h = 15, txt = str(fila[5]),  border = 1,
				align = 'C', fill = 0)

			pdf.multi_cell(w = 0, h = 15, txt = str(fila[6]),  border = 1,
				align = 'C', fill = 1)
		pdf.set_font('Arial', 'I' , 10)
		#pdf_output = pdf.output(dest='S', 'reportePDF_planificacion.pdf')
		#response = make_response(pdf.output(dest='S'))
		pdf.output('reporte_planificacion.pdf')
		webbrowser.open_new('reporte_planificacion.pdf')
		#response.headers['Content-Type'] = 'application/pdf'
		#response.headers['Content-Disposition'] = 'attachment; filename=reporte_planificacion.pdf'
		return registros

@app.route('/exportarExcel_planificacion')
def exportarExcel_planificacion():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id_contenido, responsable, area, componente, enfasis, objetivo, aprendizaje FROM contenidos")
    datos = cursor.fetchall() # Esto devuelve una lista de tuplas
    cursor.close()

    # VERIFICACIÓN: Si datos está vacío, detiene el proceso
    if not datos:
        return "Error: La base de datos no devolvió registros."

    # Crear el Excel
    df = pd.DataFrame(list(datos), columns=['ID', 'Responsable', 'Area', 'Componente', 'Enfasis', 'Objetivo', 'Aprendizaje'])
    output = io.BytesIO()
    
    # Usar el engine openpyxl explícitamente
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    
    # CLAVE: Mover el puntero al inicio para que el navegador lea el contenido
    output.seek(0)
    
    return Response(
        output.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "inline; filename=reporteExcel_planificacion.xlsx"}
    )

@app.route('/Actividades')
def Actividades():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM actividades")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('actividades.html', actividades=data)

@app.route('/Actividades2')
def Actividades2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM actividades")
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('actividades2.html', actividades=data)


@app.route('/crear_actividad', methods = ['POST'])
def crear_actividad():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		tipo = request.form['tipo']
		descripcion = request.form['descripcion']
		responsable = request.form['responsable']
		recursos = request.form['recursos']
		espacio = request.form['espacio']
		fecha = request.form['fecha']
		hora_inicio = request.form['hora_inicio']
		hora_culminacion = request.form['hora_culminacion']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO actividades (tipo, descripcion, responsable, recursos, espacio, fecha, hora_inicio, hora_culminacion) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", (tipo, descripcion, responsable, recursos, espacio, fecha, hora_inicio, hora_culminacion))
		conn.commit()
		return redirect(url_for('Actividades'))

@app.route('/eliminar_actividad/<string:id_data>', methods = ['GET'])
def eliminar_actividad(id_data):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM actividades WHERE id_actividad=%s", (id_data,))
	conn.commit()
	return redirect(url_for('Actividades'))

@app.route('/editar_actividad', methods= ['POST', 'GET'])
def editar_actividad():
	if request.method == 'POST':
		id_data = request.form['id_data']
		tipo = request.form['tipo']
		descripcion = request.form['descripcion']
		responsable = request.form['responsable']
		recursos = request.form['recursos']
		espacio = request.form['espacio']
		fecha = request.form['fecha']
		hora_inicio = request.form['hora_inicio']
		hora_culminacion = request.form['hora_culminacion']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""UPDATE actividades SET tipo=%s, descripcion=%s, responsable=%s, recursos=%s, espacio=%s, fecha=%s, hora_inicio=%s, hora_culminacion=%s WHERE id_actividad=%s""", (tipo, descripcion, responsable, recursos, espacio, fecha, hora_inicio, hora_culminacion, id_data))
		flash("Datos modificados correctamente")
		return redirect(url_for('Actividades'))

@app.route('/exportarExcel_actividades')
def exportarExcel_actividades():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id_actividad, tipo, descripcion, responsable, recursos, espacio, fecha, hora_inicio, hora_culminacion FROM actividades")
    datos = cursor.fetchall() # Esto devuelve una lista de tuplas
    cursor.close()

    # VERIFICACIÓN: Si datos está vacío, detiene el proceso
    if not datos:
        return "Error: La base de datos no devolvió registros."

    # Crear el Excel
    df = pd.DataFrame(list(datos), columns=['ID', 'Tipo', 'Descripcion', 'Responsable', 'Recursos', 'Espacio', 'Fecha', 'Hora Inicio', 'Hora Culminacion'])
    output = io.BytesIO()
    
    # Usar el engine openpyxl explícitamente
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False)
    
    # CLAVE: Mover el puntero al inicio para que el navegador lea el contenido
    output.seek(0)
    
    return Response(
        output.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "inline; filename=reporteExcel_actividades.xlsx"}
    )

@app.route('/efemerides')
def efemerides():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM efemerides") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('efemerides.html', efemerides=data)

@app.route('/efemerides2')
def efemerides2():
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("SELECT * FROM efemerides") 
	data = cursor.fetchall()
	conn.commit()
	conn.close()
	return render_template('efemerides2.html', efemerides=data)

@app.route('/insertar_efemerides', methods = ['POST'])
def insertar_efemerides():
	if request.method == "POST":
		flash("Datos insertados correctamente")
		dia = request.form['dia']
		mes = request.form['mes']
		anio = request.form['anio']
		designacion = request.form['designacion']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("INSERT INTO efemerides (dia, mes, anio, designacion) VALUES (%s, %s, %s, %s)", (dia, mes, anio, designacion))
		conn.commit()
		return redirect(url_for('efemerides'))

@app.route('/eliminar_efemerides/<string:id>', methods = ['GET'])
def eliminar_efemerides(id):
	flash("Datos eliminados correctamente")
	conn = mysql.connect()
	cursor = conn.cursor()
	cursor.execute("DELETE FROM efemerides WHERE id=%s", (id,))
	conn.commit()
	return redirect(url_for('efemerides'))

@app.route('/update5', methods= ['POST', 'GET'])
def update5():
	if request.method == 'POST':
		id = request.form['id']
		dia = request.form['dia']
		mes = request.form['mes']
		anio = request.form['anio']
		designacion = request.form['designacion']
		conn = mysql.connect()
		cursor = conn.cursor()
		cursor.execute("""
			UPDATE efemerides SET dia=%s, mes=%s, anio=%s, designacion=%s  
			WHERE id=%s
			""", (dia, mes, anio, designacion, id))
		flash("Datos modificados correctamente")
		return redirect(url_for('efemerides'))

if __name__ == '__main__':
	app.run(debug=True, port=5000)
	#app.run(debug=True)


