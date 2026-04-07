# PDF Figure Capture

PDF 문서에서 그림(figure)을 자동으로 추출하여 이미지 파일로 저장하는 웹 애플리케이션입니다.

## 기능

- PDF 파일 업로드 (드래그 앤 드롭 지원)
- PDF 내 모든 그림/이미지 자동 추출
- 추출된 그림 갤러리 뷰로 미리보기
- 개별 이미지 다운로드
- 전체 이미지 ZIP 파일로 일괄 다운로드
- 페이지 번호, 이미지 크기 정보 표시

## 기술 스택

- **Backend**: Python / Flask
- **PDF 처리**: PyMuPDF (fitz)
- **이미지 변환**: Pillow
- **Frontend**: HTML / CSS / JavaScript (바닐라)

## 설치 및 실행

```bash
# 의존성 설치
pip install -r requirements.txt

# 서버 실행
python app.py
```

브라우저에서 `http://localhost:5000` 접속

## 사용법

1. 웹 페이지에서 PDF 파일을 드래그하거나 클릭하여 업로드
2. 자동으로 그림이 추출되어 갤러리에 표시됨
3. 개별 "저장" 버튼 또는 "전체 다운로드" 버튼으로 이미지 저장

## 제한 사항

- 최대 업로드 크기: 100MB
- 50x50px 미만의 작은 이미지(아이콘, 불릿 등)는 자동 제외
- 벡터 그래픽(SVG 기반 figure)은 래스터 이미지로 추출되지 않을 수 있음
