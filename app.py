import os
from flask import Flask, render_template, request, send_file, jsonify
import cv2
import numpy as np
from werkzeug.utils import secure_filename
import uuid

app = Flask(__name__)

# 업로드 및 처리된 이미지 저장 폴더 설정
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# 폴더가 없으면 생성
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 최대 16MB

def allowed_file(filename):
    """허용된 파일 확장자인지 확인"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def apply_face_mosaic(image_path, output_path):
    """
    얼굴 인식 후 모자이크 처리 적용
    main.py의 로직을 함수로 변환
    """
    # 이미지 로드
    image = cv2.imread(image_path)
    
    # 이미지 로드 확인
    if image is None:
        raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {image_path}")
    
    # Haar Cascade 파일 로드
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    
    # Cascade 파일 로드 확인
    if face_cascade.empty():
        raise IOError(f"Haar Cascade 파일을 로드할 수 없습니다: {cascade_path}")
    
    # 그레이스케일 변환 (얼굴 인식을 위해 필요)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 얼굴 검출 (scaleFactor=1.3, minNeighbors=5)
    detected_faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    # 검출된 각 얼굴에 모자이크 효과 적용
    for (x, y, width, height) in detected_faces: 
        # 얼굴 영역 추출
        face_region = image[y:y+height, x:x+width]
        
        # 모자이크 효과: 작게 축소했다가 다시 확대
        face_region = cv2.resize(face_region, (20, 20))
        face_region = cv2.resize(face_region, (width, height), interpolation=cv2.INTER_AREA)
        
        # 모자이크 처리된 얼굴을 원본 이미지에 적용
        image[y:y+height, x:x+width] = face_region
    
    # 처리된 이미지 저장
    cv2.imwrite(output_path, image)
    
    # 검출된 얼굴 개수 반환
    return len(detected_faces)

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """이미지 업로드 및 모자이크 처리"""
    # 파일이 전송되었는지 확인
    if 'file' not in request.files:
        return jsonify({'error': '파일이 선택되지 않았습니다.'}), 400
    
    file = request.files['file']
    
    # 파일명이 비어있는지 확인
    if file.filename == '':
        return jsonify({'error': '파일이 선택되지 않았습니다.'}), 400
    
    # 파일 형식 확인
    if not allowed_file(file.filename):
        return jsonify({'error': '지원하지 않는 파일 형식입니다. (png, jpg, jpeg, gif, bmp만 가능)'}), 400
    
    try:
        # 고유한 파일명 생성 (UUID 사용)
        file_extension = secure_filename(file.filename).rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        
        # 업로드된 파일 저장
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(upload_path)
        
        # 모자이크 처리
        processed_filename = f"processed_{unique_filename}"
        processed_path = os.path.join(app.config['PROCESSED_FOLDER'], processed_filename)
        
        face_count = apply_face_mosaic(upload_path, processed_path)
        
        # 원본 파일 삭제 (선택사항: 보안을 위해)
        os.remove(upload_path)
        
        return jsonify({
            'success': True,
            'filename': processed_filename,
            'face_count': face_count,
            'message': f'{face_count}개의 얼굴이 검출되어 모자이크 처리되었습니다.'
        })
        
    except Exception as e:
        # 에러 발생 시 업로드된 파일 정리
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({'error': f'처리 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """처리된 이미지 다운로드"""
    try:
        # 파일명 보안 처리
        safe_filename = secure_filename(filename)
        file_path = os.path.join(app.config['PROCESSED_FOLDER'], safe_filename)
        
        # 파일 존재 여부 확인
        if not os.path.exists(file_path):
            return jsonify({'error': '파일을 찾을 수 없습니다.'}), 404
        
        # 파일 다운로드
        return send_file(file_path, as_attachment=True, download_name=f"mosaic_{safe_filename}")
        
    except Exception as e:
        return jsonify({'error': f'다운로드 중 오류가 발생했습니다: {str(e)}'}), 500

@app.route('/cleanup', methods=['POST'])
def cleanup_files():
    """처리된 파일 정리 (선택사항)"""
    try:
        # processed 폴더의 모든 파일 삭제
        for filename in os.listdir(app.config['PROCESSED_FOLDER']):
            file_path = os.path.join(app.config['PROCESSED_FOLDER'], filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        
        return jsonify({'success': True, 'message': '파일이 정리되었습니다.'})
    except Exception as e:
        return jsonify({'error': f'정리 중 오류가 발생했습니다: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
