# Minecraft Gesture Controller 🎮🖐️

Proyek ini adalah program Python yang memungkinkanmu bermain Minecraft hanya dengan menggunakan gestur tangan di depan *webcam*! Dibuat menggunakan library OpenCV untuk menangkap video, MediaPipe untuk mendeteksi rangka tangan, dan PyAutoGUI untuk menyimulasikan input *keyboard* dan *mouse*.

## ✨ Fitur Utama
* **Deteksi Real-time:** Membaca pergerakan tangan secara langsung dari *webcam*.
* **Maju (Walk Forward):** Buka telapak tangan (≥3 jari terbuka) untuk menekan tombol **'W'**.
* **Lompat (Jump):** Acungkan tepat **2 jari terbuka** (misal: telunjuk & tengah) untuk menekan tombol **'Space'**.
* **Geser Kiri/Kanan (Strafe):** Posisikan pergelangan tangan di sisi kiri/kanan layar untuk menekan **'A'** atau **'D'**.
* **Berhenti (Rem):** Kepalkan tangan (≤1 jari terbuka) untuk melepas tombol dan berhenti berjalan.
* **Melihat Sekitar (Mouse Control):** Gerakkan posisi tangan secara halus untuk menggeser arah pandangan kamera di dalam game (dilengkapi *exponential smoothing* agar tidak patah-patah/jitter).
* **Pemilihan Kamera:** Fitur terminal interaktif untuk memilih *webcam* mana yang ingin digunakan.
* **Kompatibel MediaPipe Baru & Lama:** Mendukung MediaPipe versi terbaru (`0.10.x` / `1.x` Tasks API dengan auto-download model) maupun versi legacy.

## 🛠️ Persyaratan (Requirements)
Pastikan kamu sudah menginstal library Python berikut:
```bash
pip install opencv-python mediapipe pyautogui
```

## 🚀 Cara Menjalankan Program
1. Buka terminal/PowerShell di dalam folder `minecraft_Gesture`.
2. Jalankan perintah:
   ```bash
   python minecraft_controller.py
   ```
3. Masukkan angka *webcam* yang ingin digunakan (biasanya `0` atau `1`) lalu tekan **Enter**.
4. **Penting:** Pastikan fitur **"Raw Input"** pada pengaturan Mouse di dalam game Minecraft (*Options -> Controls -> Mouse Settings*) diatur ke posisi **OFF**.
5. Di jendela kamera:
   * Tekan tombol **'P'** untuk Pause / Resume kontrol gestur.
   * Tekan tombol **'Q'** untuk keluar dari program.
