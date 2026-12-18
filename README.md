# Genetik Algoritma ile Söküm / Takım Sırası - Görsel Simülasyon

Bozuk bir parçaya ulaşmak için hangi parçaların hangi sırayla sökülüp geri
takılacağını genetik algoritma ile optimize eder ve sonucu animasyonla gösterir.
Amaç: toplam süreyi (söküm + takma + alet değiştirme cezası) en aza indirmek.

## Çalıştırma

Ek kurulum yok, sadece Python yeterli (tkinter Python ile birlikte gelir).

    python main.py

## Kullanım (3 adım, hepsi pencerede düğme)

1. Problemi oluştur
2. Optimize et
3. Animasyonu oynat

## Dosya yapısı

    main.py            programı başlatır
    gun_project/problem.py   sabitler ve problem üretimi
    gun_project/algoritma.py çözüm çözme, fitness, çaprazlama, mutasyon
    gun_project/arayuz.py    tkinter arayüzü, genetik algoritma döngüsü, animasyon

Not: Parçalar genel/örnek parçalardır, belirli bir silah modeli değildir.
