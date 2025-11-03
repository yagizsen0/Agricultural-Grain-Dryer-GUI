import time
import tkinter as tk
from tkinter import Button, messagebox
import cv2
from PIL import Image, ImageTk
import serial
import mysql.connector
import datetime
import ssl
import requests


api_anahtari = "1ba1b9005dcd39ff15d4cde0429f2ff5"
sehir_adi = "Çanakkale"
url = f"http://api.openweathermap.org/data/2.5/weather?q={sehir_adi}&appid={api_anahtari}&units=metric&lang=tr"

try:

    response = requests.get(url)


    if response.status_code == 200:
        # Gelen JSON verisini bir Python sözlüğüne (dictionary) dönüştürme
        veri = response.json()


        hava_durumu_aciklamasi = veri['weather'][0]['description']
        sicaklik = veri['main']['temp']
        hissedilen_sicaklik = veri['main']['feels_like']
        nem_orani = veri['main']['humidity']
        ruzgar_hizi = veri['wind']['speed']

    else:
        print(f"Hata: API isteği başarısız oldu. Durum kodu: {response.status_code}")
        print(f"Hata mesajı: {response.json().get('message')}")

except requests.exceptions.RequestException as e:
    print(f"Bir hata oluştu: {e}")


# Global sıcaklık değişkeni ve dosya adı tanımlandı.
ayarlanansicaklik = 35
SICAKLIK_DOSYA = "sicaklik_ayari.txt"

arduino_port = "/dev/ttyUSB0"
serial_port = '/dev/ttyUSB0'
baud_rate = 115200
context = ssl.create_default_context()

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWD = "1234"
DB_DATABASE = "celtikotomasyon"


def connect_db():
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            passwd=DB_PASSWD,
            database=DB_DATABASE,
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Veritabanı bağlantısı başarısız: {err}")
        return None


def blink():
    try:
        ser = serial.Serial(arduino_port, 115200, timeout=1)
        time.sleep(2)
        ser.write(b'L')
        ser.close()
    except serial.SerialException as e:
        print(f"Seri port hatası: {e}")


def buzz():
    try:
        ser = serial.Serial(arduino_port, 115200, timeout=1)
        time.sleep(2)
        ser.write(b'B')
        ser.close()
    except serial.SerialException as e:
        print(f"Seri port hatası: {e}")

def get_temperature_from_arduino(port='/dev/ttyUSB0', baud_rate=9600):
    line = None
    try:
        ser = serial.Serial(port, baud_rate, timeout=2)
        time.sleep(2)
        line = ser.readline().decode('utf-8').strip()

    except serial.SerialException as e:
        print(f"Seri port hatası: {e}")
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
    return line


def kayitli_sicaklik_oku():
    global ayarlanansicaklik
    try:
        with open(SICAKLIK_DOSYA, "r") as file:
            kayitli_deger = file.read().strip()
            if kayitli_deger:
                ayarlanansicaklik = int(kayitli_deger)
    except (FileNotFoundError, ValueError):
        print("Kayıtlı sıcaklık değeri bulunamadı veya geçersiz. Varsayılan değer kullanılıyor.")


def sicaklik_kaydet(deger):
    try:
        with open(SICAKLIK_DOSYA, "w") as file:
            file.write(str(deger))

    except Exception as e:
        print(f"Sıcaklık değerini kaydederken hata oluştu: {e}")


def settemp(wanttemp_str, label_to_update):
    """
    Kullanıcının girdiği sıcaklık değerini işler, kaydeder ve Label'ı günceller.
    """
    global ayarlanansicaklik
    try:
        wanttemp_int = int(wanttemp_str)

        if 20 <= wanttemp_int <= 40:
            #print(f"Sıcaklık değeri {wanttemp_int} olarak ayarlandı.")

            ayarlanansicaklik = wanttemp_int
            sicaklik_kaydet(ayarlanansicaklik)

            label_to_update.config(text=f'Ayarlanan Sıcaklık {ayarlanansicaklik} Derece')

            try:
                ser = serial.Serial(arduino_port, 115200, timeout=1)
                time.sleep(2)
                ser.write(str(wanttemp_int).encode())
                ser.close()
            except serial.SerialException as e:
                print(f"Arduino'ya veri gönderilirken seri port hatası: {e}")

            buzz()
            alert = messagebox.showinfo(
                title="Uyarı!",
                message=(f"Sıcaklık değeri {wanttemp_int} olarak ayarlandı.")
                )
            print(alert)
            blink()
        else:
            alert = messagebox.showinfo(
                title="Uyarı!",
                message=(f"Girdiğiniz Sıcaklık Değeri 20 ile 40 Derece arasında olmalı!")
                )
            print(alert)

    except ValueError:
        alert = messagebox.showinfo(
            title="Uyarı!",
            message=("Hata: Lütfen geçerli bir sayı girin.")
        )
        print(alert)



def temppage():
    kayitli_sicaklik_oku()
    sicaklik = get_temperature_from_arduino(port='/dev/ttyUSB0')

    temppage = tk.Tk()
    temppage.geometry("300x150")
    temppage.title("Sıcaklık Ayarı")

    tempshow = tk.Label(temppage, text="Ortam " + str(sicaklik) + " Derece")
    tempshow.pack()

    settemp_label = tk.Label(temppage, text=(f'Ayarlanan Sıcaklık {ayarlanansicaklik} Derece'))
    settemp_label.pack()

    istenilensicaklik = tk.Entry(temppage, width=20)
    istenilensicaklik.pack()

    sicaklikonayla = tk.Button(temppage, text="Sıcaklığı onayla",
                               command=lambda: settemp(istenilensicaklik.get(), settemp_label))
    sicaklikonayla.pack()

    exitbut = tk.Button(temppage, text="Menüyü Kapat", command=temppage.destroy)
    exitbut.pack()




ser = None
bigled_durumu = False


def setup_serial():
    global ser
    try:

        ser = serial.Serial(arduino_port, 9600, timeout=1)
        time.sleep(2)
        print("Seri port bağlantısı kuruldu.")
    except serial.SerialException as e:
        print(f"Seri port bağlantı hatası: {e}")
        ser = None
        messagebox.showerror("Hata", "Seri port bağlantısı kurulamadı. Lütfen Arduino'nun bağlı olduğundan emin olun.")


def lightning():
    global ser, bigled_durumu
    if ser is not None:
        try:
            ser.write(b'X')
            bigled_durumu = True
        except serial.SerialException as e:
            print(f"Seri port hatası: {e}")
            messagebox.showerror("Hata", "Aydınlatma komutu gönderilemedi.")
    else:
        messagebox.showerror("Hata", "Seri port bağlantısı yok.")

def lightingclose():
    global ser, bigled_durumu
    if ser is not None:
        try:
            ser.write(b'Z')
            bigled_durumu = False
        except serial.SerialException as e:
            print(f"Seri port hatası: {e}")
            messagebox.showerror("Hata", "Aydınlatma komutu gönderilemedi.")
    else:
        messagebox.showerror("Hata", "Seri port bağlantısı yok.")

def fanac():
    try:
        ser = serial.Serial(arduino_port, 115200, timeout=1)
        time.sleep(2)
        ser.write(b'F')
        ser.close()
        buzz()
        messagebox.showinfo(title="Başarılı", message="Fan açıldı.")
    except serial.SerialException as e:
        print(f"Seri port hatası: {e}")

def fankapat():
    try:
        ser = serial.Serial(arduino_port, 115200, timeout=1)
        time.sleep(2)
        ser.write(b'G')
        ser.close()
        buzz()
        messagebox.showinfo(title="Başarılı", message="Fan kapatıldı.")
    except serial.SerialException as e:
        print(f"Seri port hatası : {e}")


def lightpage():
    lightpage = tk.Tk()
    lightpage.geometry("300x150")
    lightpage.title("Aydınlatma")
    lightopen = tk.Button(lightpage, text="Aydınlatmayı Aç", command=lightning)
    lightopen.pack(pady= 20)
    lightclose = tk.Button(lightpage, text="Aydınlatmayı Kapat", command=lightingclose)
    lightclose.pack(pady=20)


def fanpage():
    fanpage = tk.Tk()
    fanpage.geometry("300x150")
    fanpage.title("Fan Ayarı")
    fanacma = tk.Button(fanpage, text="Fanları Aç", command=fanac)
    fanacma.pack(pady= 20)
    fankapatma = tk.Button(fanpage, text="Fanları Kapat", command=fankapat)
    fankapatma.pack(pady=20)


cap = None


def campage():
    global cap
    if cap is not None and cap.isOpened():
        return


    campage = tk.Toplevel()
    campage.geometry("650x500")
    campage.title("Canlı Kamera")

    cap = cv2.VideoCapture(0)
    video_label = tk.Label(campage)
    video_label.pack(expand=True, fill="both")

    def update_frame():
        if cap is not None and cap.isOpened():
            ret, frame = cap.read()
            if ret:
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                imgtk = ImageTk.PhotoImage(image=img)
                video_label.imgtk = imgtk
                video_label.configure(image=imgtk)
            campage.after(10, update_frame)

    def on_closing():
        global cap
        if cap is not None:
            cap.release()
            cap = None
        campage.destroy()

    campage.protocol("WM_DELETE_WINDOW", on_closing)
    update_frame()


loginpage = tk.Tk()
loginpage.geometry("600x450")
loginpage.title("Kullanıcı Girişi")
baslik = tk.Label(loginpage, text="--ÇELTİK KURUTMA OTOMASYON YAZILIMI--", font="Tahoma 15 bold")
baslik.pack()



def logtrue():
    etiket.config(text="Giriş Başarılı!")


def logfalse():
    alert = messagebox.showinfo(
        title="Uyarı!",
        message=("Kullanıcı Adı veya Şifre Yanlış!")
    )
    print(alert)

tarih = datetime.datetime.now()
tarihformat = tarih.strftime("Tarih : %d/%m/%Y")

def updatetime():
    saat = datetime.datetime.now()
    formatlizaman = saat.strftime("Saat : %H:%M:%S")
    saatobject.config(text=formatlizaman)
    loginpage.after(1000, updatetime)


kullanici_label = tk.Label(loginpage, text="Kullanıcı Adı :")
kullanici_label.pack(pady=(20, 0))
kullaniciadi = tk.Entry(loginpage, width=20)
kullaniciadi.pack()
sifre_label = tk.Label(loginpage, text="Şifre :")
sifre_label.pack(pady=(10, 0))
sifre = tk.Entry(loginpage, width=20, show="*")
sifre.pack()
saatobject = tk.Label(text="Yükleniyor...")
saatobject.pack()
tarih = tk.Label(text= tarihformat)
tarih.pack(pady=(9, 0))


def login():
    connection = connect_db()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        query_username = "SELECT username FROM users WHERE username = %s"
        cursor.execute(query_username, (kullaniciadi.get(),))
        username_exists = cursor.fetchone()

        if not username_exists:
            logfalse()
            return False

        query_password = "SELECT username FROM users WHERE username = %s AND password = %s"
        cursor.execute(query_password, (kullaniciadi.get(), sifre.get()))
        result = cursor.fetchone()
        if result:
            logtrue()
            userpage()
        else:
            logfalse()
            return False
    except mysql.connector.Error as err:
        return False
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()


loginbut = tk.Button(text="Giriş Yap", command=login, font="Arial 15 bold")
loginbut.pack(pady=30)

etiket = tk.Label(loginpage, text="")
etiket.pack()

copyright_label = tk.Label(loginpage, text="Tüm Hakları Saklıdır 2025 \n Yağız ŞEN", font="Tahoma 10 bold")
copyright_label.pack(pady=30)

loginpage.resizable(False, False)



def userpage():
    loginpage.destroy()
    userpage = tk.Tk()
    userpage.geometry("1000x850")
    userpage.title("Ana Menü")
    buton_frame = tk.Frame(userpage)
    weather_frame = tk.Frame(userpage)
    tempcontrol = tk.Button(buton_frame, text="Sıcaklık Kontrol Menüsü", command=temppage)
    lightcontrol = tk.Button(buton_frame, text="Aydınlatma Menüsü", command=lightpage)
    fancontrol = tk.Button(buton_frame, text="Fan Kontrol Menüsü", command=fanpage)
    camcontrol = tk.Button(buton_frame, text="Canlı Kamera", command=campage)
    exitbut = tk.Button(userpage, text="Çıkış Yap", command=userpage.destroy)
    havadurumuaciklamasi = tk.Label(weather_frame, text=(f"Hava : {hava_durumu_aciklamasi}"), font=("Arial", 20), bg="blue", fg="white")
    havasicaklik = tk.Label(weather_frame, text=(f"Sıcaklık : {sicaklik} Derece"), font=("Arial", 20), bg="blue", fg="white")
    havanem = tk.Label(weather_frame, text=(f"Nem Oranı : {nem_orani}"), font=("Arial", 20), bg="blue", fg="white")
    sehiradi = tk.Label(weather_frame, text=sehir_adi, font=("Arial", 20), bg="blue", fg="white")

    #saatobject = tk.Label(text="Yükleniyor...")
    #saatobject.pack()
    tarih = tk.Label(text=tarihformat)
    tarih.pack(pady=(9, 0))

    tempcontrol.pack(side=tk.LEFT, padx=10, pady=80)
    lightcontrol.pack(side=tk.LEFT, padx=10, pady=80)
    fancontrol.pack(side=tk.LEFT, padx=10, pady=80)
    camcontrol.pack(side=tk.LEFT, padx=10, pady=80)
    sehiradi.pack(side=tk.LEFT, padx=10, pady=70)
    havadurumuaciklamasi.pack(side=tk.LEFT, padx=10, pady=70)
    havasicaklik.pack(side=tk.LEFT, padx=10, pady=70)
    havanem.pack(side=tk.LEFT, padx=10, pady=70)


    exitbut.pack(side=tk.BOTTOM, padx=10, pady=5)
    buton_frame.pack(pady=50)
    weather_frame.pack(pady=60)


setup_serial()
updatetime()
loginpage.mainloop()


