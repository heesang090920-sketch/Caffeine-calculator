# 청소년 카페인 & 수면 계산기 (Streamlit)

## GitHub 업로드
1. GitHub에서 새 Public repository를 만듭니다.
2. `streamlit_app.py`와 `requirements.txt`를 업로드합니다.
3. Commit changes를 누릅니다.

## Streamlit 배포
1. https://share.streamlit.io/ 에서 GitHub 계정으로 로그인합니다.
2. Create app을 선택합니다.
3. Repository와 `main` 브랜치를 선택합니다.
4. Main file path에 `streamlit_app.py`를 입력합니다.
5. Deploy를 누릅니다.

## 로컬 실행
```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 모델 및 주의사항
- 음료별 카페인 양은 대표적인 예시값이며 실제 제품 표시를 우선해야 합니다.
- 2.5 mg/kg, 반감기 5시간, 수면 전 기준 7.3 μM는 사용자가 제공한 자료에 기반한 계산 가정입니다.
- 결과는 의료적 안전성 판단이나 진단이 아닌 교육용 단순 추정입니다.
