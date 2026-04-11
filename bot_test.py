import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta # 시간에 관련된 도구를 더 추가했습니다.
import re
import os 

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')
NOTION_TOKEN = os.environ.get('NOTION_TOKEN')
DATABASE_ID = os.environ.get('DATABASE_ID')

# ---------------------------------------------------------
# [단계 1] 기상청 데이터 수집 (안동 북후면 전용)
# ---------------------------------------------------------
print("기상청에서 북후면 날씨를 가져오는 중...")
weather_url = "https://www.weather.go.kr/w/wnuri-fct2021/main/current-weather.do?code=4717032000"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

try:
    response = requests.get(weather_url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    temp_raw = soup.select_one('.tmp').text
    temp_match = re.findall(r"[-+]?\d*\.\d+|\d+", temp_raw)
    temp = float(temp_match[0]) if temp_match else 20.0
    
    weather_status = soup.select_one('.wic').text.strip()
    print(f"✅ 기상청 수집 성공: {temp}도, {weather_status}")
except Exception as e:
    temp = 20.0
    weather_status = "정보 확인 불가"
    print(f"⚠️ 날씨 수집 실패: {e}")

# ★ 여기가 핵심입니다! 로봇에게 한국 시간(KST, UTC+9)을 강제로 알려줍니다.
KST = timezone(timedelta(hours=9))
today_date = datetime.now(KST).strftime('%Y-%m-%d %H:%M')

# ---------------------------------------------------------
# [단계 2] 스마트 조언 만들기
# ---------------------------------------------------------
advice = ""
if "비" in weather_status or "소나기" in weather_status:
    advice = "☔ 오늘은 비 소식이 있어 물주기는 쉬어가도 좋겠네요."
elif temp >= 20.0:
    advice = "☀️ 기온이 따뜻합니다. 새로 심은 수국과 연꽃에 물을 듬뿍 주세요!"
else:
    advice = "🌱 정원 돌보기에 좋은 날씨입니다. 작물들이 잘 자라고 있는지 둘러보세요."

# ---------------------------------------------------------
# [단계 3] 텔레그램 전송 및 노션 기록
# ---------------------------------------------------------
msg = f"🏛️ [기상청 북후면 예보]\n📅 {today_date}\n🌡️ 온도: {temp}°C\n☁️ 날씨: {weather_status}\n\n💡 조언: {advice}"
requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", data={'chat_id': CHAT_ID, 'text': msg})

notion_url = "https://api.notion.com/v1/pages"
notion_headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

new_page = {
    "parent": {"database_id": DATABASE_ID},
    "properties": {
        "이름": {"title": [{"text": {"content": f"{today_date} 기상청 날씨 기록"}}]}
    },
    "children": [
        {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": f"🌡️ 온도: {temp}°C\n☁️ 날씨: {weather_status}\n📜 조언: {advice}"}}]}}
    ]
}

notion_res = requests.post(notion_url, headers=notion_headers, json=new_page)

if notion_res.status_code == 200:
    print("🎉 대성공! 텔레그램과 노션에 모두 완벽하게 기록되었습니다.")
else:
    print(f"❌ 노션 기록 실패! (에러 코드: {notion_res.status_code})")})")
