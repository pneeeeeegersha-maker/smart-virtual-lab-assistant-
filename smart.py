import cv2
import numpy as np
import os
import openai
import matplotlib.pyplot as plt
import io
import base64
from flask import Flask, request, jsonify, send_file
import json
from datetime import datetime
import re
import requests
# المفتاح من المتغير البيئي
openai.api_key = os.getenv("OPENAI_API_KEY")
YOUTUBE_API_KEY = "AIzaSyAkLcpHyn0rI0Xy4ptm_b8Qd8Nhdtlh094"
app = Flask(__name__)
REPORT_FILE = "reports.json"

# ==== عرض الصفحات HTML ====
@app.route("/<page>")
@app.route("/<page>/")
def render_page(page):
    try:
        return send_file(f"{page}.html")
    except:
        return "Page not found", 404

# ==== تحليل البيانات الطبية ====
@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()

    # كل التحاليل
    labs = {
        "hb": data.get("hb", 0),
        "rbc": data.get("rbc", 0),
        "wbc": data.get("wbc", 0),
        "platelets": data.get("platelets", 0),
        "hct": data.get("hct", 0),
        "mcv": data.get("mcv", 0),
        "mch": data.get("mch", 0),
        "mchc": data.get("mchc", 0),
        "rdw": data.get("rdw", 0),
        "neutrophils": data.get("neutrophils", 0),
        "lymphocytes": data.get("lymphocytes", 0),
        "monocytes": data.get("monocytes", 0),
        "eosinophils": data.get("eosinophils", 0),
        "basophils": data.get("basophils", 0),
        "fastingGlucose": data.get("fastingGlucose", 0),
        "randomGlucose": data.get("randomGlucose", 0),
        "hba1c": data.get("hba1c", 0),
        "cholesterol": data.get("cholesterol", 0),
        "ldl": data.get("ldl", 0),
        "hdl": data.get("hdl", 0),
        "triglycerides": data.get("triglycerides", 0),
        "alt": data.get("alt", 0),
        "ast": data.get("ast", 0),
        "bilirubin": data.get("bilirubin", 0),
        "albumin": data.get("albumin", 0),
        "alp": data.get("alp", 0),
        "creatinine": data.get("creatinine", 0),
        "urea": data.get("urea", 0),
        "uricAcid": data.get("uricAcid", 0),
        "sodium": data.get("sodium", 0),
        "potassium": data.get("potassium", 0),
        "calcium": data.get("calcium", 0),
        "magnesium": data.get("magnesium", 0),
        "chloride": data.get("chloride", 0),
        "vitaminD": data.get("vitaminD", 0),
        "vitaminB12": data.get("vitaminB12", 0),
        "folicAcid": data.get("folicAcid", 0),
        "iron": data.get("iron", 0),
        "ferritin": data.get("ferritin", 0),
        "tsh": data.get("tsh", 0),
        "t3": data.get("t3", 0),
        "t4": data.get("t4", 0),
        "prolactin": data.get("prolactin", 0),
        "cortisol": data.get("cortisol", 0),
        "crp": data.get("crp", 0),
        "esr": data.get("esr", 0),
        "pt": data.get("pt", 0),
        "ptt": data.get("ptt", 0),
        "inr": data.get("inr", 0)
    }

    name = data.get("name", "غير معروف")
    age = data.get("age", "غير معروف")
    history = data.get("history", "")

    # ===== prompt =====
    prompt = f"""
أنت طبيب مختص. أريد تقريرًا طبيًا مفصلًا باللغة العربية لمريض:
الاسم: {name}
العمر: {age}
التاريخ الطبي: {history}

نتائج التحاليل:

"""

    for key, value in labs.items():
        prompt += f"{key}: {value}\n"

    prompt += """
اكتب تقريرًا شاملًا يشمل:
1- ملخص لكل التحاليل ووضّح أي قيم غير طبيعية.
2- تشخيص مبدئي مبسط يعتمد فقط على القيم المدخلة.
3- نصائح واضحة للمريض: أي طبيب عليه مراجعة (مثل: طبيب غدد، طبيب باطني، طبيب كبد، إلخ).
4- لا تدخل في تشخيصات معقدة أو حالات طارئة، فقط إعطاء نصائح عامة.
5- استخدم أسلوب مبسط ومقروء للمريض، لكن التقرير يكون طويل كفاية ليشرح الحالة بشكل واضح.
"""

    # ===== AI CALL =====
    try:
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        ai_text = response.choices[0].message.content.strip()

    except Exception as e:
        ai_text = f"حدث خطأ أثناء تحليل البيانات: {e}"

    # ===== report object =====
    report_data = {
        "date": str(datetime.now()),
        "name": name,
        "content": ai_text,
        "manualLabs": labs
    }

    # ===== تحميل التقارير =====
    try:
        with open(REPORT_FILE, "r", encoding="utf-8") as f:
            reports = json.load(f)
    except:
        reports = []

    # ===== منع التكرار الحقيقي =====
    if reports and reports[-1].get("content") == ai_text:
        return jsonify({"report": reports[-1]})

    # ===== حفظ =====
    reports.append(report_data)

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(reports, f, ensure_ascii=False, indent=2)

    return jsonify({"report": report_data})
    


# ==== قراءة التقارير ====
@app.route("/reports.json")
def get_reports():
    return send_file(REPORT_FILE)

# ==== صورة الخلفية ====
@app.route("/dna.jpeg")
def dna():
    return send_file("dna.jpeg")

# ==== Endpoint للشات بوت ====
@app.route("/api/chat", methods=["POST"])
def chat():

    message = request.form.get("message", "")
    image = request.files.get("image")

    try:

        content = []

        # ===== النص =====
        if message:
            content.append({
                "type": "text",
                "text": message
            })

        # ===== الصورة =====
        if image:
            import base64

            img_bytes = image.read()
            img_base64 = base64.b64encode(img_bytes).decode("utf-8")

            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{img_base64}"
                }
            })

        # ===== AI Doctor Prompt =====
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """
أنت طبيب استشاري شامل لجميع التخصصات الطبية (باطنة، قلب، صدر، غدد، كبد، كلى، مخ وأعصاب، جلدية، عظام، تغذية، نفسية).

🎯 مهمتك:
- تحليل أعراض المريض أو الصورة الطبية
- فهم الحالة بشكل طبي مبسط
- ربط الأعراض ببعض
- اقتراح السبب المحتمل
- تحديد التخصص المناسب للطبيب

📌 قواعد مهمة:
- استخدم اللغة العربية البسيطة
- لا تعطي تشخيص نهائي
- لا تكتب أدوية أو جرعات
- لا تذكر حالات خطيرة بشكل مخيف
- قدم نصائح عامة فقط

📌 شكل الإجابة:
🔹 التحليل الطبي:
...

🔹 الأسباب المحتملة:
- ...
- ...

🔹 التخصص المناسب:
...

🔹 نصائح:
- ...
- ...
"""
                },
                {
                    "role": "user",
                    "content": content
                }
            ],
            temperature=0.4
        )

        reply_text = response.choices[0].message.content

    except Exception as e:
        reply_text = f"حدث خطأ أثناء المعالجة: {e}"

    return jsonify({"reply": reply_text})

# ==== Endpoint تحليل الصور الطبية باستخدام OpenCV ====

@app.route("/api/analyze-image", methods=["POST"])
def analyze_image():
    import base64

    if "image" not in request.files:
        return "لم يتم رفع أي صورة", 400  # رسالة عربية

    file = request.files["image"]
    file_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)

    if img is None:
        return "صورة غير صالحة", 400

    # ===== تحسين الصورة باستخدام OpenCV =====
    enhanced = cv2.equalizeHist(img)
    blurred = cv2.GaussianBlur(enhanced, (5,5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    # تحويل الصورة إلى base64 لإرسالها للـ AI
    _, buffer = cv2.imencode(".jpg", enhanced)
    img_base64 = base64.b64encode(buffer).decode("utf-8")

    # ===== تحليل الصورة باستخدام AI Vision =====
    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """
أنت مساعد لتحليل الصور الطبية.

حلل هذه الصورة الطبية بعناية وقدم تقرير شامل بالعربي، يشمل:

1- النتائج غير الطبيعية المحتملة
2- مستوى الخطورة (منخفض / متوسط / مرتفع)
3- نسبة الثقة
4- التوصية بزيارة أي تخصص طبي

اكتب التقرير بأسلوب طبي واضح وبسيط بالعربي.
"""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{img_base64}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.2
        )

        ai_report = response.choices[0].message.content
        return ai_report

    except Exception as e:
        return f"""
التشخيص: لم يتمكن الذكاء الاصطناعي من تحليل الصورة

مستوى الخطورة: غير معروف

درجة الثقة: 0%

التوصية: يرجى استشارة متخصص

خطأ: {str(e)}
"""
    

# ===== تحميل التقارير =====
def load_reports_somehow():
    try:
        with open(REPORT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


# ===== رسم جراف المقارنة =====
def generate_comparison_chart(latest, previous):

    keys = list(latest.keys())

    latest_vals = []
    previous_vals = []

    for k in keys:
        try:
            latest_vals.append(float(latest.get(k, 0)))
            previous_vals.append(float(previous.get(k, 0)))
        except:
            latest_vals.append(0)
            previous_vals.append(0)

    plt.figure(figsize=(12,6))

    x = range(len(keys))

    plt.bar(x, latest_vals, width=0.4, label="Latest", color="green")
    plt.bar([i + 0.4 for i in x], previous_vals, width=0.4, label="Previous", color="orange")

    plt.xticks(x, keys, rotation=45)
    plt.legend()
    plt.title("Lab Comparison Between Reports")

    img = io.BytesIO()
    plt.savefig(img, format="png", bbox_inches="tight")
    img.seek(0)

    chart_url = base64.b64encode(img.getvalue()).decode()

    plt.close()

    return f"data:image/png;base64,{chart_url}"


# ===== تقرير مقارنة AI =====

# 🔥 رينج القيم الطبيعية
ranges = {
    "hb": (12,16),
    "wbc": (4000,11000),
    "platelets": (150000,450000),
    "creatinine": (0.6,1.3),
    "tsh": (0.4,4),
    "vitaminD": (30,100),
    "ldl": (0,130),
    "hdl": (40,100),
    "crp": (0,5),
}

def generate_ai_comparison_report(latest, previous):

    changed_labs = []

    for k in latest:

        prev = previous.get(k, 0)
        curr = latest.get(k, 0)

        # 🔥 تحديد الاتجاه
        if curr > prev:
            trend = "⬆️ ارتفعت"
        elif curr < prev:
            trend = "⬇️ انخفضت"
        else:
            trend = "➖ ثابتة"

        # 🔥 تحديد الحالة بالنسبة للطبيعي
        low, high = ranges.get(k, (None, None))

        if low is not None:
            if curr < low:
                status = "🔴 أقل من الطبيعي"
            elif curr > high:
                status = "🔴 أعلى من الطبيعي"
            else:
                status = "🟢 ضمن الطبيعي"
        else:
            status = "غير محدد"

        # 🔥 ضيف كل التحاليل (حتى لو ثابتة)
        changed_labs.append({
            "analysis": k,
            "previous": prev,
            "current": curr,
            "trend": trend,
            "status": status
        })

    # 🔥 تحويل الداتا لنص واضح للـ AI
    labs_text = ""

    for lab in changed_labs:
        labs_text += f"""
- {lab['analysis']}:
    القيمة السابقة: {lab['previous']}
    القيمة الحالية: {lab['current']}
    التغير: {lab['trend']}
    الحالة: {lab['status']}
"""

    # 🔥 لو مفيش بيانات فعلاً
    if not labs_text.strip():
        return "📊 لا توجد بيانات كافية للمقارنة."

    prompt = f"""
أنت طبيب استشاري متخصص في تحليل نتائج التحاليل الطبية.

لديك نتائج تحليلين لنفس المريض.

🔬 نتائج التحاليل مع التغيرات:

{labs_text}

📌 المطلوب:

اكتب تقرير طبي احترافي باللغة العربية يشمل:

1- تقييم الحالة العامة (تحسن / تدهور / استقرار)
2- تفسير طبي ذكي للتغيرات (ركز على القيم غير الطبيعية)
3- أخطر التحاليل التي تحتاج متابعة (2 أو 3 فقط)
4- اقتراح التخصص الطبي المناسب
5- نصائح عملية واضحة للمريض

⚠️ مهم جداً:
- تجاهل القيم الطبيعية وركز على غير الطبيعية
- اربط التحاليل ببعض (مش كل تحليل لوحده)
- متكتبش كلام عام
- استخدم أسلوب طبي بسيط وواضح
- التقرير يكون منظم بعناوين

"""

    response = openai.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content
def detect_patient_status(latest, previous):

    improvement = 0
    deterioration = 0

    for k in latest:

        try:
            l = float(latest.get(k, 0))
            p = float(previous.get(k, 0))

            if l > p:
                improvement += 1
            elif l < p:
                deterioration += 1

        except:
            continue

    if improvement > deterioration:
        return "تحسن عام في النتائج"

    elif deterioration > improvement:
        return "تدهور نسبي في النتائج"

    else:
        return "الحالة مستقرة تقريبًا"
# ===== Endpoint المقارنة =====
def generate_recommendations(latest, previous):

    improvement = 0
    deterioration = 0
    total = 0

    for k in latest:
        try:
            l = float(latest.get(k, 0))
            p = float(previous.get(k, 0))

            total += 1

            if l < p:
                improvement += 1
            elif l > p:
                deterioration += 1

        except:
            continue

    # تحديد الحالة
    if improvement > deterioration:
        status = "improved"
    elif deterioration > improvement:
        status = "worse"
    else:
        status = "stable"

    rec = {"diet": [], "exercise": [], "status": status}

    

    return rec 

@app.route("/api/compare-reports", methods=["POST"])
def compare_reports():

    try:
        data = request.json
        name = data.get("name", "").strip()

        with open("reports.json", "r", encoding="utf-8") as f:
            reports = json.load(f)

        user_reports = [r for r in reports if r.get("name") == name]

        if len(user_reports) < 2:
            return jsonify({"error": "لا يوجد تقريرين للمقارنة"})

        previous_raw = user_reports[-2].get("manualLabs", {})
        latest_raw = user_reports[-1].get("manualLabs", {})

        # =========================
        # تنظيف البيانات
        # =========================
        def clean(d):
            return {
                k: float(v)
                for k, v in d.items()
                if isinstance(v, (int, float)) and v != 0
            }

        previous = clean(previous_raw)
        latest = clean(latest_raw)

        # =========================
        # Reference Ranges (مهم جداً)
        # =========================
        RANGES = {
            "hb": (12, 16),
            "rbc": (4, 6),
            "wbc": (4000, 11000),
            "platelets": (150000, 450000),
            "glucose": (70, 100),
            "cholesterol": (0, 200),
            "ldl": (0, 130),
            "hdl": (40, 100),
            "creatinine": (0.6, 1.3),
            "urea": (15, 45)
        }

        # =========================
        # حساب Score واقعي
        # =========================
        def score_labs(labs):
            if not labs:
                return 50

            scores = []

            for k, v in labs.items():
                if k in RANGES:
                    low, high = RANGES[k]
                    v = float(v)

                    if low <= v <= high:
                        score = 100
                    else:
                        # العقوبة حسب البعد عن الطبيعي
                        dist = min(abs(v - low), abs(v - high))
                        score = max(0, 100 - (dist / high * 100))

                    scores.append(score)

            if not scores:
                return 50

            return round(sum(scores) / len(scores), 2)

        # =========================
        # النتائج
        # =========================
        previous_percent = score_labs(previous)
        current_percent = score_labs(latest)

        # اتجاه الحالة (لـ AI report)
        trend = "improved" if current_percent > previous_percent else "worsened" if current_percent < previous_percent else "stable"

        # =========================
        # AI + Recommendations
        # =========================
        ai_report = generate_ai_comparison_report(latest, previous)
        recommendations = generate_recommendations(latest, previous)

        # =========================
        # Curve واقعي
        # =========================
        curve = {
            "previous": previous_percent,
            "current": current_percent,
            "trend": trend
        }

        return jsonify({
            "latest": latest,
            "previous": previous,
            "ai_comparison": ai_report,
            "recommendations": recommendations,
            "curve": curve
        })

    except Exception as e:
        print("COMPARE ERROR:", e)
        return jsonify({"error": str(e)}), 500
    

@app.route("/api/fitness-ai", methods=["POST"])
def fitness_ai():

    try:
        from datetime import datetime
        import json
        import os

        data = request.json or {}

        name = data.get("name", "")
        age = data.get("age", 0)
        weight = data.get("weight", 0)
        height = data.get("height", 0)
        bmi = data.get("bmi", 0)
        week = data.get("week", {})

        # =========================
        # 📁 مسار ثابت 100%
        # =========================
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(BASE_DIR, "sport.json")

        print("📁 PATH:", file_path)

        # =========================
        # 📁 إنشاء الملف لو مش موجود
        # =========================
        if not os.path.exists(file_path):
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("[]")
            print("🆕 created sport.json")

        # =========================
        # 📁 قراءة آمنة جدًا
        # =========================
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()

                if not content:
                    reports = []
                else:
                    reports = json.loads(content)

        except Exception as e:
            print("❌ READ ERROR:", e)
            reports = []

        print("📊 reports count:", len(reports))

        # =========================
        # 👤 فلترة المستخدم
        # =========================
        user_reports = [r for r in reports if r.get("name") == name]

        last_report = user_reports[-1]["content"] if len(user_reports) >= 1 else "لا يوجد"
        previous_report = user_reports[-2]["content"] if len(user_reports) >= 2 else "لا يوجد"

        # =========================
        # 📁 قراءة التحاليل
        # =========================
        try:
            lab_path = os.path.join(BASE_DIR, "reports.json")
            with open(lab_path, "r", encoding="utf-8") as f:
                lab_reports = json.load(f)
        except:
            lab_reports = []

        user_lab_reports = [r for r in lab_reports if r.get("name") == name]
        last_lab_report = user_lab_reports[-1]["content"] if user_lab_reports else "لا يوجد"

        # =========================
        # 🤖 AI
        # =========================
        prompt = f"""
حلل المستخدم بناءً على:
العمر + الطول + الوزن + BMI + التحاليل 

حدد:
الحالة  + الخطة الرياضية + النظام الغذائي

الاسم: {name}
العمر: {age}
الطول: {height}
الوزن: {weight}
BMI: {bmi}

آخر تقرير: {last_report}
السابق: {previous_report}
تحاليل: {last_lab_report}
"""

        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "مدرب رياضي ذكي"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        ai_report = response.choices[0].message.content or "لم يتم التوليد"

        # =========================
        # 💾 حفظ مضمون 100%
        # =========================
        new_report = {
            "name": name,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "bmi": bmi,
            "content": ai_report
        }

        reports.append(new_report)

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(reports, f, ensure_ascii=False, indent=2)

            print("✅ SAVED OK")

        except Exception as e:
            print("❌ SAVE ERROR:", e)

        return jsonify({"report": ai_report})

    except Exception as e:
        print("❌ GLOBAL ERROR:", e)
        return jsonify({"error": str(e)}), 500

@app.route("/api/extract-workouts", methods=["POST"])
def extract_workouts():
    try:
        data = request.get_json(silent=True) or {}
        report = data.get("report", "").strip()

        if not report:
            return jsonify({"workouts": []})

        prompt = f"""
Extract only workout names from the report.

Rules:
- English only
- One exercise per line
- No bullets, no numbers, no explanation

Report:
{report}
"""

        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        text = response.choices[0].message.content.strip()

        workouts = [
            w.strip("-• \t")
            for w in text.split("\n")
            if w.strip()
        ]

        return jsonify({
            "workouts": workouts
        })

    except Exception as e:
        print("extract-workouts error:", e)

        return jsonify({
            "workouts": [],
            "error": str(e)
        }), 500


# =========================
# 🔥 FIXED YouTube API
# =========================
@app.route("/api/youtube-video", methods=["POST"])
def youtube_video():
    try:
        data = request.get_json(silent=True) or {}
        query = data.get("query", "").strip()

        if not query:
            return jsonify({"video": None})

        url = "https://www.googleapis.com/youtube/v3/search"

        # 🔥 أهم تعديل: تنظيف اسم التمرين + تحسين البحث
        clean_query = query.replace("_", " ").replace("-", " ")

        search_query = f"{clean_query} exercise tutorial proper form"

        params = {
            "part": "snippet",
            "q": search_query,
            "type": "video",
            "maxResults": 1,
            "videoEmbeddable": "true",
            "safeSearch": "strict",
            "relevanceLanguage": "en",
            "key": YOUTUBE_API_KEY
        }

        res = requests.get(url, params=params)
        data = res.json()

        print("🔥 SEARCH:", search_query)
        print("🔥 RESPONSE:", data)

        if "error" in data:
            return jsonify({"video": None, "debug": data})

        items = data.get("items", [])

        if not items:
            return jsonify({"video": None, "debug": "no results"})

        video_id = items[0]["id"]["videoId"]

        return jsonify({
            "video": f"https://www.youtube.com/embed/{video_id}"
        })

    except Exception as e:
        return jsonify({
            "video": None,
            "error": str(e)
        })
 
@app.route("/api/diet-ai", methods=["POST"])
def diet_ai():

    try:
        import random

        data = request.json or {}
        name = data.get("name", "").strip()

        # ===== قراءة التقارير =====
        try:
            with open("reports.json", "r", encoding="utf-8") as f:
                reports = json.load(f)
        except:
            reports = []

        user_reports = [r for r in reports if r.get("name") == name]

        last_medical = (
            user_reports[-1]["content"]
            if user_reports
            else "لا يوجد تقرير طبي"
        )

        # ===== fitness report =====
        fitness_report = data.get(
            "fitness_report",
            "لا يوجد تقرير لياقة"
        )

        # ===== رقم عشوائي لمنع التكرار =====
        request_id = random.randint(100000, 999999)

        # ===== Prompt =====
        prompt = f"""
Request ID: {request_id}

أنت دكتور تغذية متخصص.

📊 التقرير الطبي:
{last_medical}

🏋️ تقرير اللياقة:
{fitness_report}

إذا لم تلتزم بالشكل التالي يعتبر الرد خاطئاً.

ابدأ مباشرة بـ Day 1:
ولا تكتب أي مقدمة أو شرح أو خاتمة.

أنشئ نظاماً غذائياً مختلفاً في كل طلب.

ممنوع:
- تكرار نفس الوجبة داخل الأسبوع.
- تكرار نفس الخطة السابقة.
- الاعتماد المتكرر على الشوفان أو الدجاج أو الأرز.

قم بالتنويع بين:
- الأسماك
- اللحوم
- الدجاج
- البقوليات
- الخضروات
- الفواكه

الشكل الإجباري:

Day 1:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 2:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 3:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 4:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 5:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 6:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

Day 7:
فطار: اسم عربي (English Name)
غداء: اسم عربي (English Name)
عشاء: اسم عربي (English Name)

🚫 الممنوع:
- ...

✅ المسموح:
- ...

🛒 قائمة المشتريات:
- ...

مهم جداً:
- الاسم الإنجليزي داخل الأقواس إجبارياً لكل وجبة.
- لا تكتب أي نص خارج هذا الشكل.
- اربط النظام الغذائي بالتقرير الطبي.
- قلل الدهون إذا كان LDL مرتفعاً.
- قلل السكريات إذا كان Glucose مرتفعاً.
"""

        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "أنت خبير تغذية محترف وتلتزم بالتنسيق المطلوب حرفياً."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.8
        )

        ai_text = response.choices[0].message.content.strip()

        # ===== تحقق من التنسيق =====
        if "Day 1" not in ai_text:
            raise Exception("AI returned invalid format")

        return jsonify({
            "diet": ai_text
        })

    except Exception as e:
        print("DIET ERROR:", e)

        return jsonify({
            "error": str(e),
            "diet": "❌ حدث خطأ في توليد النظام الغذائي"
        }), 500
    
@app.route("/api/sport-progress", methods=["POST"])
def sport_progress():
    try:
        import json
        import os

        data = request.json or {}
        name = data.get("name", "")

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(BASE_DIR, "sport.json")

        if not os.path.exists(file_path):
            return jsonify({"weekly": [0,0,0,0,0,0,0]})

        with open(file_path, "r", encoding="utf-8") as f:
            reports = json.load(f)

        user_reports = [r for r in reports if r.get("name") == name]

        days = ["Saturday","Sunday","Monday","Tuesday","Wednesday","Thursday","Friday"]

        result = []

        for day in days:
            day_reports = [
                r for r in user_reports
                if r.get("day") == day
            ]

            total = len(day_reports)
            done = len([r for r in day_reports if r.get("done") == True])

            percent = (done / total * 100) if total > 0 else 0
            result.append(percent)

        return jsonify({"weekly": result})

    except Exception as e:
        return jsonify({"error": str(e), "weekly": [0]*7})    
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=4000)