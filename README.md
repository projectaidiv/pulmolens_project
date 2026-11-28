---
title: PulmoLens
emoji: 🫁
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.46.1
python_version: "3.11"
app_file: app.py
pinned: false
---

# 🫁 PulmoLens | قراءة مبدئية لأشعة الصدر

موقع يستقبل **أشعة سينية للصدر** ويعرض: **التهاب رئوي مرجّح / سليم مرجّح / غير مؤكد (راجع الطبيب)** مع نسبة الاحتمال على مقياس، **خريطة حرارية** للمناطق المشتبه بها، و**تقرير قابل للطباعة**. عربي + English.

> ⚠️ مشروع تعليمي فقط. النتيجة ليست تشخيصًا طبيًا، والقرار النهائي للطبيب.

## 📁 المحتويات

| الملف | وظيفته |
|---|---|
| `app.py` | الموقع (Streamlit) |
| `texts.py` | كل النصوص عربي/إنجليزي |
| `engine.py` | تحميل الموديل + التحليل + الخريطة الحرارية |
| `validate.py` / `imaging.py` | فحص الصورة وتجهيزها |
| `report.py` | التقرير القابل للطباعة |
| `ui.py` / `assets/` | الشكل والشعار |
| `config.py` / `medical.py` | الإعدادات والمعلومات الطبية |
| `training/train_pulmolens_colab.ipynb` | تدريب الموديل على Colab |
| `report/report_template_ar.html` | قالب التقرير العربي (النوتبوك بيملاه بأرقامك) |
| `model/` | هنا بتحط الموديل بعد التدريب |

## 🚀 الخطوات

### 1) التدريب على Google Colab (مجاني)
1. ادخل https://colab.research.google.com وارفع `training/train_pulmolens_colab.ipynb`.
2. **Runtime ← Change runtime type ← T4 GPU ← Save**، ثم **Runtime ← Run all**.
3. لو طلب Kaggle: اعمل حساب مجاني ← **Settings ← API ← Create New Token** وحط الـ username والـ key.
4. بعد 15–25 دقيقة هينزل `pulmolens_results.zip`. فك الضغط:
   - `pneumonia_model.keras` + `model_config.json` ← انسخهم داخل فولدر **`model/`**.
   - `requirements.txt` ← **انسخه فوق القديم** (بيثبّت نفس إصدار TensorFlow اللي دربت به، وده بيمنع أشهر مشكلة).
   - `report_ar.html` ← **تقرير الدكتور بأرقامك الحقيقية** (افتحه في المتصفح ← Ctrl+P ← Save as PDF).
   - `confusion_matrix.png` و`training_curves.png` ← للتقرير.

> حدّا القرار (التهاب / سليم) بيتحسبوا تلقائيًا من بيانات التحقق ومتخزنين في `model_config.json`، فمش محتاج تعدّل أي رقم يدويًا.

### 2) (اختياري) تجربة على جهازك
```bash
pip install -r requirements.txt
streamlit run app.py
```
(Python 3.10 – 3.12)

### 3) الرفع على Hugging Face Spaces (مجاني)
1. حساب على https://huggingface.co ← **New ← Space** ← **SDK: Streamlit**، **CPU basic (Free)**، **Public**.
2. **Files ← Add file ← Upload files** وارفع **كل محتويات** المشروع (بما فيها `model/` و`.streamlit/` و`README.md`) ← **Commit**.
   - ملف الموديل أكبر من 10MB: بيترفع تلقائيًا بنظام LFS.
3. استنى لحد ما الحالة تبقى **Running**. (الاستضافة المجانية بتنام لو محدش استخدمها، وبتصحى في دقيقة.)

## 🛠️ مشاكل شائعة

| المشكلة | الحل |
|---|---|
| "ملف الموديل غير موجود" | تأكد إن `pneumonia_model.keras` و`model_config.json` جوه `model/` |
| "ملف الموديل غير مكتمل" | الملف اترفع ناقص، أعد رفعه كامل |
| "تعذّر تحميل الموديل" | انسخ `requirements.txt` اللي طلع من Colab فوق القديم وأعد الرفع |
| رفع الصور بيفشل على Hugging Face | تأكد إن `.streamlit/config.toml` اترفع |
| الموقع بيرفض صورة | لازم تكون أشعة سينية رمادية وواضحة وكاملة (مش صورة ملونة أو لقطة شاشة) |
| الخريطة الحرارية مش ظاهرة | بتظهر في «التهاب مرجّح» و«غير مؤكد» فقط، ومش بتظهر في «سليم» |
| Colab وقف قبل ما يخلص | Run all تاني (أو قلل `epochs` في خليتي التدريب) |

## ⚠️ حدود المشروع
فئتان فقط (التهاب / سليم)، مش بتفرّق بكتيري/فيروسي ولا بتكشف أمراض الصدر التانية. الأداء متقاس على داتا واحدة من Kaggle. مش بديل عن الطبيب.
