from flask import Flask, render_template, request, redirect, url_for
import os
from werkzeug.utils import secure_filename

from database import (
    hayvanlari_getir,
    tek_hayvan_getir,
    hayvan_ekle,
    hayvan_guncelle,
    hayvan_sil,
    sahip_ekle,
    sahiplenme_ekle,
    hayvan_sahipli_yap
)

app = Flask(__name__)

UPLOAD_FOLDER = 'static/foto'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ----------------------------------------------------
# ANA SAYFA
# ----------------------------------------------------
@app.route('/')
def anasayfa():
    veriler = hayvanlari_getir("tumu")
    return render_template('base.html', hayvanlar=veriler, baslik="Tüm Hayvanlar")


# ----------------------------------------------------
# YENİ HAYVAN EKLE
# ----------------------------------------------------
@app.route('/hayvan_ekle', methods=['GET', 'POST'])
def hayvan_ekle_sayfa():
    if request.method == 'POST':
        ad = request.form['ad']
        tur = request.form['tur']
        cins = request.form['cins']
        yas = request.form['yas']
        cinsiyet = request.form['cinsiyet']
        saglik = request.form['saglik']

        file = request.files.get('foto')

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        else:
            filename = "default.jpg"

        foto_yolu = f"static/foto/{filename}"

        hayvan_ekle(ad, tur, cins, yas, cinsiyet, saglik, foto_yolu)
        return redirect(url_for('anasayfa'))

    return render_template('hayvan_ekle.html')


# ----------------------------------------------------
# DETAY
# ----------------------------------------------------
@app.route('/detay/<int:hayvan_id>', methods=['GET', 'POST'])
def detay(hayvan_id):
    if request.method == 'POST':
        ad = request.form['ad']
        tur = request.form['tur']
        cins = request.form['cins']
        yas = request.form['yas']
        saglik = request.form['saglik']

        hayvan_guncelle(hayvan_id, ad, tur, cins, yas, saglik)
        return redirect(url_for('detay', hayvan_id=hayvan_id))

    hayvan = tek_hayvan_getir(hayvan_id)
    return render_template('detay.html', h=hayvan)


# ----------------------------------------------------
# SAHİPLENDİR
# ----------------------------------------------------
@app.route('/sahiplendir/<int:hayvan_id>', methods=['GET', 'POST'])
def sahiplendir(hayvan_id):
    hayvan = tek_hayvan_getir(hayvan_id)

    if request.method == 'POST':
        ad_soyad = request.form['ad_soyad']
        telefon = request.form['telefon']
        adres = request.form['adres']

        # 1) sahip ekle
        sahip_id = sahip_ekle(ad_soyad, telefon, adres)

        # 2) sahiplenme kaydı ekle
        sahiplenme_ekle(hayvan_id, sahip_id)

        # 3) hayvanı sahipli yap
        hayvan_sahipli_yap(hayvan_id)

        return redirect(url_for('detay', hayvan_id=hayvan_id))

    return render_template('sahiplendir.html', hayvan=hayvan)


# ----------------------------------------------------
# SİL
# ----------------------------------------------------
@app.route('/sil/<int:hayvan_id>')
def sil(hayvan_id):
    hayvan_sil(hayvan_id)
    return redirect(url_for('anasayfa'))


if __name__ == '__main__':
    app.run(debug=True)
