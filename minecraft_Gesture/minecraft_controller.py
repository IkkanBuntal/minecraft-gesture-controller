import cv2
import mediapipe as mp
import pyautogui

# --- KONFIGURASI PYAUTOGUI ---
pyautogui.FAILSAFE = False  # Mencegah program crash jika mouse ke sudut layar
pyautogui.PAUSE = 0         # Menghilangkan jeda bawaan PyAutoGUI agar lebih responsif

# --- SETUP MEDIAPIPE ---
import mediapipe as mp

# Menggunakan max_num_hands=1 karena kita hanya butuh 1 tangan untuk kontrol
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# --- VARIABEL STATE & KONTROL ---
is_active = False  # Status program (ON/OFF)
# Dictionary untuk melacak status tombol agar tidak spam input (keyUp/keyDown)
key_states = {'w': False, 'a': False, 'd': False}

# Variabel untuk pergerakan mouse dan smoothing
prev_hand_x, prev_hand_y = 0, 0
smooth_dx, smooth_dy = 0, 0
SMOOTHING_FACTOR = 5   # Semakin besar, semakin halus tapi sedikit lebih delay
SENSITIVITY = 60       # Sensitivitas pergerakan kamera

def update_key(key, state):
    """Fungsi untuk menekan atau melepas tombol hanya jika statusnya berubah."""
    if key_states[key] != state:
        if state:
            pyautogui.keyDown(key)
        else:
            pyautogui.keyUp(key)
        key_states[key] = state

def release_all_keys():
    """Fungsi keamanan untuk melepas semua tombol saat program di-pause/tangan hilang."""
    for key in key_states:
        update_key(key, False)

# ==========================================
# --- FITUR PILIH KAMERA SEBELUM MULAI ---
# ==========================================
print("\n" + "="*40)
print("PENGATURAN KAMERA")
print("0 : Biasanya Kamera Bawaan (atau Virtual Cam)")
print("1, 2, 3 : Biasanya Webcam Eksternal")
print("="*40)

# Meminta input dari user di terminal
input_kamera = input("Masukkan angka kamera yang ingin dipakai (Lalu tekan Enter): ")

# Mengecek apakah inputnya berupa angka
if input_kamera.isdigit():
    cam_index = int(input_kamera)
else:
    print("Input tidak valid/kosong, menggunakan pengaturan default (0).")
    cam_index = 0

print(f"\nMencoba membuka kamera nomor {cam_index}...")

# --- MULAI WEBCAM ---
cap = cv2.VideoCapture(cam_index)

# Cek apakah kamera berhasil dibuka
if not cap.isOpened():
    print(f"GAGAL: Kamera {cam_index} tidak ditemukan atau sedang dipakai aplikasi lain.")
    exit()

print("Program berhasil berjalan! Tekan 'P' pada jendela kamera untuk ON/OFF kontrol.")
print("Tekan 'Q' untuk keluar dari program.")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    # Flip gambar secara horizontal agar seperti cermin (kiri tetap kiri, kanan tetap kanan)
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # MediaPipe membutuhkan format warna RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Cek input keyboard dari jendela OpenCV
    key_press = cv2.waitKey(1) & 0xFF
    if key_press == ord('p'):
        is_active = not is_active
        if not is_active:
            release_all_keys() # Lepas semua tombol jika dimatikan
            prev_hand_x, prev_hand_y = 0, 0
        print(f"Status Kontrol: {'ON' if is_active else 'OFF'}")
    elif key_press == ord('q'):
        break

    # Proses deteksi tangan
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks and is_active:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        # ---------------------------------------------------------
        # FITUR 1 & 2: Deteksi Tangan Terbuka (Maju) vs Kepal (Stop)
        # ---------------------------------------------------------
        # Titik ujung jari (Tip) dan sendi bawah (PIP)
        tips_ids = [8, 12, 16, 20] # Telunjuk, Tengah, Manis, Kelingking
        pips_ids = [6, 10, 14, 18]
        
        fingers_open = 0
        for tip, pip in zip(tips_ids, pips_ids):
            # Jika Y ujung jari < Y sendi (berarti jari mengarah ke atas / terbuka)
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
                fingers_open += 1

        # Logika: Jika minimal 3 jari terbuka = Open Hand (Maju). Jika < 2 = Kepal (Stop).
        if fingers_open >= 3:
            update_key('w', True)
        elif fingers_open <= 1:
            update_key('w', False)

        # ---------------------------------------------------------
        # FITUR 2 (Lanjutan): Geser Kanan/Kiri (A/D)
        # ---------------------------------------------------------
        # Menggunakan posisi X dari pergelangan tangan (landmark 0)
        wrist_x = hand_landmarks.landmark[0].x
        
        # Layar dibagi 3 zona: Kiri (<0.35), Tengah (Netral), Kanan (>0.65)
        if wrist_x < 0.35:
            update_key('a', True)
            update_key('d', False)
        elif wrist_x > 0.65:
            update_key('d', True)
            update_key('a', False)
        else:
            update_key('a', False)
            update_key('d', False)

        # ---------------------------------------------------------
        # FITUR 3 & 4: Kontrol Arah Kamera dengan Smoothing
        # ---------------------------------------------------------
        # Menggunakan pangkal jari telunjuk (landmark 5) sebagai titik referensi stabil
        hand_x = hand_landmarks.landmark[5].x
        hand_y = hand_landmarks.landmark[5].y

        if prev_hand_x != 0 and prev_hand_y != 0:
            # Hitung selisih pergerakan tangan (delta)
            dx = hand_x - prev_hand_x
            dy = hand_y - prev_hand_y

            # Terapkan rumus smoothing
            smooth_dx += (dx - smooth_dx) / SMOOTHING_FACTOR
            smooth_dy += (dy - smooth_dy) / SMOOTHING_FACTOR

            # Abaikan pergerakan yang sangat kecil untuk mencegah layar bergetar (jitter)
            if abs(smooth_dx) > 0.001 or abs(smooth_dy) > 0.001:
                # Konversi nilai relatif (0.0 - 1.0) ke skala piksel & sensitivitas
                move_x = int(smooth_dx * w * SENSITIVITY)
                move_y = int(smooth_dy * h * SENSITIVITY)
                pyautogui.move(move_x, move_y)

        # Simpan posisi tangan saat ini untuk iterasi berikutnya
        prev_hand_x, prev_hand_y = hand_x, hand_y

    else:
        # Jika tangan tidak terdeteksi tapi status ON, amankan input
        if is_active:
            release_all_keys()
        prev_hand_x, prev_hand_y = 0, 0

    # Tampilkan overlay status di layar webcam
    status_text = "ACTIVE" if is_active else "PAUSED"
    color = (0, 255, 0) if is_active else (0, 0, 255)
    cv2.putText(frame, f"Status: {status_text} (P: Toggle, Q: Quit)", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    
    # Tampilkan jendela kamera
    cv2.imshow("Minecraft Hand Controller", frame)

# Bersihkan dan matikan
release_all_keys()
cap.release()
cv2.destroyAllWindows()