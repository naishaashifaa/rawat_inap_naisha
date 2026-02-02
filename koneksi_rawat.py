import mysql.connector
from flask import Flask, request, render_template, redirect, send_file, flash, url_for, session
from datetime import datetime
from fpdf import FPDF
import os

app = Flask(__name__)
app.secret_key = 'nanana'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'db_transaksirawatinap_naisha'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def generate_id(prefix, table, coloumn):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(f"SELECT {coloumn} FROM {table} ORDER BY {coloumn} DESC LIMIT 1")
    last_id = cursor.fetchone()
    cursor.close()
    conn.close()

    if last_id:
        parts = last_id[0].split('-')
        num = int(parts[1]) + 1
        return f"{prefix}-{str(num).zfill(3)}"
    else:
        return f"{prefix}-001"

@app.route('/')
def home():
    return redirect(url_for('login_rawat'))

@app.route('/login', methods=['GET', 'POST'])
def login_rawat():
    error = ''
    if request.method == 'POST':
        username_naisha = request.form.get('username_naisha')
        password_naisha = request.form.get('password_naisha')
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM tb_user_naisha WHERE username_naisha=%s AND password_naisha=%s",
                (username_naisha, password_naisha)
            )
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            if user :
                session['loginnaisha'] = True
                session['username_naisha'] = user['username_naisha']
                session['password_naisha'] = user['password_naisha']

                return redirect(url_for('dashboard'))
            else :
                return render_template('login_rawat.html', error="Username atau Password Salah")
        except Exception as e:
            return f"Gagal koneksi ke database: {e}"
    return render_template('login_rawat.html')

@app.route('/dashboard')
def dashboard():
    if 'loginnaisha' not in session:
        return redirect(url_for('login_rawat'))

    return render_template('dashboard_rawat.html')

@app.route('/transaksi')
def transaksi():
    if 'loginnaisha' not in session:
        return redirect(url_for('login_rawat'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tb_transaksi_naisha")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('transaksi_rawat.html', transaksi=result)
    except Exception as e:
        return f"Gagal koneksi ke database: {e}"

@app.route('/tambahtransaksi', methods=['GET', 'POST'])
def tambahtransaksi():
    if request.method == 'POST':
        id_transaksi_naisha = request.form.get('id_transaksi_naisha')
        id_rawat_naisha = request.form.get('id_rawat_naisha')
        id_pasien_naisha = request.form.get('id_pasien_naisha')
        nama_pasien_naisha = request.form.get('nama_pasien_naisha')
        id_kamar_naisha = request.form.get('id_kamar_naisha')
        harga_naisha = request.form.get('harga_naisha')
        tgl_masuk_naisha = request.form.get('tgl_masuk_naisha')
        tgl_keluar_naisha = request.form.get('tgl_keluar_naisha')
        total_biaya_naisha = request.form.get('total_biaya_naisha')
        status_pembayaran_naisha = request.form.get('status_pembayaran_naisha')
        tgl_naisha = request.form.get('tgl_naisha')
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id_transaksi_naisha FROM tb_transaksi_naisha ORDER BY id_transaksi_naisha DESC LIMIT 1
            """)

            last_id = cursor.fetchone()


            if last_id is None :
                id_transaksi_naisha = "TS001"
            else:
                last_number = int(last_id [0][3:])
                new_number = last_number + 1
                id_transaksi_naisha = f"TS{new_number:03d}"

            cursor.execute("""
                INSERT INTO tb_transaksi_naisha (id_transaksi_naisha, id_rawat_naisha, id_pasien_naisha, nama_pasien_naisha, id_kamar_naisha, harga_naisha, tgl_masuk_naisha, tgl_keluar_naisha, total_biaya_naisha, status_pembayaran_naisha, tgl_naisha)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (id_transaksi_naisha, id_rawat_naisha, id_pasien_naisha, nama_pasien_naisha, id_kamar_naisha, harga_naisha, tgl_masuk_naisha, tgl_keluar_naisha, total_biaya_naisha, status_pembayaran_naisha, tgl_naisha))
            conn.commit()
            cursor.close()
            conn.close()
            return redirect(url_for('transaksi'))
        except Exception as e:
            return f"Gagal menambah data: {e}"
    return render_template('tambahtransaksi_rawat.html')

@app.route('/edittransaksi/<id_transaksi_naisha>', methods=['GET', 'POST'])
def edit_transaksi(id_transaksi_naisha):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tb_transaksi_naisha WHERE id_transaksi_naisha = %s", (id_transaksi_naisha,))
    transaksi = cursor.fetchone()

    if not transaksi:
        cursor.close()
        conn.close()
        return f"Data dengan id transaksi id {id_transaksi_naisha} tidak ditemukan."

    if request.method == 'POST':
        id_rawat_naisha = request.form.get('id_rawat_naisha')
        id_pasien_naisha = request.form.get('id_pasien_naisha')
        nama_pasien_naisha = request.form.get('nama_pasien_naisha')
        id_kamar_naisha = request.form.get('id_kamar_naisha')
        harga_naisha = request.form.get('harga_naisha')
        tgl_masuk_naisha = request.form.get('tgl_masuk_naisha')
        tgl_keluar_naisha = request.form.get('tgl_keluar_naisha')
        total_biaya_naisha = request.form.get('total_biaya_naisha')
        status_pembayaran_naisha = request.form.get('status_pembayaran_naisha')
        tgl_naisha = request.form.get('tgl_naisha')

        update_query = """
            UPDATE tb_transaksi_naisha
            SET id_rawat_naisha=%s, id_pasien_naisha=%s, nama_pasien_naisha=%s, id_kamar_naisha=%s, harga_naisha=%s, tgl_masuk_naisha=%s, tgl_keluar_naisha=%s, total_biaya_naisha=%s, status_pembayaran_naisha=%s, tgl_naisha=%s
            WHERE id_transaksi_naisha=%s
        """
        cursor.execute(update_query, (id_rawat_naisha, id_pasien_naisha, nama_pasien_naisha, id_kamar_naisha, harga_naisha, tgl_masuk_naisha, tgl_keluar_naisha, total_biaya_naisha, status_pembayaran_naisha, tgl_naisha, id_transaksi_naisha))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('transaksi'))

    cursor.close()
    conn.close()
    return render_template('edithapus_transaksi_rawat.html', transaksi=transaksi)

@app.route('/hapustransaksi/<id_transaksi_naisha>')
def hapus_transaksi(id_transaksi_naisha):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tb_transaksi_naisha WHERE id_transaksi_naisha = %s", (id_transaksi_naisha,))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('transaksi'))
    except Exception as e:
        return f"Gagal menghapus data: {e}"

@app.route('/pasien')
def pasien():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tb_pasien_naisha")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('pasien_rawat.html', pasien=result)
    except Exception as e:
        return f"Gagal koneksi ke database: {e}"

@app.route("/cetak_pasien")
def cetak_pasien():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id_pasien_naisha, nama_naisha FROM tb_pasien_naisha')
    pasien = cursor.fetchall()

    class PDF(FPDF):
        def header(self):
            self.set_font('DejaVu', '', 16)
            self.set_text_color(30, 64, 175)
            self.cell(0, 10, "Laporan Data Pasien", ln=True, align='C')
            self.ln(2)
            self.set_draw_color(30, 64, 175)
            self.set_line_width(1)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)

        def footer(self):
            self.set_y(-15)
            self.set_font('DejaVu', '', 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, f'Halaman {self.page_no()}', align='C')

    pdf = PDF()
    pdf.add_font('DejaVu', '', os.path.join('fonts', 'DejaVuSans.ttf'), uni=True)
    pdf.set_font('DejaVu', '', 12)
    pdf.add_page()
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 10, "ID Pasien", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Nama Pasien", border=1, align='C', fill=True)
    pdf.ln()
    pdf.set_text_color(0, 0, 0)
    for row in pasien:
        pdf.cell(40, 10, str(row['id_pasien_naisha']), border=1, align='C')
        pdf.cell(120, 10, row['nama_naisha'], border=1)
        pdf.ln()
    pdf_path = "laporan_pasien.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True)

@app.route("/cetak_transaksi")
def cetak_transaksi():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id_transaksi_naisha, id_rawat_naisha, id_pasien_naisha, nama_pasien_naisha, id_kamar_naisha, harga_naisha, tgl_masuk_naisha, tgl_keluar_naisha, total_biaya_naisha, status_pembayaran_naisha, tgl_naisha FROM tb_transaksi_naisha')
    transaksi = cursor.fetchall()

    class PDF(FPDF):
        def header(self):
            self.set_font('DejaVu', '', 16)
            self.set_text_color(30, 64, 175)
            self.cell(0, 10, "Laporan Data Transaksi", ln=True, align='C')
            self.ln(2)
            self.set_draw_color(30, 64, 175)
            self.set_line_width(1)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)

        def footer(self):
            self.set_y(-15)
            self.set_font('DejaVu', '', 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, f'Halaman {self.page_no()}', align='C')

    pdf = PDF()
    pdf.add_font('DejaVu', '', os.path.join('fonts', 'DejaVuSans.ttf'), uni=True)
    pdf.set_font('DejaVu', '', 12)
    pdf.add_page()
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 10, "ID Transaksi", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Id Rawat", border=1, align='C', fill=True)
    pdf.cell(40, 10, "ID Pasien", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Nama Pasien", border=1, align='C', fill=True)
    pdf.cell(40, 10, "ID Kamar", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Harga", border=1, align='C', fill=True)
    pdf.cell(40, 10, "Tanggal Masuk", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Tanggal Keluar", border=1, align='C', fill=True)
    pdf.cell(40, 10, "Total Biaya", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Status Pembayaran", border=1, align='C', fill=True)
    pdf.cell(40, 10, "Tanggal", border=1, align='C', fill=True)
    pdf.ln()
    pdf.set_text_color(0, 0, 0)
    for row in transaksi:
        pdf.cell(40, 10, str(row['id_transaksi_naisha']), border=1, align='C')
        pdf.cell(40, 10, str(row['id_rawat_naisha']), border=1, align='C')
        pdf.cell(40, 10, str(row['id_pasien_naisha']), border=1, align='C')
        pdf.cell(120, 10, row['nama_pasien_naisha'], border=1)
        pdf.cell(40, 10, str(row['id_kamar_naisha']), border=1, align='C')
        pdf.cell(120, 10, str(row['harga_naisha']), border=1, align='C')
        pdf.cell(120, 10, str(row['tgl_masuk_naisha']), border=1, align='C')
        pdf.cell(120, 10, str(row['tgl_keluar_naisha']), border=1, align='C')
        pdf.cell(120, 10, str(row['total_biaya_naisha']), border=1, align='C')
        pdf.cell(120, 10, row['status_pembayaran_naisha'], border=1)
        pdf.cell(120, 10, str(row['tgl_naisha']), border=1, align='C')
        pdf.ln()
    pdf_path = "laporan_transaksi.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True)


@app.route('/bayar/<id_rawat_naisha>')
def proses_bayar(id_rawat):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT ri.*, k.harga_naisha
        FROM tb_rawat_inap_naisha ri 
        JOIN tb_kamar_naisha k ON ri.id_kamar_naisha = k.id_kamar_naisha
        WHERE ri.id_rawat_naisha = %s""", (id_rawat_naisha,))
    row = cursor.fetchone()
    
    if row:
        selisih = row['tgl_keluar_naisha'] - row['tgl_masuk_naisha']
        durasi = max(selisih.days, 1)
        total_biaya = durasi * row['harga_naisha']
        tgl_skrg = datetime.now().strftime('%Y-%m-%d')
        
        sql = "INSERT INTO tb_transaksi_naisha (id_pasien_naisha, total_biaya_naisha, status_pembayaran_naisha, tgl_naisha) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (row['id_pasien_naisha'], total_biaya_naisha, 1, tgl_skrg))
        conn.commit()
        flash(f"Transaksi Berhasil! Total Biaya: Rp {total_biaya_naisha:,.0f}")
    
    cursor.close()
    conn.close()
    return redirect('/transaksi')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_rawat'))
    
if __name__ == '__main__':
    app.run(debug=True)