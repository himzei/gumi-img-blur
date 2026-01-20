# 얼굴 모자이크 처리 웹 애플리케이션

이미지를 업로드하면 자동으로 얼굴을 인식하여 모자이크 처리하는 Flask 웹 애플리케이션입니다.

## 기능

- 📤 이미지 업로드 (드래그 앤 드롭 지원)
- 🎭 자동 얼굴 인식 및 모자이크 처리
- 📥 처리된 이미지 다운로드
- 🎨 모던한 사용자 인터페이스

## 설치 방법

1. 필요한 패키지 설치:
```bash
pip install -r requirements.txt
```

## 실행 방법

```bash
python app.py
```

서버 실행 후 브라우저에서 `http://localhost:5000` 접속

## 지원 이미지 형식

- PNG
- JPG/JPEG
- GIF
- BMP

최대 파일 크기: 16MB

## 프로젝트 구조

```
img_blur/
├── app.py                 # Flask 서버 메인 파일
├── main.py                # 기존 모자이크 처리 스크립트
├── requirements.txt       # Python 패키지 의존성
├── templates/
│   └── index.html        # 웹 인터페이스 HTML
├── uploads/              # 업로드된 이미지 임시 저장 (자동 생성)
├── processed/            # 처리된 이미지 저장 (자동 생성)
└── images/               # 테스트 이미지
```

## 기술 스택

- **Backend**: Flask (Python 웹 프레임워크)
- **이미지 처리**: OpenCV (얼굴 인식 및 모자이크)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)

## 주요 기능 설명

### 얼굴 인식
- Haar Cascade Classifier를 사용하여 얼굴 검출
- 여러 얼굴이 있어도 모두 자동 검출

### 모자이크 처리
- 검출된 얼굴 영역을 20x20 픽셀로 축소 후 다시 확대
- 자연스러운 모자이크 효과 생성

### 보안
- 업로드된 원본 파일은 처리 후 자동 삭제
- 안전한 파일명 처리 (UUID 사용)
- 파일 형식 및 크기 검증
