import cv2
import numpy as np 
import os 

# 작업 디렉토리를 스크립트 파일 위치로 변경
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 이미지 로드
image = cv2.imread("images/test4.jpg")

# 이미지 로드 확인
if image is None:
    raise FileNotFoundError("이미지 파일을 찾을 수 없습니다: images/test.jpg")

# OpenCV 설치 경로에서 Haar Cascade 파일 로드
cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cascade_path)

# Cascade 파일 로드 확인
if face_cascade.empty():
    raise IOError(f"Haar Cascade 파일을 로드할 수 없습니다: {cascade_path}")

# 그레이스케일 변환 (얼굴 인식을 위해 필요)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# 얼굴 검출 (scaleFactor=1.3, minNeighbors=5)
detected_faces = face_cascade.detectMultiScale(gray, 1.3, 5)

# 검출된 각 얼굴에 블러 효과 적용
for (x, y, width, height) in detected_faces: 
    # 얼굴 영역 추출
    face_region = image[y:y+height, x:x+width]
    
    # 모자이크 효과: 작게 축소했다가 다시 확대
    face_region = cv2.resize(face_region, (20, 20))
    face_region = cv2.resize(face_region, (width, height), interpolation=cv2.INTER_AREA)
    
    # 블러 처리된 얼굴을 원본 이미지에 적용
    image[y:y+height, x:x+width] = face_region

# 결과 이미지 표시
cv2.imshow("image", image) 
cv2.waitKey(0)
cv2.destroyAllWindows()