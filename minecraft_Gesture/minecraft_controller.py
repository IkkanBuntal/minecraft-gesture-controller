import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

import cv2
import mediapipe as mp
import pyautogui

# --- KONFIGURASI PYAUTOGUI ---
pyautogui.FAILSAFE = False  # Mencegah program crash jika mouse ke sudut layar
pyautogui.PAUSE = 0         # Menghilangkan jeda bawaan PyAutoGUI agar lebih responsif

# --- SETUP MEDIAPIPE ---
try:
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision
    import urllib.request, os, tempfile
    
    MODEL_PATH = os.path.join(tempfile.gettempdir(), "hand_landmarker.task")
    if not os.path.exists(MODEL_PATH):
        print("Mengunduh model hand landmarker...")
        urllib.request.urlretrieve(
            "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
            MODEL_PATH
        )
    base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        num_hands=1,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.7,
        min_tracking_confidence=0.7
    )
    hands = vision.HandLandmarker.create_from_options(options)
    USE_LEGACY_API = False
except Exception as e:
    # Fallback ke API lama jika tersedia
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
    mp_draw = mp.solutions.drawing_utils
    USE_LEGACY_API = True

# Koneksi tangan untuk visualisasi
HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),(15,16),
    (13,17),(17,18),(18,19),(19,20),
    (0,17)
]

# --- VARIABEL STATE & KONTROL ---
is_active = False  # Status program (ON/OFF)
# Dictionary untuk melacak status tombol agar tidak spam input (keyUp/keyDown)
key_states = {'w': False, 'a': False, 'd': False, 'space': False}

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

    # Proses deteksi tangan
    if USE_LEGACY_API:
        results = hands.process(rgb_frame)
        hand_landmarks_list = results.multi_hand_landmarks
    else:
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        detection_result = hands.detect(mp_image)
        hand_landmarks_list = detection_result.hand_landmarks if detection_result.hand_landmarks else None

    # Konversi ke format seragam
    def get_landmark(lm_list, idx):
        """Ambil landmark berdasarkan index, kompatibel API lama & baru."""
        if USE_LEGACY_API:
            return lm_list.landmark[idx]
        else:
            lm = lm_list[idx]
            class LM:
                x = lm.x
                y = lm.y
            return LM()

    if hand_landmarks_list and is_active:
        if USE_LEGACY_API:
            hand_lm = hand_landmarks_list[0]
            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)
            lm_source = hand_lm
        else:
            lm_source = hand_landmarks_list[0]
            # Gambar landmark manual untuk API baru
            for connection in HAND_CONNECTIONS:
                p1 = lm_source[connection[0]]
                p2 = lm_source[connection[1]]
                x1, y1 = int(p1.x * w), int(p1.y * h)
                x2, y2 = int(p2.x * w), int(p2.y * h)
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            for lm in lm_source:
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (cx, cy), 4, (255, 0, 0), -1)

        # ---------------------------------------------------------
        # FITUR 1 & 2: Deteksi Tangan Terbuka (Maju) vs Kepal (Stop)
        # ---------------------------------------------------------
        # Titik ujung jari (Tip) dan sendi bawah (PIP)
        tips_ids = [8, 12, 16, 20] # Telunjuk, Tengah, Manis, Kelingking
        pips_ids = [6, 10, 14, 18]
        
        fingers_open = 0
        for tip, pip in zip(tips_ids, pips_ids):
            # Jika Y ujung jari < Y sendi (berarti jari mengarah ke atas / terbuka)
            if get_landmark(lm_source, tip).y < get_landmark(lm_source, pip).y:
                fingers_open += 1

        # Logika: Jika minimal 3 jari terbuka = Open Hand (Maju). Jika < 2 = Kepal (Stop).
        if fingers_open >= 3:
            update_key('w', True)
        elif fingers_open <= 1:
            update_key('w', False)

        # Tambahan: Jika tepat 2 jari terbuka, lakukan loncat (Space)
        if fingers_open == 2:
            update_key('space', True)
        else:
            update_key('space', False)

        # ---------------------------------------------------------
        # FITUR 2 (Lanjutan): Geser Kanan/Kiri (A/D)
        # ---------------------------------------------------------
        # Menggunakan posisi X dari pergelangan tangan (landmark 0)
        wrist_x = get_landmark(lm_source, 0).x
        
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
        hand_x = get_landmark(lm_source, 5).x
        hand_y = get_landmark(lm_source, 5).y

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

    # Cek input keyboard dari jendela OpenCV (harus setelah imshow)
    key_press = cv2.waitKey(1) & 0xFF
    if key_press in (ord('p'), ord('P')):
        is_active = not is_active
        if not is_active:
            release_all_keys()  # Lepas semua tombol jika dimatikan
            prev_hand_x, prev_hand_y = 0, 0
        print(f"Status Kontrol: {'ON' if is_active else 'OFF'}")
    elif key_press in (ord('q'), ord('Q')):
        break

# Bersihkan dan matikan
release_all_keys()
cap.release()
cv2.destroyAllWindows()