import cv2
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def read_text(img_path):

    img = cv2.imread(img_path)

    if img is None:
        return ""

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # ขยายภาพ
    gray = cv2.resize(gray, None, fx=5, fy=5)

    # ลด noise
    gray = cv2.medianBlur(gray, 3)

    # adaptive threshold
    gray = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    cv2.imwrite("debug.jpg", gray)

    text = pytesseract.image_to_string(
        gray,
        lang="eng",
        config="--oem 3 --psm 11 -c tessedit_char_whitelist=0123456789xX"
    )

    print(text)

    return text
