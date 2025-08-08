import cv2
import numpy as np
import pickle
from collections import deque

# Ukuran setiap slot parkir
rectW, rectH = 107, 48

# Buka video parkiran
cap = cv2.VideoCapture('carPark.mp4')

# Ambil posisi slot parkir dari file pickle
with open('carParkPos', 'rb') as f:
    posList = pickle.load(f)

frame_counter = 0

# Fungsi BFS untuk mencari parkiran kosong terdekat
def bfs_find_parking(imgPro):
    queue = deque()
    visited = set()
    
    for idx, (x, y) in enumerate(posList):
        crop = imgPro[y:y + rectH, x:x + rectW]
        count = cv2.countNonZero(crop)

        if count < 900:  # Jika tempat kosong
            queue.append((idx, x, y))
            visited.add((x, y))

    while queue:
        idx, x, y = queue.popleft()
        return (idx, x, y)  # Mengembalikan parkiran kosong pertama yang ditemukan
    
    return None  # Jika tidak ada tempat kosong

# Fungsi untuk mengecek status parkiran
def check(imgPro):
    spaceCount = 0
    available_spot = bfs_find_parking(imgPro)  # Cari tempat kosong dengan BFS

    for idx, (x, y) in enumerate(posList):
        crop = imgPro[y:y + rectH, x:x + rectW]
        count = cv2.countNonZero(crop)
        
        if count < 900:
            spaceCount += 1
            color = (0, 255, 0)  # Hijau jika kosong
            thick = 5
        else:
            color = (0, 0, 255)  # Merah jika terisi
            thick = 2

        # Tandai tempat parkir dengan warna sesuai statusnya
        cv2.rectangle(img, (x, y), (x + rectW, y + rectH), color, thick)

    # Tampilkan jumlah tempat kosong
    cv2.rectangle(img, (45, 30), (300, 75), (180, 0, 180), -1)
    cv2.putText(img, f'Free: {spaceCount}/{len(posList)}', (50, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

    # Jika ada tempat kosong, tandai dengan warna biru
    if available_spot:
        _, x, y = available_spot
        cv2.rectangle(img, (x, y), (x + rectW, y + rectH), (255, 0, 0), 5)  # Biru untuk tempat kosong terdekat
        cv2.putText(img, "Park Here", (x + 10, y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

while True:
    _, img = cap.read()
    
    if frame_counter == cap.get(cv2.CAP_PROP_FRAME_COUNT):
        frame_counter = 0
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    # Proses gambar untuk deteksi tempat kosong
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 1)
    Thre = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 16)
    blur = cv2.medianBlur(Thre, 5)
    kernel = np.ones((3, 3), np.uint8)
    dilate = cv2.dilate(blur, kernel, iterations=1)
    
    check(dilate)

    # Tampilkan video dengan deteksi tempat parkir
    cv2.imshow("Parking Sensor", img)
    cv2.waitKey(10)
