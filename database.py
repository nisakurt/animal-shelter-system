import mysql.connector

def baglanti_olustur():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="nisa123",
        database="barinak_sistemi"
    )

# -----------------------------------------------------
# TÜM / SAHİPLİ / SAHİPSİZ LİSTELEME
# -----------------------------------------------------
def hayvanlari_getir(durum="tumu"):
    db = baglanti_olustur()
    cursor = db.cursor(dictionary=True)

    base_sql = """
        SELECT
            h.*,
            s.ad_soyad AS sahip_adi,
            s.telefon AS sahip_telefonu,
            s.adres AS sahip_adresi,
            k.bolum,
            k.numara
        FROM hayvanlar h
        LEFT JOIN sahiplenmeler sm ON h.hayvan_id = sm.hayvan_id
        LEFT JOIN sahipler s ON sm.sahip_id = s.sahip_id
        LEFT JOIN kafesler k ON h.kafes_id = k.kafes_id
    """

    if durum == "sahipsiz":
        sql = base_sql + " WHERE h.sahiplenildi_mi = 0"
    elif durum == "sahipli":
        sql = base_sql + " WHERE h.sahiplenildi_mi = 1"
    else:
        sql = base_sql

    cursor.execute(sql)
    sonuc = cursor.fetchall()

    cursor.close()
    db.close()
    return sonuc


# -----------------------------------------------------
# TEK HAYVAN GETİR
# -----------------------------------------------------
def tek_hayvan_getir(hayvan_id):
    db = baglanti_olustur()
    cursor = db.cursor(dictionary=True)

    sql = """
        SELECT
            h.*,
            s.ad_soyad AS sahip_adi,
            s.telefon AS sahip_telefonu,
            s.adres AS sahip_adresi,
            k.bolum,
            k.numara
        FROM hayvanlar h
        LEFT JOIN sahiplenmeler sm ON h.hayvan_id = sm.hayvan_id
        LEFT JOIN sahipler s ON sm.sahip_id = s.sahip_id
        LEFT JOIN kafesler k ON h.kafes_id = k.kafes_id
        WHERE h.hayvan_id = %s
    """
    cursor.execute(sql, (hayvan_id,))
    sonuc = cursor.fetchone()

    cursor.close()
    db.close()
    return sonuc


# -----------------------------------------------------
# HAYVAN EKLE
# -----------------------------------------------------
def hayvan_ekle(ad, tur, cins, yas, cinsiyet, saglik, foto_path):
    db = baglanti_olustur()
    cursor = db.cursor()

    sql = """
        INSERT INTO hayvanlar
        (ad, tur, cins, yas, cinsiyet, saglik_durumu, foto_path, sahiplenildi_mi, kafes_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 0, 1)
    """

    cursor.execute(sql, (ad, tur, cins, yas, cinsiyet, saglik, foto_path))
    db.commit()

    cursor.close()
    db.close()


# -----------------------------------------------------
# HAYVAN GÜNCELLE
# -----------------------------------------------------
def hayvan_guncelle(hayvan_id, ad, tur, cins, yas, saglik):
    db = baglanti_olustur()
    cursor = db.cursor()

    sql = """
        UPDATE hayvanlar
        SET ad=%s, tur=%s, cins=%s, yas=%s, saglik_durumu=%s
        WHERE hayvan_id=%s
    """

    cursor.execute(sql, (ad, tur, cins, yas, saglik, hayvan_id))
    db.commit()

    cursor.close()
    db.close()


# -----------------------------------------------------
# HAYVAN SİL (ÖNCE ilişki silinir)
# -----------------------------------------------------
def hayvan_sil(hayvan_id):
    db = baglanti_olustur()
    cursor = db.cursor()

    cursor.execute("DELETE FROM sahiplenmeler WHERE hayvan_id = %s", (hayvan_id,))
    cursor.execute("DELETE FROM hayvanlar WHERE hayvan_id = %s", (hayvan_id,))
    db.commit()

    cursor.close()
    db.close()


# -----------------------------------------------------
# SAHİP EKLE → ID DÖNER
# -----------------------------------------------------
def sahip_ekle(ad_soyad, telefon, adres):
    db = baglanti_olustur()
    cursor = db.cursor()

    sql = "INSERT INTO sahipler (ad_soyad, telefon, adres) VALUES (%s, %s, %s)"
    cursor.execute(sql, (ad_soyad, telefon, adres))
    db.commit()

    sahip_id = cursor.lastrowid

    cursor.close()
    db.close()
    return sahip_id


# -----------------------------------------------------
# SAHİPLENME EKLE
# -----------------------------------------------------
def sahiplenme_ekle(hayvan_id, sahip_id):
    db = baglanti_olustur()
    cursor = db.cursor()

    sql = "INSERT INTO sahiplenmeler (hayvan_id, sahip_id, tarih) VALUES (%s, %s, NOW())"
    cursor.execute(sql, (hayvan_id, sahip_id))
    db.commit()

    cursor.close()
    db.close()


# -----------------------------------------------------
# HAYVANI SAHİPLİ YAP
# -----------------------------------------------------
def hayvan_sahipli_yap(hayvan_id):
    db = baglanti_olustur()
    cursor = db.cursor()

    cursor.execute("UPDATE hayvanlar SET sahiplenildi_mi = 1 WHERE hayvan_id = %s", (hayvan_id,))
    db.commit()

    cursor.close()
    db.close()
