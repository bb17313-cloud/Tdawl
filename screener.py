import os
import json
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timezone, timedelta

STATE_FILE = "saudi_state.json"

MIN_PCT = 0.5
MIN_AVG_VOLUME = 15000
TOP_N = 50
LIST_LIMIT = 10  # عدد العناصر في كل قائمة إضافية (ارتفاعاً / انخفاضاً / حجماً / قيمة) للحفاظ على وضوح الرسالة
MAX_TG_LEN = 3800

API_BASES = (
    "https://api.sahmk.sa/api/v1",
    "https://app.sahmk.sa/api/v1",
)

SAUDI_NAMES = {
    "1120": "الراجحي", "1150": "الإنماء",
    "2222": "أرامكو", "2380": "بترو رابغ", "2381": "لوبريف", "2382": "أديس",
    "4030": "البحري", "4031": "الخدمات الأرضية", "4200": "الدريس",
    "1201": "تكوين", "1202": "مبكو", "1210": "بي سي آي", "1211": "معادن",
    "1212": "أسترا", "1213": "نسيج", "1214": "شاكر", "1301": "أسلاك",
    "1302": "بوان", "1303": "الصناعات الكهربائية", "1304": "اليمامة للحديد",
    "1320": "أنابيب السعودية", "1321": "أنابيب الشرق", "1322": "أماك",
    "2001": "كيمانول", "2010": "سابك", "2020": "سابك للمغذيات", "2060": "التصنيع",
    "2090": "معدنية", "2150": "زجاج", "2170": "اللجين", "2180": "فيبكو",
    "2200": "أنابيب", "2210": "نماء", "2220": "الوطنية", "2223": "لوبريف",
    "2240": "الزامل", "2250": "المجموعة", "2290": "ينساب", "2300": "صناعة الورق",
    "2310": "سبكيم", "2330": "المتقدمة", "2350": "كيان", "3002": "أسمنت نجران",
    "3003": "أسمنت المدينة", "3004": "أسمنت الشمالية", "3005": "أسمنت أم القرى",
    "3007": "الواحة", "3008": "الكثيري", "3010": "أسمنت العربية", "3020": "أسمنت اليمامة",
    "3030": "أسمنت السعودية", "3040": "أسمنت القصيم", "3050": "أسمنت الجنوب",
    "3060": "أسمنت ينبع", "3080": "أسمنت الشرقية", "3090": "أسمنت تبوك",
    "3091": "أسمنت الجوف", "3092": "أسمنت الرياض",
    "1810": "سيرا", "1820": "مجموعة الحكير", "1830": "وقت اللياقة", "1831": "مهارة",
    "1832": "صدر", "1833": "الموارد", "1834": "سماسكو", "2040": "الخزف",
    "2110": "الكابلات", "2140": "أيان", "2160": "أميانتيت", "2190": "سيسكو",
    "2230": "الكيميائية", "2320": "البابطين", "2360": "الفخارية", "2370": "مسك",
    "4110": "باتك", "4140": "صادرات", "4141": "العمران", "4142": "كابلات الرياض",
    "4143": "تالكو", "4270": "طباعة وتغليف", "6004": "كاتريون",
    "2130": "صدق", "2340": "العبداللطيف", "4011": "لازوردي", "4012": "الأصيل",
    "4040": "سابتكو", "4170": "شمس", "4180": "مجموعة فتيحي", "4210": "الأبحاث والإعلام",
    "4260": "بدجت", "4261": "ذيب", "4262": "لومي", "4263": "سال",
    "4290": "الخليج للتدريب", "4291": "الوطنية للتعليم", "4292": "عطاء", "6002": "هرفي",
    "2050": "صافولا", "2100": "وفرة", "2120": "متطورة", "2270": "سدافكو",
    "2280": "المراعي", "2281": "تنمية", "2282": "نقي", "2283": "المطاحن الأولى",
    "2284": "المطاحن الحديثة", "4001": "أسواق العثيم", "4003": "إكسترا",
    "4006": "أسواق المزرعة", "4008": "ساكو", "4050": "ساسكو", "4051": "باعظيم",
    "4160": "ثمار", "4161": "بن داود", "4162": "المنجم", "4163": "المطاحن الأولى",
    "4164": "المطاحن الحديثة", "4165": "الماجدية", "4190": "جرير",
    "4191": "أبو معطي", "4192": "السيف غاليري", "4240": "سينومي ريتيل",
    "6001": "حلواني", "6010": "نادك", "6012": "ريدان", "6013": "التطويرية الغذائية",
    "6014": "الآمار", "6015": "أمريكانا", "6016": "برغرايززر", "6020": "جاكو",
    "6040": "تبوك الزراعية", "6050": "الأسماك", "6060": "الشرقية للتنمية",
    "6070": "الجوف الزراعية", "6090": "جازادكو",
    "2070": "الدوائية", "4002": "المواساة", "4004": "دلة الصحية", "4005": "رعاية",
    "4007": "الحمادي", "4009": "السعودي الألماني", "4013": "الحبيب",
    "4014": "أفالون", "4015": "جمجوم فارما", "4016": "الدواء", "4017": "فقيه الطبية",
    "1182": "أملاك", "1183": "سهل", "4080": "سناد القابضة", "4081": "النايفات",
    "4082": "مرنة", "4083": "تسهيل", "4130": "الباحة", "4280": "المملكة", "8313": "رسن",
    "8010": "التعاونية", "8012": "جزيرة تكافل", "8020": "ملاذ", "8030": "ميدغلف",
    "8040": "أليانز", "8050": "سلامة", "8060": "ولاء", "8070": "الدرع العربي",
    "8100": "سايكو", "8120": "اتحاد الخليج", "8150": "أسيج", "8160": "التأمين العربية",
    "8170": "الاتحاد", "8180": "الصقر", "8190": "المتحدة", "8200": "الإعادة",
    "8210": "بوبا العربية", "8230": "تكافل الراجحي", "8240": "تشب",
    "8250": "جي آي جي", "8260": "الخليجية", "8270": "بروج", "8280": "ليفا",
    "8300": "الوطنية", "8310": "أمانة", "8311": "عناية",
    "2080": "الغاز", "2081": "الخريف", "2082": "أكوا باور", "2083": "مرافق",
    "2084": "مياهنا", "5110": "كهرباء السعودية", "7010": "إس تي سي",
    "7020": "اتحاد اتصالات", "7030": "زين السعودية", "7040": "عذيب",
    "7200": "المعمر", "7201": "بحر العرب", "7202": "سلوشنز", "7203": "علم",
    "7204": "توبي", "7211": "أفالون",
    "4020": "العقارية", "4090": "طيبة", "4100": "مكة", "4150": "التعمير",
    "4220": "إعمار", "4230": "البحر الأحمر", "4250": "جبل عمر", "4300": "دار الأركان",
    "4310": "مدينة المعرفة", "4320": "الأندلس", "4321": "سينومي سنترز",
    "4322": "رتال", "4323": "سمو", "4324": "بنان"
}


def to_float(value):
    if value is None:
        return None
    try:
        return float(str(value).replace(",", "").replace("%", "").strip())
    except (ValueError, TypeError):
        return None


def pick_first_number(row, keys):
    for k in keys:
        if k in row and row[k] is not None:
            val = to_float(row[k])
            if val is not None:
                return val
    return None


def api_get_json(path, api_key):
    headers = {
        "X-API-Key": api_key,
        "User-Agent": "Mozilla/5.0 (compatible; TadawulMonitor/1.0)",
    }
    for base in API_BASES:
        url = f"{base}{path}"
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            print(f"HTTP {e.code} from {url}: {body}")
        except Exception as e:
            print(f"Request failed for {url}: {e}")
    return None


def extract_rows(data, preferred_keys):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in preferred_keys + ("results", "data", "stocks", "items"):
            if isinstance(data.get(key), list):
                return data[key]
    return []


def parse_stock_rows(data, preferred_keys):
    rows = extract_rows(data, preferred_keys)
    parsed = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        ticker = str(row.get("symbol") or row.get("ticker") or "").strip()
        if not ticker:
            continue

        price = pick_first_number(row, ("price", "last_price", "close"))
        pct = pick_first_number(row, ("change_percent", "pct_change", "percent_change", "change_pct"))
        volume = pick_first_number(row, ("volume", "avg_volume", "total_volume"))
        value = pick_first_number(row, ("value", "turnover", "trading_value", "amount"))

        name = (
            SAUDI_NAMES.get(ticker)
            or row.get("name")
            or row.get("name_ar")
            or row.get("name_en")
            or ""
        )

        parsed.append({
            "ticker": ticker,
            "name": name,
            "price": price,
            "pct": pct,
            "volume": volume,
            "value": value,
        })
    return parsed


def tv_link_for(ticker):
    return "https://www.tradingview.com/chart/?symbol=" + urllib.parse.quote(f"TADAWUL:{ticker}")


def format_stock_line(item, prefix_icon="•", show_metric=None):
    link = tv_link_for(item["ticker"])
    price_str = f"{item['price']:.2f}" if item["price"] is not None else "-"
    pct_str = f"{item['pct']:+.2f}%" if item["pct"] is not None else "-"
    base = f"{prefix_icon} <a href=\"{link}\">{item['ticker']}</a> {item['name']} | <code>{price_str}</code> | <code>{pct_str}</code>"
    if show_metric:
        base += f" | {show_metric}"
    return base


def fetch_market_lists(api_key):
    """
    يستخدم حد أقصى 4 طلبات للأسهم + 1 طلب لمؤشر تاسي = 5 طلبات كحد أقصى في كل تشغيل
    (20 تشغيلاً يومياً × 5 طلبات = 100 طلب كحد أقصى يومياً).
    """
    gainers_raw = api_get_json(f"/market/gainers/?limit={TOP_N}", api_key)
    losers_raw = api_get_json(f"/market/losers/?limit={LIST_LIMIT}", api_key)
    volume_raw = api_get_json(f"/market/most-active/?sort=volume&limit={LIST_LIMIT}", api_key)
    value_raw = api_get_json(f"/market/most-active/?sort=value&limit={LIST_LIMIT}", api_key)

    all_gainers = parse_stock_rows(gainers_raw, ("gainers",))
    top_rising_50 = [
        s for s in all_gainers
        if s["price"] is not None
        and s["pct"] is not None
        and s["pct"] >= MIN_PCT
        and (s["volume"] is None or s["volume"] >= MIN_AVG_VOLUME)
    ]
    top_rising_50.sort(key=lambda x: x["pct"], reverse=True)
    top_rising_50 = top_rising_50[:TOP_N]

    top_gainers = [s for s in all_gainers if s["pct"] is not None]
    top_gainers.sort(key=lambda x: x["pct"], reverse=True)
    top_gainers = top_gainers[:LIST_LIMIT]

    losers = parse_stock_rows(losers_raw, ("losers",))
    losers = [s for s in losers if s["pct"] is not None]
    losers.sort(key=lambda x: x["pct"])
    losers = losers[:LIST_LIMIT]

    by_volume = parse_stock_rows(volume_raw, ("most_active", "active", "by_volume"))
    by_volume = [s for s in by_volume if s["volume"] is not None]
    by_volume.sort(key=lambda x: x["volume"], reverse=True)
    by_volume = by_volume[:LIST_LIMIT]

    by_value = parse_stock_rows(value_raw, ("most_active", "active", "by_value"))
    by_value = [s for s in by_value if s["value"] is not None]
    by_value.sort(key=lambda x: x["value"], reverse=True)
    by_value = by_value[:LIST_LIMIT]

    return {
        "top_rising_50": top_rising_50,
        "top_gainers": top_gainers,
        "losers": losers,
        "by_volume": by_volume,
        "by_value": by_value,
    }


def fetch_tasi(api_key):
    data = api_get_json("/market/summary/?index=TASI", api_key)
    if not isinstance(data, dict):
        return None

    value = to_float(data.get("index_value"))
    pct = to_float(data.get("index_change_percent"))
    if value is None or pct is None or pct <= -100:
        print("TASI unexpected response:", json.dumps(data, ensure_ascii=False)[:300])
        return None

    change = value - (value / (1 + pct / 100))
    return {"value": value, "pct": pct, "change": change}


def load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception as e:
        print("Failed to load state:", e)
        return {}


def save_state(snapshot):
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Failed to save state:", e)


def build_message_chunks(header, lines, footer):
    header_text = "\n".join(header)
    footer_text = "\n".join(footer)
    chunks = []
    current_lines = []
    current_len = len(header_text) + 1

    for line in lines:
        add_len = len(line) + 1
        if current_lines and (current_len + add_len > MAX_TG_LEN):
            chunks.append("\n".join([header_text] + current_lines))
            current_lines = [line]
            current_len = len(line) + 1
        else:
            current_lines.append(line)
            current_len += add_len

    if current_lines:
        base = [header_text] if not chunks else []
        chunks.append("\n".join(base + current_lines + [footer_text]))

    return chunks


def send_to_telegram(message_text):
    bot_token = (os.environ.get("TELEGRAM_TOKEN") or "").strip()
    chat_id = (os.environ.get("CHAT_ID") or "").strip()

    if not bot_token or not chat_id:
        print("Missing secrets")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message_text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data)

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            res = json.loads(response.read().decode("utf-8"))
            ok = bool(res.get("ok"))
            print("Telegram Sent:", ok)
            return ok
    except Exception as e:
        print("Telegram send error:", e)
        return False


def main():
    print("Scanning Saudi Market...")

    ksa_tz = timezone(timedelta(hours=3))
    now = datetime.now(ksa_tz)
    current_time = now.strftime("%H:%M")

    # أيام التداول فقط (أحد–خميس)
    if now.weekday() in (4, 5):  # الجمعة والسبت
        print(f"Outside trading days ({current_time}). Skipping.")
        return

    # من 10:00 حتى 15:30 بقوة
    market_start = now.replace(hour=10, minute=0, second=0, microsecond=0)
    market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
    if now < market_start or now > market_end:
        print(f"Outside market hours ({current_time}). Skipping.")
        return

    api_key = (os.environ.get("SAHMK_API_KEY") or "").strip()
    if not api_key:
        print("Missing SAHMK_API_KEY")
        return

    lists_data = fetch_market_lists(api_key)
    top_rising_50 = lists_data["top_rising_50"]
    top_gainers = lists_data["top_gainers"]
    losers = lists_data["losers"]
    by_volume = lists_data["by_volume"]
    by_value = lists_data["by_value"]

    has_any_data = any((top_rising_50, top_gainers, losers, by_volume, by_value))
    if not has_any_data:
        print("No market lists data found.")
        return

    old_snapshot = load_state()
    old_tickers = set(old_snapshot.keys()) if old_snapshot else None

    if top_rising_50:
        new_snapshot = {
            item["ticker"]: {"price": item["price"], "pct": item["pct"]}
            for item in top_rising_50
        }
        save_state(new_snapshot)

    tasi = fetch_tasi(api_key)
    header = [
        "🚨 <b>تقرير السوق السعودي المدمج</b>",
        f"⏰ <code>{current_time}</code>",
    ]
    if tasi:
        tasi_icon = "🟢" if tasi["pct"] >= 0 else "🔴"
        tasi_link = "https://www.tradingview.com/chart/?symbol=" + urllib.parse.quote("TADAWUL:TASI")
        header.append(
            f"{tasi_icon} <a href=\"{tasi_link}\">TASI</a>: <code>{tasi['value']:,.2f}</code> | <code>{tasi['change']:+,.2f}</code> (<code>{tasi['pct']:+.2f}%</code>)"
        )
    header.append("")

    lines = []

    # 1) أعلى 50 سهماً ارتفاعاً بأكثر من 0.5%
    lines.append(f"📈 <b>أعلى {len(top_rising_50)} سهماً ارتفاعاً (&gt; {MIN_PCT}%):</b>")
    if top_rising_50:
        for stock in top_rising_50:
            is_new = old_tickers is not None and stock["ticker"] not in old_tickers
            icon = "🆕" if is_new else "🟢"
            lines.append(format_stock_line(stock, prefix_icon=icon))
    else:
        lines.append("• لا توجد أسهم مطابقة حالياً.")
    lines.append("")

    # 2) الأكثر ارتفاعاً
    lines.append(f"🚀 <b>الأكثر ارتفاعاً (أعلى {LIST_LIMIT}):</b>")
    if top_gainers:
        for stock in top_gainers:
            lines.append(format_stock_line(stock, prefix_icon="🟢"))
    else:
        lines.append("• لا توجد بيانات متاحة.")
    lines.append("")

    # 3) الأكثر انخفاضاً
    lines.append(f"📉 <b>الأكثر انخفاضاً (أعلى {LIST_LIMIT}):</b>")
    if losers:
        for stock in losers:
            lines.append(format_stock_line(stock, prefix_icon="🔴"))
    else:
        lines.append("• لا توجد بيانات متاحة.")
    lines.append("")

    # 4) الأعلى من حيث الحجم
    lines.append(f"📊 <b>الأعلى من حيث الحجم (أعلى {LIST_LIMIT}):</b>")
    if by_volume:
        for stock in by_volume:
            lines.append(format_stock_line(stock, prefix_icon="📦", show_metric=f"حجم: <code>{stock['volume']:,.0f}</code>"))
    else:
        lines.append("• لا توجد بيانات متاحة.")
    lines.append("")

    # 5) الأعلى من حيث القيمة
    lines.append(f"💰 <b>الأعلى من حيث القيمة (أعلى {LIST_LIMIT}):</b>")
    if by_value:
        for stock in by_value:
            lines.append(format_stock_line(stock, prefix_icon="💵", show_metric=f"قيمة: <code>{stock['value']:,.0f}</code>"))
    else:
        lines.append("• لا توجد بيانات متاحة.")

    footer = ["", "📊 المصدر: sahmk.sa"]
    chunks = build_message_chunks(header, lines, footer)
    for chunk in chunks:
        send_to_telegram(chunk)


if __name__ == "__main__":
    main()
