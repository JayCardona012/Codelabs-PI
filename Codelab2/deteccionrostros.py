import cv2
import numpy as np
import matplotlib.pyplot as plt
from mtcnn.mtcnn import MTCNN
from time import time
import os


def load_image(path):
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar la imagen: {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def detect_faces(detector, img_rgb):
    t0 = time()
    res = detector.detect_faces(img_rgb)
    t1 = time()
    return res, (t1 - t0) * 1000  


def draw_faces(img_rgb, detections):
    vis = img_rgb.copy()
    for r in detections:
        x, y, w, h = r["box"]
        cv2.rectangle(vis, (x, y), (x + w, y + h), (0, 255, 0), 2)

        for name, (px, py) in r["keypoints"].items():
            cv2.circle(vis, (px, py), 2, (255, 0, 0), -1)

    return vis


def filter_by_confidence(detections, thr):
    return [r for r in detections if r["confidence"] >= thr]


def iou(a, b):
    ax1, ay1, aw, ah = a
    ax2, ay2 = ax1 + aw, ay1 + ah

    bx1, by1, bw, bh = b
    bx2, by2 = bx1 + bw, by1 + bh

    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)

    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    union = aw * ah + bw * bh - inter

    return inter / union if union > 0 else 0


def blur_faces(img_rgb, detections):
    out = img_rgb.copy()
    for r in detections:
        x, y, w, h = r["box"]
        face = out[y : y + h, x : x + w]
        face_blur = cv2.GaussianBlur(face, (45, 45), 30)
        out[y : y + h, x : x + w] = face_blur
    return out

if __name__ == "__main__":

    folder = "images"
    files = ["rostro.png", "rostrocubirto.png", "rostropersonas.png"]  

    detector = MTCNN()

    for f in files:
        path = os.path.join(folder, f)
        print("\n===============================")
        print("Procesando:", f)

        img = load_image(path)

        # Detección
        res, t = detect_faces(detector, img)
        print(f"Detectados: {len(res)} rostros • Tiempo: {t:.1f} ms")

        # Confianza por defecto
        for r in res:
            print("Confianza:", r["confidence"], "| Caja:", r["box"])

        vis = draw_faces(img, res)
        plt.imshow(vis)
        plt.title(f"Detecciones en {f}")
        plt.axis("off")
        plt.show()

        # Filtrar por umbral
        for thr in [0.60, 0.75, 0.90, 0.95]:
            filtrados = filter_by_confidence(res, thr)
            print(f"Con thr={thr} → {len(filtrados)} rostros")

        # Blur de privacidad
        blur = blur_faces(img, res)
        plt.imshow(blur)
        plt.title(f"Blur en {f}")
        plt.axis("off")
        plt.show()

