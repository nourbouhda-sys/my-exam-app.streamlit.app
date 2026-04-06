from ortools.sat.python import cp_model

def create_exam_schedule():
    model = cp_model.CpModel()

    # 1. المعطيات الأساسية
    modules = ["Module_S1_Math", "Module_S3_Algo", "Module_S5_Database"]
    slots = range(1, 11)  # 10 فترات زمنية متاحة (مثلاً 5 أيام، فترتان يومياً)
    
    # 2. إنشاء المتغيرات: كل مادة تأخذ رقم فترة زمنية
    exam_vars = {}
    for m in modules:
        exam_vars[m] = model.NewIntVar(slots[0], slots[-1], m)

    # 3. إضافة القيود (Constraints)
    # القيد الأساسي: التقابل بين S1 و S3 و S5
    # إذا كان هناك طلبة مسجلون في المادتين معاً، يجب أن يكون الوقت مختلفاً
    model.Add(exam_vars["Module_S1_Math"] != exam_vars["Module_S3_Algo"])
    model.Add(exam_vars["Module_S3_Algo"] != exam_vars["Module_S5_Database"])
    model.Add(exam_vars["Module_S1_Math"] != exam_vars["Module_S5_Database"])

    # 4. البحث عن حل
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        for m in modules:
            print(f"المادة {m} تمت برمجتها في الفترة: {solver.Value(exam_vars[m])}")
    else:
        print("لا يوجد حل يحقق جميع القيود!")

create_exam_schedule()
import pandas as pd

def get_conflicts(excel_path):
    # 1. قراءة البيانات (توقع وجود أعمدة: student_id, module_name)
    df = pd.read_excel(excel_path)
    
    # 2. تجميع الوحدات لكل طالب (الحالة البيداغوجية)
    # هذا السطر ينشئ قائمة بكل المواد التي يدرسها كل طالب على حدة
    student_modules = df.groupby('student_id')['module_name'].apply(list)
    
    conflicts = set()
    
    # 3. بناء علاقات التضارب
    for modules in student_modules:
        if len(modules) > 1:
            # أي مادتين عند نفس الطالب = تضارب
            for i in range(len(modules)):
                for j in range(i + 1, len(modules)):
                    # ترتيب الأسماء أبجدياً لتجنب التكرار (A,B هي نفسها B,A)
                    pair = tuple(sorted([modules[i], modules[j]]))
                    conflicts.add(pair)
    
    return list(conflicts)

# مثال للاستخدام:
# conflict_list = get_conflicts('students_data.xlsx')
def solve_with_real_data(modules_list, conflict_list, num_slots):
    model = cp_model.CpModel()
    
    # تعريف المتغيرات (كل مادة والفترة الزمنية الخاصة بها)
    exam_vars = {m: model.NewIntVar(1, num_slots, m) for m in modules_list}
    
    # إضافة قيود التضارب المستخرجة من ملف Excel تلقائياً
    for m1, m2 in conflict_list:
        if m1 in exam_vars and m2 in exam_vars:
            model.Add(exam_vars[m1] != exam_vars[m2])
            
    # إضافة قيود الطاقة الاستيعابية (تبسيط)
    # يمكننا إضافة شرط أن مجموع طلبة المواد في نفس الـ Slot لا يتجاوز سعة الكلية
    
    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    
    # (هنا يتم استخراج النتائج كما في المثال السابق)
# تعريف القاعات والمدرجات
spaces = []
for i in range(1, 31):
    spaces.append({"name": f"Room {i}", "capacity": 90, "type": "Room"})

for i in range(1, 5):
    spaces.append({"name": f"Amphi {i}", "capacity": 200, "type": "Amphi"})

# ترتيب الفضاءات من الأكبر سعة إلى الأصغر لضمان العقلنة
spaces = sorted(spaces, key=lambda x: x['capacity'], reverse=True)
def distribute_students(num_students, available_spaces):
    distribution = []
    remaining = num_students
    
    for space in available_spaces:
        if remaining <= 0:
            break
        
        # تحديد عدد الطلبة في هذه القاعة
        allocated = min(remaining, space['capacity'])
        distribution.append({
            "space_name": space['name'],
            "students_count": allocated,
            "remaining_capacity": space['capacity'] - allocated
        })
        remaining -= allocated
        
    return distribution, remaining

# تجربة لمادة بها 550 طالب
result, leftover = distribute_students(550, spaces)
import streamlit as st
import pandas as pd

# عناوين الواجهة
st.title("نظام تدبير جدولة الامتحانات الجامعية 🎓")
st.sidebar.header("إعدادات الكلية المتاحة")

# 1. إدخال بيانات الفضاءات
st.sidebar.subheader("الفضاءات")
num_rooms = st.sidebar.number_input("عدد القاعات", value=30)
room_capacity = st.sidebar.number_input("سعة القاعة", value=90)
num_amphis = st.sidebar.number_input("عدد المدرجات", value=4)
amphi_capacity = st.sidebar.number_input("سعة المدرج", value=200)

# 2. إدخال الموارد البشرية
st.sidebar.subheader("الموارد البشرية")
total_professors = st.sidebar.number_input("عدد الأساتذة المتوفرين", value=100)

# 3. رفع البيانات
st.subheader("تحميل المعطيات البيداغوجية")
uploaded_file = st.file_uploader("ارفع ملف Excel (الطلبة والوحدات)", type=["xlsx"])
if uploaded_file:
    df = pd.read_excel(uploaded_file)
    st.success("تم رفع بيانات الطلبة بنجاح!")
    
    if st.button("توليد جدول الامتحانات"):
        # هنا يتم استدعاء الخوارزميات السابقة:
        # 1. استخراج التضاربات من ملف Excel
        # 2. تشغيل الـ Solver لتحديد الفترات الزمنية
        # 3. توزيع الطلبة على القاعات والمدرجات (عقلنة التوزيع)
        
        st.info("جاري معالجة البيانات وتوزيع القاعات...")
        
        # مثال لعرض النتيجة
        # st.write(output_schedule)
import streamlit as st
import pandas as pd
import math
from ortools.sat.python import cp_model

# --- إعدادات الصفحة ---
st.set_page_config(page_title="نظام جدولة الامتحانات الذكي", layout="wide")

# --- دالة استخراج التضاربات (Logic) ---
def get_conflicts(df):
    # تجميع الوحدات لكل طالب بناءً على حالته البيداغوجية
    student_groups = df.groupby('student_id')['module_name'].apply(list)
    conflicts = set()
    for modules in student_groups:
        for i in range(len(modules)):
            for j in range(i + 1, len(modules)):
                pair = tuple(sorted([modules[i], modules[j]]))
                conflicts.add(pair)
    return conflicts

# --- واجهة المستخدم (UI) ---
st.title("🎓 نظام تدبير وعقلنة جدولة الامتحانات")

with st.sidebar:
    st.header("⚙️ إعدادات الكلية")
    num_rooms = st.number_input("عدد القاعات (90 مقعد)", value=30)
    num_amphis = st.number_input("عدد المدرجات (200 مقعد)", value=4)
    total_profs = st.number_input("عدد الأساتذة المتاحين", value=100)
    
    st.divider()
    
    days = st.slider("عدد أيام الامتحانات", 1, 15, 6)
    slots_per_day = st.slider("فترات زمنية في اليوم", 1, 4, 2)
    total_slots = days * slots_per_day

# --- رفع الملفات ---
uploaded_file = st.file_uploader("ارفع ملف Excel يحتوي على (student_id, module_name)", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    modules_list = df['module_name'].unique().tolist()
    module_counts = df['module_name'].value_counts().to_dict()
    
    st.success(f"تم تحميل {len(modules_list)} وحدة دراسية لـ {len(df['student_id'].unique())} طالب.")

    if st.button("🚀 توليد الجدول وعقلنة التوزيع"):
        # 1. حساب التضاربات
        with st.spinner("جاري تحليل التضاربات البيداغوجية..."):
            conflicts = get_conflicts(df)

        # 2. بناء المحرك (Constraint Solver)
        model = cp_model.CpModel()
        exam_vars = {m: model.NewIntVar(1, total_slots, m) for m in modules_list}

        # إضافة قيود التضارب
        for m1, m2 in conflicts:
            if m1 in exam_vars and m2 in exam_vars:
                model.Add(exam_vars[m1] != exam_vars[m2])

        # 3. حل المشكلة
        solver = cp_model.CpSolver()
        status = solver.Solve(model)

        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            st.header("📅 الجدول الزمني المقترح")
            
            results = []
            for m in modules_list:
                slot = solver.Value(exam_vars[m])
                count = module_counts[m]
                
                # منطق عقلنة التوزيع (Bin Packing)
                needed_amphis = 0
                needed_rooms = 0
                temp_count = count
                
                # استخدام المدرجات أولاً للمواد الكبيرة
                while temp_count > 90 and needed_amphis < num_amphis:
                    needed_amphis += 1
                    temp_count -= 200
                
                # استخدام القاعات لما تبقى
                if temp_count > 0:
                    needed_rooms = math.ceil(max(temp_count, 0) / 90)
                
                profs_needed = (needed_amphis * 4) + (needed_rooms * 2)
                
                results.append({
                    "الوحدة": m,
                    "الفترة الزمنية": slot,
                    "عدد الطلبة": count,
                    "المدرجات": needed_amphis,
                    "القاعات": needed_rooms,
                    "الأساتذة المطلوبين": profs_needed
                })
            
            res_df = pd.DataFrame(results).sort_values(by="الفترة الزمنية")
            st.dataframe(res_df, use_container_width=True)
            
            # ملخص الموارد
            st.divider()
            st.subheader("📊 تحليل استهلاك الموارد")
            col1, col2 = st.columns(2)
            with col1:
                max_profs = res_df.groupby("الفترة الزمنية")["الأساتذة المطلوبين"].sum().max()
                st.metric("أقصى عدد أساتذة مطلوب في فترة واحدة", f"{max_profs} / {total_profs}")
                if max_profs > total_profs:
                    st.error("⚠️ تنبيه: عدد الأساتذة غير كافٍ في بعض الفترات!")
            
            with col2:
                st.info("تمت العقلنة بناءً على ملء المدرجات أولاً ثم القاعات لتقليل عدد المراقبين.")
        else:
            st.error("مستحيل إيجاد حل! حاول زيادة عدد أيام الامتحانات أو تقليل التضاربات.")
