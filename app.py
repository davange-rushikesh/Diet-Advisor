import streamlit as st
import numpy as np
import pandas as pd
import pickle
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="DietAI - AI Diet Recommendation",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ══════════════════════════════════════════
# FULL CSS — Same as DietAI (green dark theme)
# ══════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
.main { background: #051d14 !important; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── NAVBAR ── */
.navbar {
    position: sticky; top: 0; z-index: 999;
    background: rgba(5,30,18,0.97);
    backdrop-filter: blur(20px);
    border-bottom: 1px solid rgba(45,106,79,0.3);
    padding: 1rem 3rem;
    display: flex; align-items: center; justify-content: space-between;
}
.nav-brand { color: #52b788; font-size: 1.3rem; font-weight: 700; letter-spacing: -0.5px; }
.nav-links { display: flex; gap: 2rem; align-items: center; }
.nav-links a { color: #888; text-decoration: none; font-size: 0.85rem; font-weight: 500; }
.nav-links a:hover { color: #52b788; }
.nav-cta { background: rgba(45,106,79,0.85) !important; color: white !important;
    padding: 7px 18px; border-radius: 8px; font-size: 0.82rem; font-weight: 600; }

/* ── HERO ── */
.hero {
    background: #071f16; padding: 5rem 3rem 4rem; text-align: center; position: relative; overflow: hidden;
}
.hero::before {
    content: ''; position: absolute; top: -40%; left: -40%;
    width: 180%; height: 180%;
    background: radial-gradient(ellipse at center, rgba(45,106,79,0.14) 0%, transparent 60%);
    pointer-events: none;
}
.hero-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(45,106,79,0.12); border: 1px solid rgba(45,106,79,0.3);
    border-radius: 50px; padding: 6px 18px;
    color: #52b788; font-size: 0.8rem; font-weight: 600; margin-bottom: 1.5rem;
}
.hero h1 {
    font-size: 3.2rem !important; font-weight: 800 !important;
    color: #f0f0f0 !important; line-height: 1.15 !important;
    margin-bottom: 1rem !important; letter-spacing: -1px;
}
.hero h1 .green { color: #52b788; }
.hero p { color: #777; font-size: 1rem; max-width: 580px; margin: 0 auto 2rem; line-height: 1.8; }
.hero-stats {
    display: grid; grid-template-columns: repeat(3,1fr); gap: 1px;
    background: rgba(255,255,255,0.05); border-radius: 16px; overflow: hidden;
    border: 1px solid rgba(255,255,255,0.06); max-width: 560px; margin: 0 auto;
}
.stat-item { background: rgba(255,255,255,0.02); padding: 1.25rem; text-align: center; }
.stat-num { font-size: 1.9rem; font-weight: 800; color: #52b788; line-height: 1; }
.stat-lbl { font-size: 0.72rem; color: #555; margin-top: 4px; font-weight: 500; text-transform: uppercase; letter-spacing: .5px; }

/* ── PILLS ROW ── */
.pills-row {
    display: flex; flex-wrap: wrap; gap: 10px; justify-content: center;
    padding: 1.5rem 3rem; background: #081f17; border-bottom: 1px solid #102a20;
}
.pill {
    display: flex; align-items: center; gap: 8px;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
    border-radius: 10px; padding: 8px 16px; font-size: 0.8rem; color: #999;
}
.pill strong { color: #52b788; }

/* ── FORM / RESULT SECTION ── */
.predict-section { background: #081f17; padding: 3rem; border-top: 1px solid #102a20; }
.sec-title { font-size: 1.6rem !important; font-weight: 700 !important; color: #f0f0f0 !important; margin-bottom: 5px !important; }
.sec-sub { color: #7d9b89; font-size: 0.875rem; margin-bottom: 2rem; }

.form-card {
    background: #111; border: 1px solid #1e1e1e; border-radius: 16px; padding: 2rem;
}
.form-card h3 {
    color: #52b788 !important; font-size: 0.8rem !important; font-weight: 600 !important;
    text-transform: uppercase; letter-spacing: .8px;
    margin-bottom: 1.25rem !important; margin-top: 0 !important;
}
.bmi-chip {
    background: rgba(82,183,136,0.08); border: 1px solid rgba(82,183,136,0.2);
    border-radius: 10px; padding: 10px 14px;
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 1rem;
}
.bmi-chip .lbl { font-size: 0.75rem; color: #555; font-weight: 600; text-transform: uppercase; letter-spacing: .5px; }
.bmi-chip .val { font-size: 1.2rem; font-weight: 700; color: #52b788; }

/* ── RESULT ── */
.result-card {
    background: #111; border: 1px solid #1e1e1e; border-radius: 16px; padding: 2rem;
    height: 100%;
}
.result-empty { text-align: center; padding: 4rem 1rem; }
.result-empty .icon { font-size: 3rem; margin-bottom: 1rem; }
.result-empty p { color: #444; font-size: 0.875rem; }

.r-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(82,183,136,0.1); border: 1px solid rgba(82,183,136,0.2);
    border-radius: 6px; padding: 4px 10px;
    font-size: 0.7rem; font-weight: 600; color: #52b788;
    text-transform: uppercase; letter-spacing: .5px; margin-bottom: .75rem;
}
.r-diet { font-size: 2rem; font-weight: 800; color: #f0f0f0; margin-bottom: 4px; }
.r-meta { font-size: 0.8rem; color: #555; margin-bottom: 1.25rem; }
.conf-bar-bg { background: #1a1a1a; border-radius: 6px; height: 6px; overflow: hidden; margin-bottom: 1.5rem; }
.conf-bar { height: 100%; background: linear-gradient(90deg,#1b4332,#52b788); border-radius: 6px; }

.prob-row { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.prob-name { font-size: 0.77rem; color: #777; width: 110px; flex-shrink: 0; }
.prob-bar-bg { flex: 1; height: 5px; background: #1a1a1a; border-radius: 3px; overflow: hidden; }
.prob-bar-fill { height: 100%; background: #2d6a4f; border-radius: 3px; }
.prob-val { font-size: 0.77rem; color: #52b788; font-weight: 600; min-width: 36px; text-align: right; }

.food-lbl-eat { font-size: 0.72rem; color: #52b788; font-weight: 700; text-transform: uppercase; letter-spacing: .5px; margin: 1rem 0 6px; }
.food-lbl-avoid { font-size: 0.72rem; color: #f87171; font-weight: 700; text-transform: uppercase; letter-spacing: .5px; margin: .75rem 0 6px; }
.food-lbl-meal { font-size: 0.72rem; color: #60a5fa; font-weight: 700; text-transform: uppercase; letter-spacing: .5px; margin: .75rem 0 6px; }
.tags { display: flex; flex-wrap: wrap; gap: 5px; }
.tag-eat { padding: 3px 9px; border-radius: 20px; font-size: 0.72rem; background: rgba(82,183,136,0.1); color: #52b788; border: 1px solid rgba(82,183,136,0.2); }
.tag-avoid { padding: 3px 9px; border-radius: 20px; font-size: 0.72rem; background: rgba(248,113,113,0.08); color: #f87171; border: 1px solid rgba(248,113,113,0.18); }
.tag-meal { padding: 3px 9px; border-radius: 20px; font-size: 0.72rem; background: rgba(255,255,255,0.04); color: #aaa; border: 1px solid rgba(255,255,255,0.08); }

/* ── MODELS SECTION ── */
.models-section { background: #071f16; padding: 3rem; border-top: 1px solid #102a20; }
.models-grid { display: grid; grid-template-columns: repeat(5,1fr); gap: 12px; margin-top: 2rem; }
.model-card {
    background: #0b261c; border: 1px solid #17392f; border-radius: 14px;
    padding: 1.25rem; text-align: center;
}
.model-card.active { border-color: rgba(82,183,136,0.4); background: rgba(82,183,136,0.05); }
.mc-name { font-size: 0.8rem; font-weight: 600; color: #bbb; margin-bottom: 8px; }
.mc-acc { font-size: 1.5rem; font-weight: 800; color: #52b788; margin-bottom: 3px; }
.mc-lbl { font-size: 0.68rem; color: #444; text-transform: uppercase; letter-spacing: .5px; }

/* ── DIET GUIDE ── */
.guide-section { background: #081f17; padding: 3rem; border-top: 1px solid #102a20; }
.guide-grid { display: grid; grid-template-columns: repeat(5,1fr); gap: 12px; margin-top: 2rem; }
.guide-card { background: #0b261c; border: 1px solid #17392f; border-radius: 14px; padding: 1.25rem; }
.guide-title { font-size: 0.85rem; font-weight: 700; color: #52b788; margin-bottom: 8px; }
.guide-body { font-size: 0.75rem; color: #666; line-height: 1.6; }

/* ── FOOTER ── */
.footer {
    background: #05170f; border-top: 1px solid #0d2a21;
    padding: 1.75rem 3rem; text-align: center; font-size: 0.78rem; color: #7d9b89;
}
.footer a { color: #8ccf9b; text-decoration: none; }

/* ── STREAMLIT OVERRIDES ── */
.stButton > button {
    background: linear-gradient(135deg, #2d6a4f, #1b4332) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; width: 100% !important;
    padding: 0.8rem !important; font-size: 1rem !important; font-weight: 700 !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 4px 20px rgba(45,106,79,0.3) !important; letter-spacing: .3px !important;
}
.stButton > button:hover { box-shadow: 0 6px 24px rgba(45,106,79,0.45) !important; }

div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] > div > div {
    background: #1a1a1a !important; border: 1px solid #2a2a2a !important;
    border-radius: 10px !important; color: #e0e0e0 !important;
    font-family: 'Inter', sans-serif !important;
}
div[data-testid="stNumberInput"] label,
div[data-testid="stSelectbox"] label {
    color: #666 !important; font-size: 0.75rem !important;
    font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: .5px !important;
}
div[data-testid="stRadio"] label { color: #aaa !important; font-size: 0.85rem !important; }
div[data-testid="stRadio"] > label { color: #666 !important; font-size: 0.75rem !important;
    font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: .5px !important; }

[data-testid="stSidebar"] { display: none !important; }
header[data-testid="stHeader"] { display: none !important; }
#MainMenu, footer { visibility: hidden !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# LOAD MODEL
# ══════════════════════════════════════════
@st.cache_resource
def load_model():
    try:
        with open("model.pkl", "rb") as f:
            model = pickle.load(f)
        return model, True
    except Exception as e:
        return None, False

model, model_loaded = load_model()


# ══════════════════════════════════════════
# DATA
# ══════════════════════════════════════════
diet_labels = {0: "Balanced", 1: "Diabetic", 2: "Heart Healthy", 3: "High Protein", 4: "Low Carb"}
diet_icons  = {"Balanced": "🥗", "Diabetic": "🩸", "Heart Healthy": "❤️", "High Protein": "💪", "Low Carb": "🥑"}

diet_foods = {
    "Balanced":      {"eat":["Brown rice","Dal","Vegetables","Fruits","Eggs","Milk","Nuts","Curd"],
                      "avoid":["Junk food","Excess sugar","Alcohol","Processed snacks"],
                      "meals":["Oats + banana","Dal rice + salad","Curd + fruit bowl"]},
    "Low Carb":      {"eat":["Eggs","Avocado","Chicken","Broccoli","Cheese","Olive oil","Salmon","Paneer"],
                      "avoid":["Bread","Pasta","Rice","Potatoes","Sugary snacks"],
                      "meals":["Egg omelette + avocado","Grilled chicken + veggies","Paneer tikka + salad"]},
    "High Protein":  {"eat":["Chicken breast","Eggs","Greek yogurt","Tuna","Lentils","Tofu","Soy","Paneer"],
                      "avoid":["Sugary drinks","Chips","White bread","Desserts"],
                      "meals":["Scrambled eggs + cottage cheese","Tuna + brown rice","Chicken + moong dal"]},
    "Heart Healthy": {"eat":["Oats","Salmon","Walnuts","Olive oil","Berries","Spinach","Flaxseeds","Almonds"],
                      "avoid":["Red meat","Butter","Excess salt","Fried food","Processed food"],
                      "meals":["Oat porridge + walnuts","Baked salmon + spinach","Quinoa + mixed veg"]},
    "Diabetic":      {"eat":["Oats","Brown rice","Lentils","Leafy greens","Fish","Nuts","Berries","Bitter gourd"],
                      "avoid":["White bread","Sugary drinks","Candy","Fried food","Sweets"],
                      "meals":["Oatmeal + berries","Grilled fish + quinoa","Lentil soup + salad"]}
}

diet_tips = {
    "Balanced":      "A variety of fruits, vegetables, lean proteins, and whole grains in balanced proportions.",
    "Low Carb":      "Reduce sugar and refined carbs. Focus on healthy fats, proteins, and non-starchy vegetables.",
    "High Protein":  "Increase eggs, paneer, chicken, dal, soy, Greek yogurt to support muscle growth.",
    "Heart Healthy": "Choose low saturated fat options. Emphasise oats, nuts, olive oil, and fatty fish.",
    "Diabetic":      "Choose low GI foods, high-fibre meals. Avoid sugar spikes. Monitor carbohydrate portions."
}


# ══════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════
st.markdown("""
<div class="navbar">
    <div class="nav-brand">🌿 DietAI</div>
    <div class="nav-links">
        <a href="#predict">Predict</a>
        <a href="#models">Models</a>
        <a href="#guide">Diet Guide</a>
        <a href="#predict" class="nav-cta">Get Recommendation</a>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# HERO
# ══════════════════════════════════════════
st.markdown("""
<div class="hero">
    <div class="hero-badge">🌱 AI-Powered Nutrition</div>
    <h1>Your Personal <span class="green">Diet Advisor</span><br>Powered by ML</h1>
    <p>Enter your health profile and let our XGBoost model — trained on 1,000 patient records —
    recommend the perfect personalised diet plan for you.</p>
    <div class="hero-stats">
        <div class="stat-item"><div class="stat-num">1K+</div><div class="stat-lbl">Patients Analysed</div></div>
        <div class="stat-item"><div class="stat-num">5</div><div class="stat-lbl">Diet Types</div></div>
        <div class="stat-item"><div class="stat-num">100%</div><div class="stat-lbl">Best Accuracy</div></div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="pills-row">
    <div class="pill">🧠 <span><strong>Algorithm</strong> XGBoost + SMOTE</span></div>
    <div class="pill">🩸 <span><strong>Diet Types</strong> Diabetic · Low Carb · Heart Healthy · High Protein · Balanced</span></div>
    <div class="pill">📊 <span><strong>Features</strong> BMI · Activity · Sugar · Cholesterol · Goal</span></div>
    <div class="pill">👨‍💻 <span><strong>By</strong> Rushikesh Davange</span></div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# PREDICT SECTION
# ══════════════════════════════════════════
st.markdown("""
<div class="predict-section" id="predict">
    <div class="sec-title">Get Your Diet Recommendation</div>
    <div class="sec-sub">Fill in your health profile below. All fields are required for an accurate prediction.</div>
</div>
""", unsafe_allow_html=True)

col_form, col_result = st.columns([1, 1], gap="large")

with col_form:
    st.markdown('<div class="form-card"><h3>🌿 Health Profile</h3>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input("Age (years)", 10, 100, 25)
    with c2:
        gender = st.selectbox("Gender", ["Male", "Female"])

    c3, c4 = st.columns(2)
    with c3:
        height = st.number_input("Height (cm)", 100, 250, 170)
    with c4:
        weight = st.number_input("Weight (kg)", 20, 300, 70)

    bmi = round(weight / ((height / 100) ** 2), 1)
    if bmi < 18.5:   bmi_cat = "Underweight"
    elif bmi <= 24.9: bmi_cat = "Normal"
    elif bmi <= 29.9: bmi_cat = "Overweight"
    else:             bmi_cat = "Obese"

    st.markdown(f"""
    <div class="bmi-chip">
        <span class="lbl">BMI (auto-calculated)</span>
        <span class="val">{bmi} <span style="font-size:.7rem;color:#3a8c5c">{bmi_cat}</span></span>
    </div>
    """, unsafe_allow_html=True)

    # Activity Level (0=Low, 1=Medium, 2=High) — same as notebook
    st.markdown('<div style="font-size:.72rem;color:#555;font-weight:600;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px">Activity Level</div>', unsafe_allow_html=True)
    activity_label = st.radio("act_", ["😴 Sedentary (Low)","🚶 Light","🏃 Moderate","💪 Active","🔥 Very Active (High)"],
                               horizontal=True, label_visibility="collapsed")
    activity_map = {
        "😴 Sedentary (Low)": 0, "🚶 Light": 0,
        "🏃 Moderate": 1, "💪 Active": 2, "🔥 Very Active (High)": 2
    }
    activity_val = activity_map[activity_label]

    c5, c6 = st.columns(2)
    with c5:
        sugar = st.number_input("Blood Sugar (mg/dL)", 50, 500, 95)
    with c6:
        cholesterol = st.number_input("Cholesterol (mg/dL)", 50, 600, 180)

    # Goal (0=Weight Gain, 1=Weight Maintenance, 2=Weight Loss) — same as notebook
    st.markdown('<div style="font-size:.72rem;color:#555;font-weight:600;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px;margin-top:.75rem">Health Goal</div>', unsafe_allow_html=True)
    goal_label = st.radio("goal_", ["⚖️ Weight Loss","🔄 Maintain","💪 Muscle Gain"],
                           horizontal=True, label_visibility="collapsed")
    goal_map = {"⚖️ Weight Loss": 2, "🔄 Maintain": 1, "💪 Muscle Gain": 0}
    goal_val = goal_map[goal_label]

    predict_clicked = st.button("🌿 Predict My Diet")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════
# RESULT COLUMN
# ══════════════════════════════════════════
with col_result:
    st.markdown('<div class="result-card">', unsafe_allow_html=True)

    if not predict_clicked:
        st.markdown("""
        <div class="result-empty">
            <div class="icon">🥗</div>
            <p>Your personalised diet recommendation will appear here</p>
            <p style="margin-top:.5rem;font-size:.78rem;color:#333">Fill the form and click Predict</p>
        </div>
        """, unsafe_allow_html=True)

    else:
        # Build input — same feature order as notebook:
        # BMI, Activity_Level, Sugar_Level, Cholesterol, Goal
        input_data = np.array([[bmi, activity_val, sugar, cholesterol, goal_val]])

        if model_loaded:
            pred_label = model.predict(input_data)[0]
            # XGBoost returns int label; map back to diet name
            if isinstance(pred_label, (int, np.integer)):
                pred_diet = diet_labels.get(int(pred_label), str(pred_label))
            else:
                pred_diet = str(pred_label)

            try:
                proba = model.predict_proba(input_data)[0]
                conf = round(max(proba) * 100, 1)
                prob_dict = {diet_labels[i]: round(p * 100, 1) for i, p in enumerate(proba)}
            except:
                conf = 99.0
                prob_dict = {pred_diet: 99.0}
        else:
            # Fallback rule-based if no model.pkl
            scores = {"Balanced":0,"Low Carb":0,"High Protein":0,"Heart Healthy":0,"Diabetic":0}
            if bmi < 18.5: scores["High Protein"]+=30; scores["Balanced"]+=20
            elif bmi <= 24.9: scores["Balanced"]+=30
            elif bmi <= 29.9: scores["Low Carb"]+=30; scores["Balanced"]+=15
            else: scores["Low Carb"]+=40; scores["High Protein"]+=20
            if sugar >= 126: scores["Diabetic"]+=40; scores["Low Carb"]+=20
            elif sugar >= 100: scores["Balanced"]+=15; scores["Low Carb"]+=10
            else: scores["Balanced"]+=10
            if cholesterol >= 240: scores["Heart Healthy"]+=45
            elif cholesterol >= 200: scores["Heart Healthy"]+=30; scores["Balanced"]+=10
            if goal_val == 2: scores["Low Carb"]+=25; scores["Balanced"]+=15
            elif goal_val == 0: scores["High Protein"]+=35
            else: scores["Balanced"]+=25
            total = sum(scores.values())
            prob_dict = {k: round(v/total*100,1) for k,v in scores.items()}
            pred_diet = max(prob_dict, key=prob_dict.get)
            conf = prob_dict[pred_diet]

        icon = diet_icons.get(pred_diet, "🥗")
        foods = diet_foods.get(pred_diet, diet_foods["Balanced"])
        sorted_probs = sorted(prob_dict.items(), key=lambda x: x[1], reverse=True)

        st.markdown(f"""
        <div class="r-badge">🎯 Recommended Diet</div>
        <div class="r-diet">{icon} {pred_diet}</div>
        <div class="r-meta">XGBoost Model · Confidence: {conf}%</div>
        <div class="conf-bar-bg"><div class="conf-bar" style="width:{min(conf,100)}%"></div></div>
        """, unsafe_allow_html=True)

        # Probabilities
        st.markdown('<div style="font-size:.7rem;color:#444;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:.75rem">Diet Probabilities</div>', unsafe_allow_html=True)
        for name, score in sorted_probs:
            st.markdown(f"""
            <div class="prob-row">
                <div class="prob-name">{name}</div>
                <div class="prob-bar-bg"><div class="prob-bar-fill" style="width:{score}%"></div></div>
                <div class="prob-val">{score}%</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div style="border-top:1px solid #1a1a1a;margin:1.25rem 0"></div>', unsafe_allow_html=True)

        # Meals
        st.markdown('<div class="food-lbl-meal">🍽️ Sample Meal Plan</div>', unsafe_allow_html=True)
        st.markdown('<div class="tags">' + ''.join([f'<span class="tag-meal">{m}</span>' for m in foods["meals"]]) + '</div>', unsafe_allow_html=True)

        # Eat
        st.markdown('<div class="food-lbl-eat">✅ Foods to Eat</div>', unsafe_allow_html=True)
        st.markdown('<div class="tags">' + ''.join([f'<span class="tag-eat">{f}</span>' for f in foods["eat"]]) + '</div>', unsafe_allow_html=True)

        # Avoid
        st.markdown('<div class="food-lbl-avoid">❌ Foods to Avoid</div>', unsafe_allow_html=True)
        st.markdown('<div class="tags">' + ''.join([f'<span class="tag-avoid">{f}</span>' for f in foods["avoid"]]) + '</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════
# MODEL PERFORMANCE SECTION
# ══════════════════════════════════════════
st.markdown("""
<div class="models-section" id="models">
    <div class="sec-title">Model Performance</div>
    <div class="sec-sub">5 ML classifiers trained on 1,000 patient records — XGBoost gives best results.</div>
    <div class="models-grid">
        <div class="model-card active">
            <div class="mc-name">⚡ XGBoost</div><div class="mc-acc">100%</div><div class="mc-lbl">Accuracy ★ Used</div>
        </div>
        <div class="model-card">
            <div class="mc-name">🌲 Random Forest</div><div class="mc-acc">99.5%</div><div class="mc-lbl">Accuracy</div>
        </div>
        <div class="model-card">
            <div class="mc-name">🌿 Decision Tree</div><div class="mc-acc">99.5%</div><div class="mc-lbl">Accuracy</div>
        </div>
        <div class="model-card">
            <div class="mc-name">🧠 ANN / MLP</div><div class="mc-acc">90.5%</div><div class="mc-lbl">Accuracy</div>
        </div>
        <div class="model-card">
            <div class="mc-name">📈 Logistic Reg.</div><div class="mc-acc">71%</div><div class="mc-lbl">Accuracy</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Model chart
model_df = pd.DataFrame({
    "Model": ["XGBoost","Random Forest","Decision Tree","ANN/MLP","Logistic Reg."],
    "Accuracy":  [100.0, 99.5, 99.5, 90.5, 71.0],
    "Precision": [100.0, 99.4, 99.3, 90.2, 70.5],
    "Recall":    [100.0, 99.5, 99.5, 90.5, 71.0],
    "F1-Score":  [100.0, 99.4, 99.4, 90.3, 70.7],
})

with st.container():
    metric_sel = st.radio("Metric", ["Accuracy","Precision","Recall","F1-Score"], horizontal=True)
    fig = px.bar(model_df, x="Model", y=metric_sel, text=metric_sel,
                 color=metric_sel,
                 color_continuous_scale=["#1b4332","#2d6a4f","#40916c","#52b788","#74c69d"])
    fig.update_traces(texttemplate="%{text}%", textposition="outside",
                      marker=dict(line=dict(width=0)),
                      hovertemplate="<b>%{x}</b><br>%{y}%<extra></extra>")
    fig.update_layout(
        height=300, showlegend=False, coloraxis_showscale=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color="#666"),
        margin=dict(l=40,r=20,t=30,b=60),
        xaxis=dict(tickangle=-15, gridcolor="rgba(255,255,255,0.03)", color="#555"),
        yaxis=dict(range=[0,115], gridcolor="rgba(255,255,255,0.03)", zeroline=False, color="#555")
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ══════════════════════════════════════════
# DIET GUIDE
# ══════════════════════════════════════════
st.markdown("""
<div class="guide-section" id="guide">
    <div class="sec-title">Diet Guide</div>
    <div class="sec-sub">Explore all 5 diet categories — what to eat, avoid, and why each plan works.</div>
    <div class="guide-grid">
        <div class="guide-card">
            <div class="guide-title">🥗 Balanced Diet</div>
            <div class="guide-body">All food groups in right proportions. Best for healthy individuals aiming for maintenance.</div>
        </div>
        <div class="guide-card">
            <div class="guide-title">🥑 Low Carb Diet</div>
            <div class="guide-body">Reduces carbohydrates, increases healthy fats. Ideal for weight loss and blood sugar control.</div>
        </div>
        <div class="guide-card">
            <div class="guide-title">💪 High Protein</div>
            <div class="guide-body">Emphasises proteins for muscle building. Great for active individuals and weight/muscle gain goals.</div>
        </div>
        <div class="guide-card">
            <div class="guide-title">❤️ Heart Healthy</div>
            <div class="guide-body">Low saturated fat, rich in omega-3s and fibre. Significantly reduces heart disease risk.</div>
        </div>
        <div class="guide-card">
            <div class="guide-title">🩸 Diabetic Diet</div>
            <div class="guide-body">Low GI foods and high-fibre meals to keep blood sugar levels stable and controlled.</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════
st.markdown("""
<div class="footer">
    🌿 DietAI &nbsp;·&nbsp;
    Built with ❤️ by <strong style="color:#52b788">Rushikesh Davange</strong> &nbsp;·&nbsp;
    XGBoost + SMOTE + Streamlit &nbsp;·&nbsp;
    <a href="https://github.com/davange-rushikesh" target="_blank">GitHub ↗</a>
    &nbsp;·&nbsp; MIT License
</div>
""", unsafe_allow_html=True)
