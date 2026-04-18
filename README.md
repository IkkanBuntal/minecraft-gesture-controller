# Minecraft Gesture Controller 🎮🖐️

Proyek ini adalah program Python yang memungkinkanmu bermain Minecraft hanya dengan menggunakan gestur tangan di depan *webcam*! Dibuat menggunakan library OpenCV untuk menangkap video, MediaPipe untuk mendeteksi rangka tangan, dan PyAutoGUI untuk menyimulasikan input *keyboard* dan *mouse*.

## ✨ Fitur Utama
* **Deteksi Real-time:** Membaca pergerakan tangan secara langsung dari *webcam*.
* **Jalan & Geser:** Buka telapak tangan (keempat jari terbuka) untuk maju ('W'). Posisikan tangan di kiri/kanan layar untuk bergeser ('A'/'D').
* **Berhenti (Rem):** Kepalkan tangan untuk melepas semua tombol dan berhenti berjalan.
* **Melihat Sekitar (Mouse Control):** Acungkan jari telunjuk (menunjuk) dan gerakkan tangan untuk menggeser arah pandangan kamera di dalam game.
* **Pemilihan Kamera:** Fitur terminal interaktif untuk memilih *webcam* mana yang ingin digunakan.

## 🛠️ Persyaratan (Requirements)
Pastikan kamu sudah menginstal library Python berikut:
* `opencv-python`
* `mediapipe`
* `pyautogui`

## 🚀 Cara Menjalankan Program
1. Buka terminal/PowerShell di dalam folder proyek ini.
2. Jalankan perintah `python minecraft_controller.py`.
3. Masukkan angka *webcam* yang ingin digunakan (biasanya `0` atau `1`) lalu tekan Enter.
4. **Penting:** Pastikan fitur **"Raw Input"** pada pengaturan Mouse di dalam game Minecraft diatur ke posisi **OFF**.
5. Di jendela kamera, tekan **'P'** untuk Pause/Resume kontrol, dan **'Q'** untuk keluar dari program.
