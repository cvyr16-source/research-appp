from flask import Flask, render_template, request, send_file
import wikipediaapi
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display
from io import BytesIO

app = Flask(__name__)

# 🔤 مسار الخط (عدّله إذا يختلف عندك)
pdfmetrics.registerFont(
    TTFont('Arabic', r'C:\Users\TechnoSoft\Desktop\research_app\Amiri-Regular.ttf')
)

# ✔️ إصلاح العربية + RTL
def fix(text):
    return get_display(arabic_reshaper.reshape(text))


# 🧠 جلب محتوى طويل ومفصل من ويكيبيديا
def get_content(title):
    wiki = wikipediaapi.Wikipedia(
        language='ar',
        user_agent='student-research-app/3.0'
    )

    page = wiki.page(title)

    if not page.exists():
        return "لم يتم العثور على المقال المطلوب في ويكيبيديا."

    base = page.text

    # تقسيم علمي للمحتوى بدلاً من نص واحد
    sections = [
        "تعريف الموضوع:\n" + base[:1800],
        "\nخلفية تاريخية:\n" + base[1800:3500],
        "\nأهم الجوانب والعناصر:\n" + base[3500:5200],
        "\nالفوائد والتطبيقات:\n" + base[5200:7000],
        "\nالتحديات والسلبيات:\n" + base[7000:9000],
        "\nأمثلة واقعية:\n" + base[9000:11000],
        "\nخاتمة عامة:\n" + base[11000:13000],
    ]

    text = "\n\n".join(sections)

    # ضمان 5 صفحات حقيقية على الأقل
    while len(text) < 22000:
        text += "\n\n" + base

    return text[:26000]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/build", methods=["POST"])
def build():
    # 💡 كل الحقول اختيارية ماعدا عنوان البحث
    uni = request.form.get("uni")
    college = request.form.get("college")
    dept = request.form.get("dept")
    title = request.form.get("title")
    student = request.form.get("student")
    teacher = request.form.get("teacher")
    year = request.form.get("year")

    content = get_content(title)

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)

    # 🟢 ———— الغلاف الاحترافي ————
    c.setFont("Arabic", 22)
    if uni:
        c.drawRightString(420, 820, fix(uni))

    c.setFont("Arabic", 18)
    if college:
        c.drawRightString(420, 780, fix(college))
    if dept:
        c.drawRightString(420, 750, fix(dept))

    c.setFont("Arabic", 18)
    c.drawRightString(420, 700, fix("بحث جامعي"))

    c.drawRightString(420, 660, fix("عنوان البحث: " + title))

    if student:
        c.drawRightString(420, 620, fix("اسم الطالب: " + student))
    if teacher:
        c.drawRightString(420, 590, fix("الأستاذ المشرف: " + teacher))
    if year:
        c.drawRightString(420, 560, fix("السنة الدراسية: " + year))

    c.showPage()

    # 🟢 ———— فهرس محتويات ————
    c.setFont("Arabic", 18)
    c.drawRightString(420, 820, fix("فهرس المحتويات"))

    c.setFont("Arabic", 14)
    c.drawRightString(420, 780, fix("• المقدمة"))
    c.drawRightString(420, 750, fix("• موضوع البحث"))
    c.drawRightString(420, 720, fix("• الخاتمة"))

    c.showPage()

    # 🟢 ———— موضوع البحث كامل RTL ————
    c.setFont("Arabic", 14)
    y = 820

    for paragraph in content.split("\n"):
        if y < 60:
            c.showPage()
            y = 820
            c.setFont("Arabic", 14)

        c.drawRightString(550, y, fix(paragraph))
        y -= 18

    # 🟢 ———— خاتمة ————
    c.showPage()
    c.setFont("Arabic", 16)
    c.drawRightString(420, 820, fix("الخاتمة"))

    final_text = """
في خاتمة هذا البحث يتضح أن الموضوع المدروس ذو أهمية كبيرة
ويؤثر على مجالات متعددة في حياة الإنسان والمجتمع،
كما يمثل مجالاً واسعاً للبحث العلمي المستقبلي
ويستحق المزيد من الدراسة والتعمق.
"""

    y = 760
    for line in final_text.split("\n"):
        c.drawRightString(550, y, fix(line))
        y -= 22

    c.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="research.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
