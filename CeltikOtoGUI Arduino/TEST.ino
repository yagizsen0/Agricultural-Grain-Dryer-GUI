// LM35 sensörünün bağlı olduğu analog pin
int lm35Pin = A0;

// Çıkış pinleri
const int buzzerPin = 4;
const int fanPin = 12;
const int ledPin = 7;
const int bigled = 10;
const int bigled2 = 11;

void setup() {
  // Pinleri çıkış olarak ayarla
  pinMode(ledPin, OUTPUT);
  pinMode(buzzerPin, OUTPUT);
  pinMode(fanPin, OUTPUT);
  pinMode(bigled, OUTPUT);
  pinMode(bigled2, OUTPUT);
  
  // Seri iletişimi başlat
  Serial.begin(9600);
}

void loop() {
  // Eğer seri porttan bir veri gelirse
  if (Serial.available() > 0) {
    // Gelen veriyi (tek bir karakteri) oku
    char command = Serial.read();

    // Aydınlatma Kontrolü (Komut X veya Z)
    if (command == 'X') {
        digitalWrite(bigled, HIGH);
        digitalWrite(bigled2, HIGH);
        // Seri porttan komut geldiğinde, o komutun başarılı olduğunu belirten bir metin göndeririz.
        // Bu, sıcaklık bilgisini etkilemez.
        Serial.println("Aydinlatma Açik");
    } else if (command == 'Z') {
        digitalWrite(bigled, LOW);
        digitalWrite(bigled2, LOW);
        Serial.println("Aydinlatma Kapali");
    }

    // Fan Kontrolü (Komut F veya G)
    else if (command == 'F') {
        digitalWrite(fanPin, HIGH);
        Serial.println("Fan Acik");
    } else if (command == 'G') {
        digitalWrite(fanPin, LOW);
        Serial.println("Fan Kapali");
    }

    // Küçük LED Kontrolü (Komut L veya K)
    else if (command == 'L') {
      for (int b = 0; b < 5; b++) { // LED'i 5 defa yakıp söndür
        digitalWrite(ledPin, HIGH);
        delay(100);
        digitalWrite(ledPin, LOW);
        delay(100);
      }
      Serial.println("LED Yanip Söndü");
    } else if (command == 'K') {
        digitalWrite(ledPin, LOW);
        Serial.println("LED Kapali");
    }

    // Buzzer Kontrolü (Komut B veya S)
    else if (command == 'B') {
      for (int b = 0; b < 3; b++) { // Buzzer'ı 3 defa çaldır
        digitalWrite(buzzerPin, HIGH);
        delay(100);
        digitalWrite(buzzerPin, LOW);
        delay(100);
      }
      Serial.println("Buzzer Caldi");
    } else if (command == 'S') {
      digitalWrite(buzzerPin, LOW);
      Serial.println("Buzzer Kapali");
    }
  }

  // --- Sıcaklık Ölçümü ---
  
  // Analog pinden veriyi oku
  int analogValue = analogRead(lm35Pin);

  // Okunan değeri sıcaklığa dönüştür
  float voltage = analogValue * (5.0 / 1024.0);
  float temperatureC = voltage * 100.0;

  // Sıcaklık değerini salt bir şekilde seri port'a yazdır
  Serial.println(temperatureC);

  // 1 saniye bekle
  delay(1000);
}
