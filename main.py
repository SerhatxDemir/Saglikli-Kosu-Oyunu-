import cv2
import mediapipe as mp
import numpy as np
import pygame
import sys
from oyun import KosuOyunu # type: ignore

# --- MEDIAPIPE AYARLARI ---
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils 
mp_drawing_styles = mp.solutions.drawing_styles

# Kamerayı Başlat
cap = cv2.VideoCapture(0)

# Oyunu Başlat
oyun = KosuOyunu()

def kafa_yonu_bul(image, face_landmarks):
    img_h, img_w, _ = image.shape
    face_3d = []
    face_2d = []

    # Matematik için kullandığımız 6 kritik nokta (Burun, Çene, Gözler, Ağız)
    landmark_ids = [33, 263, 1, 61, 291, 199]

    for idx, lm in enumerate(face_landmarks.landmark):
        if idx in landmark_ids:
            x, y = int(lm.x * img_w), int(lm.y * img_h)
            
            # --- HOCA İÇİN GÖRSELLİK: KRİTİK NOKTALARI ÇİZ ---
            # Hesaplamada kullanılan noktaları YEŞİL ve BÜYÜK çiziyoruz
            cv2.circle(image, (x, y), 5, (0, 255, 0), -1) 
            # Yanına küçük koordinat yazısı (İsteğe bağlı, çok kalabalık olmasın diye kapalı tutulabilir)
            # cv2.putText(image, f"{x},{y}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 0), 1)

            face_2d.append([x, y])
            face_3d.append([x, y, lm.z])

    face_2d = np.array(face_2d, dtype=np.float64)
    face_3d = np.array(face_3d, dtype=np.float64)

    focal_length = 1 * img_w
    cam_matrix = np.array([[focal_length, 0, img_h / 2],
                           [0, focal_length, img_w / 2],
                           [0, 0, 1]])
    dist_matrix = np.zeros((4, 1), dtype=np.float64)

    success, rot_vec, trans_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)
    rmat, jac = cv2.Rodrigues(rot_vec)

    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)

    # Açılar (Derece cinsinden)
    pitch = angles[0] * 360 # Aşağı / Yukarı
    yaw = angles[1] * 360   # Sağa / Sola
    
    # Aynalama etkisi için -1 ile çarpıyoruz
    return yaw * -1, pitch

# --- ANA DÖNGÜ ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            komut = oyun.menu_kontrol(event.pos)
            if komut == "CIKIS":
                cap.release()
                pygame.quit()
                sys.exit()

    success, image = cap.read()
    if not success: continue

    image = cv2.flip(image, 1)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_image)

    kafa_yaw = 0
    kafa_pitch = 0
    
    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            
            # 1. Yüzdeki Ağı (Mesh) Çiz - GRİ ve İNCE (Hoca görsün ama göz yormasın)
            mp_drawing.draw_landmarks(
                image=image,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(200, 200, 200), thickness=1, circle_radius=1)
            )
            
            # 2. Ana Hatları Çiz (Göz, Dudak) - BEYAZ
            mp_drawing.draw_landmarks(
                image=image,
                landmark_list=face_landmarks,
                connections=mp_face_mesh.FACEMESH_CONTOURS, 
                landmark_drawing_spec=None,
                connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_contours_style()
            )
            
            # 3. Hesaplama ve Nokta Çizimi (Yeşil Noktalar buradaki fonksiyonun içinde)
            kafa_yaw, kafa_pitch = kafa_yonu_bul(image, face_landmarks)

    # Oyunu Güncelle
    oyun.guncelle(kafa_yaw)
    oyun.ciz()

    # --- HOCA İÇİN BİLGİ EKRANI ---
    # Sol üst köşeye siyah bir kutu çizelim ki yazılar okunsun
    cv2.rectangle(image, (0, 0), (250, 110), (0, 0, 0), -1)
    
    # Değerleri Yazdır
    cv2.putText(image, f"YON (YAW): {int(kafa_yaw)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.putText(image, f"EGIM (PITCH): {int(kafa_pitch)}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    
    # Yön Bilgisi
    durum = "MERKEZ"
    if kafa_yaw < -5: durum = ">> SAG >>"
    elif kafa_yaw > 5: durum = "<< SOL <<"
    
    cv2.putText(image, f"DURUM: {durum}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # Kamerayı Göster
    cv2.imshow('Kafa Takip ve Koordinatlar', image)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
pygame.quit()