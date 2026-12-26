import math
from datetime import datetime, date, time, timedelta

import streamlit as st

# --- 기본 가정 및 음료별 카페인 함량(대표적인 예시값, 제품에 따라 다름) ---
CAFFEINE_MW = 194.19  # g/mol
HALF_LIFE_HOURS = 5.0
SLEEP_THRESHOLD_UM = 7.3

# 음료 1회 제공량당 대표 카페인 함량(mg)
# 실제 함량은 브랜드, 용량, 추출 방식 및 제품에 따라 크게 달라질 수 있습니다.
DRINKS = {
    "아메리카노 (약  shot 2개 /  tall 사이즈)": 150,
    "에스프레소 (1샷)": 63,
    "드립 커피 (약 240 mL)": 95,
    "인스턴트 커피 (1봉/1잔)": 60,
    "녹차 (약 240 mL)": 30,
    "홍차 (약 240 mL)": 47,
    "콜라 (약 355 mL)": 34,
    "에너지음료 (약 250 mL)": 80,
    "디카페인 커피 (약 240 mL)": 5,
}

st.set_page_config(page_title="청소년 카페인·수면 계산기", page_icon="☕", layout="centered")

st.title("☕ 청소년 카페인 & 수면 계산기")
st.write(
    "마실 음료와 양, 체중을 입력하면 하루 카페인 섭취 참고량과 비교하고, "
    "카페인이 체내에서 감소하는 과정을 단순 모델로 계산해 취침 전 예상 농도와 음료 섭취 가능 시점을 보여줍니다."
)

st.warning(
    "이 앱은 교육용 추정 도구입니다. 음료의 실제 카페인 함량과 개인별 대사 속도는 다르며, "
    "7.3 μM 및 체중 1 kg당 2.5 mg은 계산을 위한 참고 가정이지 모든 청소년에게 적용되는 의학적 안전 기준이 아닙니다."
)

st.subheader("1. 오늘 마실 음료 입력")
c1, c2 = st.columns(2)
with c1:
    weight = st.number_input("체중 (kg)", min_value=10.0, max_value=200.0, value=50.0, step=1.0)
with c2:
    servings = st.number_input("선택한 음료의 잔/캔 수", min_value=0.0, max_value=20.0, value=1.0, step=0.5)

drink = st.selectbox("카페인 음료 종류", list(DRINKS.keys()))
default_mg = float(DRINKS[drink])
caffeine_per_serving = st.number_input(
    "1잔/1캔당 카페인 함량 (mg)",
    min_value=0.0,
    max_value=2000.0,
    value=default_mg,
    step=1.0,
    help="제품 라벨에 표시된 카페인 함량을 알고 있다면 이 값을 수정하세요."
)

total_caffeine = servings * caffeine_per_serving
daily_reference = weight * 2.5

m1, m2 = st.columns(2)
m1.metric("예상 카페인 섭취량", f"{total_caffeine:.1f} mg")
m2.metric("체중 기준 참고량 (2.5 mg/kg)", f"{daily_reference:.1f} mg")

if total_caffeine <= daily_reference:
    st.success(f"입력한 양은 2.5 mg/kg 계산 참고량의 {total_caffeine / daily_reference * 100:.1f}%입니다.")
else:
    st.error(
        f"입력한 양은 2.5 mg/kg 계산 참고량을 {total_caffeine - daily_reference:.1f} mg "
        f"초과합니다. 이는 앱에 설정된 참고값과의 비교이며, 안전성을 판정하는 진단은 아닙니다."
    )

st.caption("음료별 기본 카페인 함량은 대표적인 예시값입니다. 실제 제품의 영양정보/카페인 표시를 우선 확인하세요.")

st.divider()
st.subheader("2. 취침 전 카페인 농도 추정")

b1, b2 = st.columns(2)
with b1:
    vd_min = st.number_input("분포용적 하한 (L/kg)", min_value=0.1, max_value=2.0, value=0.6, step=0.05)
with b2:
    vd_max = st.number_input("분포용적 상한 (L/kg)", min_value=0.1, max_value=2.0, value=0.7, step=0.05)

if vd_min > vd_max:
    st.error("분포용적 하한은 상한보다 작거나 같아야 합니다.")
    st.stop()

today = date.today()
bedtime = st.time_input("오늘 잠자리에 들 예정인 시각", value=time(23, 0))
now = datetime.now()
bedtime_dt = datetime.combine(today, bedtime)
if bedtime_dt <= now:
    bedtime_dt += timedelta(days=1)

hours_until_bed = max(0.0, (bedtime_dt - now).total_seconds() / 3600)

# 반감기 5시간인 1차 소실 모델: 남은 비율 = (1/2)^(시간/반감기)
def remaining_fraction(hours):
    return 0.5 ** (max(0.0, hours) / HALF_LIFE_HOURS)

# 7.3 μM를 mg/L로 변환
threshold_mg_l = SLEEP_THRESHOLD_UM * CAFFEINE_MW / 1000

# 섭취 직후 혈중 농도 추정: 총 섭취량 / 분포용적(L/kg × 체중)
# 분포용적 하한일수록 추정 농도가 높게 계산됨
initial_conc_high = total_caffeine / (vd_min * weight) if total_caffeine else 0.0
initial_conc_low = total_caffeine / (vd_max * weight) if total_caffeine else 0.0

# 취침까지 현재 시점부터의 시간 동안 감소한다고 가정
bed_conc_low = initial_conc_low * remaining_fraction(hours_until_bed)
bed_conc_high = initial_conc_high * remaining_fraction(hours_until_bed)

def mg_l_to_um(mg_l):
    return mg_l * 1000 / CAFFEINE_MW

bed_um_low = mg_l_to_um(bed_conc_low)
bed_um_high = mg_l_to_um(bed_conc_high)

st.write(f"현재 시각부터 취침까지 약 **{hours_until_bed:.2f}시간** 남았습니다.")
r1, r2 = st.columns(2)
r1.metric("취침 전 예상 농도 범위", f"{bed_um_low:.2f}–{bed_um_high:.2f} μM")
r2.metric("계산에 사용한 기준 농도", f"{SLEEP_THRESHOLD_UM:.1f} μM")

if bed_um_high <= SLEEP_THRESHOLD_UM:
    st.success("현재 입력값과 가정에 따르면 취침 전 예상 농도 범위가 7.3 μM 이하입니다.")
elif bed_um_low > SLEEP_THRESHOLD_UM:
    st.error("현재 입력값과 가정에 따르면 취침 전 예상 농도 범위가 7.3 μM를 초과합니다.")
else:
    st.info("분포용적 가정에 따라 결과가 기준 농도의 양쪽에 걸쳐 있습니다. 실제 농도는 달라질 수 있습니다.")

st.divider()
st.subheader("3. 이 음료를 마실 수 있는 가장 늦은 시점 추정")

st.write(
    "아래 계산은 입력한 카페인 양을 한 번에 섭취한다고 가정하고, "
    "취침 시점의 추정 농도가 7.3 μM 이하가 되기 위한 최소 경과 시간을 계산합니다."
)

# 안전측(더 높은 농도 추정치, vd_min)을 기준으로 계산
if total_caffeine <= 0:
    st.info("카페인 섭취량이 0 mg이므로 시간 제한을 계산할 필요가 없습니다.")
elif initial_conc_high <= threshold_mg_l:
    st.success("이 단순 모델에서는 섭취 직후 추정 농도도 기준 농도 이하입니다. 다만 카페인이 수면에 미치는 영향이 없다는 뜻은 아닙니다.")
else:
    required_hours = HALF_LIFE_HOURS * math.log(initial_conc_high / threshold_mg_l, 2)
    latest_dt = bedtime_dt - timedelta(hours=required_hours)
    st.metric("취침 전 필요한 최소 경과 시간", f"{required_hours:.1f}시간")
    st.metric("계산상 가장 늦은 섭취 시점", latest_dt.strftime("%m월 %d일 %H:%M"))
    if latest_dt <= now:
        st.warning(
            "계산된 가장 늦은 섭취 시점이 이미 지났습니다. 이 모델의 가정에서는 지금 마시면 "
            "취침 시점에 기준 농도를 넘을 수 있으므로 카페인 음료를 피하는 편이 더 보수적입니다."
        )
    else:
        st.info("이는 수면을 보장하는 시각이 아니라, 설정한 농도 기준에 맞춘 단순 수학적 추정 시각입니다.")

with st.expander("계산 원리 보기"):
    st.markdown(
        f"""
        **① 하루 섭취 참고량**

        `체중 × 2.5 mg/kg = {weight:.1f} × 2.5 = {daily_reference:.1f} mg`

        **② 반감기 모델**

        반감기를 5시간으로 가정하면 남은 양은 다음과 같이 계산합니다.

        `남은 비율 = (1/2)^(경과 시간 / 5)`

        이는 매시간 정확히 13%씩 일정량이 빠져나간다는 뜻이 아니라, 지수적으로 감소하는 모델입니다.

        **③ 수면 전 기준 농도**

        `7.3 μM × 194.19 ÷ 1000 = {threshold_mg_l:.4f} mg/L`

        **④ 체내 농도 추정**

        `추정 농도(mg/L) = 카페인 양(mg) ÷ (분포용적(L/kg) × 체중(kg))`

        이후 반감기 모델을 적용해 취침 시점의 농도를 추정합니다.
        """
    )

st.caption(
    "중요한 한계: 실제 카페인은 섭취 직후 즉시 전량 흡수되지 않고 흡수·분포·대사 과정이 진행됩니다. "
    "개인별 반감기도 5시간으로 고정되지 않습니다. 이 앱은 복잡한 약동학을 단순화한 학습용 모델입니다."
)
