import streamlit as st
import fitz  # PyMuPDF
from PIL import Image
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import re
from groq import Groq

# ─────────────────────────────────────────────
# GROQ SETUP
# ─────────────────────────────────────────────
groq_client = Groq(api_key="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")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="MedScan AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&display=swap');

*, body, html { font-family: 'DM Sans', sans-serif; }
html, body, [class*="css"], .stApp { background-color: #F4F1EC !important; color: #1c1c2e; }
#MainMenu, footer, header { visibility: hidden; }

.hero { text-align: center; padding: 2.5rem 1rem 1.5rem; }
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 3.6rem; color: #1c1c2e;
    margin-bottom: 0.2rem; line-height: 1.1; letter-spacing: -0.02em;
}
.hero h1 span { color: #2E7D6B; }
.hero p {
    font-size: 1.1rem; color: #666; font-weight: 300;
    max-width: 520px; margin: 0.5rem auto 0; line-height: 1.6;
}
.upload-card {
    background: white; border-radius: 22px; padding: 2.2rem 2.5rem;
    box-shadow: 0 6px 40px rgba(0,0,0,0.06); max-width: 620px;
    margin: 1.8rem auto; border: 1.5px solid #e6e1d8;
}
.upload-card h3 {
    font-family: 'DM Serif Display', serif; font-size: 1.35rem;
    color: #1c1c2e; margin-bottom: 0.4rem;
}
.upload-card p { color: #999; font-size: 0.88rem; margin-bottom: 1rem; }
.status-box {
    background: #f0faf7; border: 1.5px solid #b2ddd3; border-radius: 12px;
    padding: 0.85rem 1.2rem; font-size: 0.88rem; color: #2E7D6B;
    font-weight: 500; max-width: 620px; margin: 0.8rem auto 0.5rem; text-align: center;
}
.result-card {
    background: white; border-radius: 22px; padding: 2.5rem;
    box-shadow: 0 6px 40px rgba(0,0,0,0.06); margin: 1.5rem 0 2rem;
    border: 1.5px solid #e6e1d8; animation: fadeUp 0.4s ease;
}
.result-card h2 {
    font-family: 'DM Serif Display', serif; font-size: 1.9rem;
    margin-bottom: 1.2rem; padding-bottom: 0.8rem;
    border-bottom: 2px solid #F4F1EC; color: #1c1c2e;
}
.graph-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.15rem; color: #1c1c2e;
    margin: 2rem 0 0.3rem; font-weight: 600;
}
.graph-desc { font-size: 0.83rem; color: #888; margin-bottom: 1rem; line-height: 1.5; }
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
.disclaimer {
    background: #fffbee; border-left: 4px solid #f5c842; border-radius: 10px;
    padding: 0.85rem 1.2rem; font-size: 0.83rem; color: #7a6800;
    max-width: 620px; margin: 0 auto 1.5rem; line-height: 1.5;
}
.stButton > button {
    border-radius: 50px !important; font-weight: 600 !important;
    font-size: 0.88rem !important; padding: 0.7rem 1.2rem !important;
    transition: all 0.2s ease !important; border: 2px solid #2E7D6B !important;
    background-color: white !important; color: #1c1c2e !important;
    letter-spacing: 0.02em !important;
}
.stButton > button:hover {
    background-color: #2E7D6B !important; color: white !important;
}
[data-testid="stFileUploader"] {
    background: white !important; border-radius: 14px !important;
    border: 1.5px dashed #b0a898 !important; padding: 0.4rem !important;
}
[data-testid="stFileUploaderDropzone"] {
    background: white !important; color: #444 !important; border: none !important;
}
[data-testid="stFileUploaderDropzone"] p,
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small { color: #666 !important; }
[data-testid="stFileUploaderDropzone"] svg { fill: #2E7D6B !important; }
[data-testid="stFileUploader"] button {
    background-color: #2E7D6B !important; color: white !important;
    border: none !important; border-radius: 8px !important;
}
.section-label {
    text-align: center; font-family: 'DM Serif Display', serif;
    font-size: 1.25rem; color: #1c1c2e; margin: 1.5rem 0 1rem;
}
.cached-note { text-align: center; font-size: 0.78rem; color: #bbb; margin-top: 0.5rem; }
.divider { border: none; border-top: 1.5px solid #f0ece5; margin: 2rem 0; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FULL FORMS
# ─────────────────────────────────────────────
FULL_FORMS = {
    "hba1c": "HbA1c - Glycated Haemoglobin",
    "mcv": "MCV - Mean Corpuscular Volume",
    "mch": "MCH - Mean Corpuscular Haemoglobin",
    "mchc": "MCHC - Mean Corpuscular Haemoglobin Concentration",
    "rdw": "RDW - Red Cell Distribution Width",
    "wbc": "WBC - White Blood Cell Count",
    "rbc": "RBC - Red Blood Cell Count",
    "pcv": "PCV - Packed Cell Volume",
    "hct": "HCT - Haematocrit",
    "mpv": "MPV - Mean Platelet Volume",
    "bun": "BUN - Blood Urea Nitrogen",
    "ldl": "LDL - Low Density Lipoprotein",
    "hdl": "HDL - High Density Lipoprotein",
    "vldl": "VLDL - Very Low Density Lipoprotein",
    "alt": "ALT - Alanine Aminotransferase",
    "ast": "AST - Aspartate Aminotransferase",
    "alp": "ALP - Alkaline Phosphatase",
    "ggt": "GGT - Gamma-Glutamyl Transferase",
    "tsh": "TSH - Thyroid Stimulating Hormone",
    "t3": "T3 - Triiodothyronine",
    "t4": "T4 - Thyroxine",
    "crp": "CRP - C-Reactive Protein",
    "esr": "ESR - Erythrocyte Sedimentation Rate",
    "gfr": "GFR - Glomerular Filtration Rate",
    "egfr": "eGFR - Estimated Glomerular Filtration Rate",
    "psa": "PSA - Prostate Specific Antigen",
    "pt": "PT - Prothrombin Time",
    "inr": "INR - International Normalised Ratio",
    "sgot": "SGOT - Serum Glutamic Oxaloacetic Transaminase",
    "sgpt": "SGPT - Serum Glutamic Pyruvic Transaminase",
    "uric acid": "Uric Acid - Serum Uric Acid",
    "vitamin b12": "Vitamin B12 - Cyanocobalamin",
    "vitamin d": "Vitamin D - 25-Hydroxyvitamin D",
    "vitamin d3": "Vitamin D3 - Cholecalciferol",
    "neutrophils": "Neutrophils - Neutrophil White Blood Cells",
    "lymphocytes": "Lymphocytes - Lymphocyte White Blood Cells",
    "monocytes": "Monocytes - Monocyte White Blood Cells",
    "eosinophils": "Eosinophils - Eosinophil White Blood Cells",
    "basophils": "Basophils - Basophil White Blood Cells",
    "platelets": "Platelets - Thrombocytes",
    "haemoglobin": "Haemoglobin - Blood Oxygen Carrier Protein",
    "hemoglobin": "Hemoglobin - Blood Oxygen Carrier Protein",
    "glucose": "Glucose - Blood Sugar Level",
    "cholesterol": "Cholesterol - Total Blood Cholesterol",
    "triglycerides": "Triglycerides - Blood Fat Level",
    "creatinine": "Creatinine - Kidney Function Marker",
    "sodium": "Sodium - Blood Sodium Electrolyte",
    "potassium": "Potassium - Blood Potassium Electrolyte",
    "calcium": "Calcium - Blood Calcium Level",
    "chloride": "Chloride - Blood Chloride Electrolyte",
    "phosphorus": "Phosphorus - Blood Phosphate Level",
    "bilirubin": "Bilirubin - Liver Pigment Marker",
    "albumin": "Albumin - Liver Protein Marker",
    "protein": "Protein - Total Serum Protein",
    "insulin": "Insulin - Blood Insulin Level",
    "ferritin": "Ferritin - Iron Storage Protein",
    "iron": "Iron - Serum Iron Level",
    "cortisol": "Cortisol - Stress Hormone",
    "testosterone": "Testosterone - Male Sex Hormone",
    "prolactin": "Prolactin - Lactation Hormone",
    "fsh": "FSH - Follicle Stimulating Hormone",
    "lh": "LH - Luteinizing Hormone",
    "magnesium": "Magnesium - Blood Magnesium Level",
    "tlc": "TLC - Total Leucocyte Count",
    "dlc": "DLC - Differential Leucocyte Count",
    "platelet": "Platelet - Thrombocyte Count",
    "eos": "EOS - Eosinophil Count",
}

def get_full_form(param: str) -> str:
    key = param.lower().strip()
    for k, v in FULL_FORMS.items():
        if k == key or k in key or key in k:
            return v
    return param


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()[:6000]


def ask_ai_text(system_prompt: str, report_text: str, user_prompt: str) -> str:
    full_prompt = f"Here is the full medical report:\n\n{report_text}\n\n---\n\n{user_prompt}"
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": full_prompt}
        ],
        max_tokens=4096,
        temperature=0.3
    )
    return response.choices[0].message.content


def ask_ai_image(system_prompt: str, img_bytes: bytes, media_type: str, user_prompt: str) -> str:
    b64 = base64.b64encode(img_bytes).decode()
    response = groq_client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{b64}"}},
                {"type": "text", "text": user_prompt}
            ]}
        ],
        max_tokens=4096,
        temperature=0.3
    )
    return response.choices[0].message.content


def parse_chart_block(raw: str):
    if "CHART_DATA_START" not in raw or "CHART_DATA_END" not in raw:
        return [], [], []
    block = raw[raw.index("CHART_DATA_START") + len("CHART_DATA_START"):raw.index("CHART_DATA_END")]
    lines = [l.strip() for l in block.strip().split("\n")
             if "|" in l and "Parameter" not in l and "parameter" not in l]
    params, normals, patients = [], [], []
    for line in lines:
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 3:
            try:
                n_val = float(''.join(c for c in parts[1] if c.isdigit() or c == '.'))
                p_val = float(''.join(c for c in parts[2] if c.isdigit() or c == '.'))
                params.append(parts[0])
                normals.append(n_val)
                patients.append(p_val)
            except ValueError:
                continue
    return params, normals, patients


def get_status_color(patient, normal):
    ratio = patient / normal if normal != 0 else 1
    if ratio > 1.15:   return '#C0392B', '↑ High'
    elif ratio < 0.85: return '#2471A3', '↓ Low'
    else:              return '#2E7D6B', '✓ Normal'


# ─────────────────────────────────────────────
# VISUAL DASHBOARD
# ─────────────────────────────────────────────

def render_visual_dashboard(params, normals, patients):
    if not params:
        st.warning("No chart data could be extracted from this report.")
        return

    clean = [(p, n, pt) for p, n, pt in zip(params, normals, patients)
             if n != 0 and abs((pt - n) / n * 100) <= 500]

    if not clean:
        st.warning("Could not compute valid deviations. Please re-upload and try again.")
        return

    params   = [x[0] for x in clean]
    normals  = [x[1] for x in clean]
    patients = [x[2] for x in clean]

    colors, statuses = [], []
    for p, n in zip(patients, normals):
        c, s = get_status_color(p, n)
        colors.append(c)
        statuses.append(s)

    deviations = [((p - n) / n * 100) for p, n in zip(patients, normals)]
    dev_colors = ['#C0392B' if d > 15 else '#2471A3' if d < -15 else '#2E7D6B' for d in deviations]

    chunk_size = 8
    chunks = [list(range(i, min(i + chunk_size, len(params)))) for i in range(0, len(params), chunk_size)]

    # ════════════════════════════════════════
    # CHART 1 — % Deviation
    # ════════════════════════════════════════
    st.markdown('<div class="graph-title">📉 How Far Are You From Normal? (% Deviation)</div>', unsafe_allow_html=True)
    st.markdown('<div class="graph-desc">Shows how much each value deviates from its normal reference. Green zone (±15%) = healthy. Red = too high, Blue = too low.</div>', unsafe_allow_html=True)

    for idx_list in chunks:
        p_chunk = [params[i]     for i in idx_list]
        d_chunk = [deviations[i] for i in idx_list]
        c_chunk = [dev_colors[i] for i in idx_list]

        fig, ax = plt.subplots(figsize=(max(9, len(p_chunk) * 1.3), 6))
        bars = ax.bar(range(len(p_chunk)), d_chunk, color=c_chunk,
                      alpha=0.85, edgecolor='white', linewidth=1.2, width=0.5)

        ax.axhline(y=15,  color='#2E7D6B', linestyle='--', linewidth=1.2, alpha=0.5)
        ax.axhline(y=-15, color='#2E7D6B', linestyle='--', linewidth=1.2, alpha=0.5)
        ax.axhline(y=0,   color='#bbb',    linestyle='-',  linewidth=0.8)
        ax.fill_between([-0.5, len(p_chunk) - 0.5], -15, 15, alpha=0.07, color='#2E7D6B')

        ax.set_xticks(range(len(p_chunk)))
        ax.set_xticklabels(p_chunk, rotation=25, ha='right', fontsize=11, fontweight='500')
        ax.set_ylabel("% Deviation from Normal", fontsize=11)
        ax.set_title("Percentage Deviation from Normal Values", fontsize=13, fontweight='bold', pad=14)

        for bar, val in zip(bars, d_chunk):
            y_pos = bar.get_height() + 1.5 if val >= 0 else bar.get_height() - 6
            ax.text(bar.get_x() + bar.get_width() / 2, y_pos,
                    f'{val:+.1f}%', ha='center', va='bottom', fontsize=10, fontweight='700')

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_facecolor('#fafaf8')
        fig.patch.set_facecolor('#ffffff')
        ax.set_xlim(-0.5, len(p_chunk) - 0.5)
        ax.tick_params(axis='y', labelsize=10)

        high_p = mpatches.Patch(color='#C0392B', label='↑ High (>+15%)')
        low_p  = mpatches.Patch(color='#2471A3', label='↓ Low (<-15%)')
        norm_p = mpatches.Patch(color='#2E7D6B', label='✓ Normal (±15%)')
        ax.legend(handles=[norm_p, high_p, low_p], fontsize=9, loc='upper right')

        plt.tight_layout(pad=2)
        st.pyplot(fig)
        plt.close()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ════════════════════════════════════════
    # CHART 2 — Grouped Bar
    # ════════════════════════════════════════
    st.markdown('<div class="graph-title">📊 Your Values vs Normal Range</div>', unsafe_allow_html=True)
    st.markdown('<div class="graph-desc">Direct comparison of your values against normal reference. Green = normal, Red = high, Blue = low.</div>', unsafe_allow_html=True)

    for idx_list in chunks:
        p_chunk  = [params[i]   for i in idx_list]
        n_chunk  = [normals[i]  for i in idx_list]
        pt_chunk = [patients[i] for i in idx_list]
        c_chunk  = [colors[i]   for i in idx_list]

        x = np.arange(len(p_chunk))
        width = 0.36

        fig, ax = plt.subplots(figsize=(max(9, len(p_chunk) * 1.3), 6))
        ax.bar(x - width/2, n_chunk, width, label='Normal Range',
               color='#d5ede8', edgecolor='#2E7D6B', linewidth=1.2)
        bars2 = ax.bar(x + width/2, pt_chunk, width, color=c_chunk,
                       alpha=0.88, edgecolor='white', linewidth=1.2, label='Your Values')

        ax.set_xticks(x)
        ax.set_xticklabels(p_chunk, rotation=25, ha='right', fontsize=11)
        ax.set_ylabel("Value", fontsize=11)
        ax.set_title("Your Health Parameters vs Normal Range", fontsize=13, fontweight='bold', pad=14)
        ax.bar_label(bars2, padding=4, fontsize=9, fontweight='600', fmt='%.1f')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_facecolor('#fafaf8')
        fig.patch.set_facecolor('#ffffff')
        ax.tick_params(axis='y', labelsize=10)

        high_p = mpatches.Patch(color='#C0392B', label='↑ High')
        low_p  = mpatches.Patch(color='#2471A3', label='↓ Low')
        norm_p = mpatches.Patch(color='#2E7D6B', label='✓ Normal')
        ref_p  = mpatches.Patch(color='#d5ede8', label='Normal Reference')
        ax.legend(handles=[norm_p, high_p, low_p, ref_p], fontsize=9, loc='upper right')

        plt.tight_layout(pad=2)
        st.pyplot(fig)
        plt.close()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ════════════════════════════════════════
    # CHART 3 — Donut + Health Score Bars
    # ════════════════════════════════════════
    st.markdown('<div class="graph-title">🍩 Overall Health Status Breakdown</div>', unsafe_allow_html=True)
    st.markdown('<div class="graph-desc">Left: proportion of parameters that are normal, high, or low. Right: individual health score out of 100.</div>', unsafe_allow_html=True)

    n_normal = sum(1 for d in deviations if -15 <= d <= 15)
    n_high   = sum(1 for d in deviations if d > 15)
    n_low    = sum(1 for d in deviations if d < -15)

    col1, col2 = st.columns([1, 1])

    with col1:
        labels_d, sizes_d, colors_d = [], [], []
        if n_normal > 0: labels_d.append(f'Normal ({n_normal})');  sizes_d.append(n_normal); colors_d.append('#2E7D6B')
        if n_high   > 0: labels_d.append(f'High ({n_high})');      sizes_d.append(n_high);   colors_d.append('#C0392B')
        if n_low    > 0: labels_d.append(f'Low ({n_low})');        sizes_d.append(n_low);    colors_d.append('#2471A3')
        if sizes_d:
            fig3, ax3 = plt.subplots(figsize=(5, 5))
            wedges, texts, autotexts = ax3.pie(
                sizes_d, labels=labels_d, colors=colors_d,
                autopct='%1.0f%%', startangle=90,
                wedgeprops={'width': 0.55, 'edgecolor': 'white', 'linewidth': 2},
                textprops={'fontsize': 10}
            )
            for at in autotexts:
                at.set_fontsize(10); at.set_color('white'); at.set_fontweight('bold')
            ax3.set_title("Parameter Status Distribution", fontsize=12, fontweight='bold', pad=15)
            fig3.patch.set_facecolor('#ffffff')
            plt.tight_layout()
            st.pyplot(fig3)
            plt.close()

    with col2:
        st.markdown("**📌 Individual Health Scores (out of 100)**")
        st.markdown("<p style='font-size:0.8rem;color:#999;margin-bottom:0.8rem;'>100 = perfectly normal. Lower = further from normal range.</p>", unsafe_allow_html=True)
        for param, patient, normal in zip(params, patients, normals):
            ratio = patient / normal if normal != 0 else 1
            score = max(0, min(100, 100 - abs(ratio - 1) * 100))
            bar_color = '#2E7D6B' if score >= 85 else '#F39C12' if score >= 60 else '#C0392B'
            st.markdown(f"""
            <div style='margin-bottom:0.65rem;'>
                <div style='display:flex;justify-content:space-between;font-size:0.82rem;margin-bottom:3px;'>
                    <span style='font-weight:500;color:#1c1c2e;'>{param}</span>
                    <span style='color:{bar_color};font-weight:700;'>{score:.0f}/100</span>
                </div>
                <div style='background:#f0ece5;border-radius:50px;height:9px;overflow:hidden;'>
                    <div style='width:{score}%;background:{bar_color};height:100%;border-radius:50px;'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ════════════════════════════════════════
    # CHART 4 — Radar
    # ════════════════════════════════════════
    st.markdown('<div class="graph-title">🕸️ Health Radar — Normalised Parameter Map</div>', unsafe_allow_html=True)
    st.markdown('<div class="graph-desc">Each axis is a health parameter. Green dashed ring = ideal (1.0x). Your shape in blue — closer to the ring is healthier. Shows first 12 parameters.</div>', unsafe_allow_html=True)

    r_limit  = min(12, len(params))
    r_params = params[:r_limit]
    r_pat    = patients[:r_limit]
    r_nor    = normals[:r_limit]

    if len(r_params) >= 3:
        N          = len(r_params)
        normalised = [min(p / n, 2.0) if n != 0 else 1.0 for p, n in zip(r_pat, r_nor)]
        angles     = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()

        normalised_plot = normalised + [normalised[0]]
        ideal_plot      = [1.0] * N  + [1.0]
        angles_plot     = angles     + [angles[0]]

        fig5, ax5 = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
        ax5.plot(angles_plot, ideal_plot,      color='#2E7D6B', linewidth=1.5, linestyle='--', alpha=0.6, label='Ideal')
        ax5.fill(angles_plot, ideal_plot,      color='#2E7D6B', alpha=0.08)
        ax5.plot(angles_plot, normalised_plot, color='#1a3a5c', linewidth=2,   label='Your Values')
        ax5.fill(angles_plot, normalised_plot, color='#1a3a5c', alpha=0.15)

        ax5.set_thetagrids(np.degrees(angles), r_params, fontsize=9)
        ax5.set_ylim(0, 2)
        ax5.set_yticks([0.5, 1.0, 1.5, 2.0])
        ax5.set_yticklabels(['0.5x', '1.0x\n(ideal)', '1.5x', '2.0x'], fontsize=7, color='#aaa')
        ax5.set_title("Health Radar Chart", fontsize=13, fontweight='bold', pad=30)
        ax5.legend(loc='upper right', bbox_to_anchor=(1.4, 1.15), fontsize=9)
        ax5.set_facecolor('#fafaf8')
        fig5.patch.set_facecolor('#ffffff')
        ax5.tick_params(pad=16)
        plt.tight_layout(pad=3)
        st.pyplot(fig5)
        plt.close()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ════════════════════════════════════════
    # CHART 5 — Traffic Light Summary
    # ════════════════════════════════════════
    st.markdown('<div class="graph-title">🚦 Traffic Light Summary</div>', unsafe_allow_html=True)
    st.markdown('<div class="graph-desc">Every parameter with full names, your value, normal reference, and status.</div>', unsafe_allow_html=True)

    for param, patient, normal, status, color in zip(params, patients, normals, statuses, colors):
        emoji     = "🟢" if '✓' in status else ("🔴" if '↑' in status else "🔵")
        full_name = get_full_form(param)
        st.markdown(f"""
        <div style='display:flex;align-items:center;justify-content:space-between;
                    background:white;border-radius:12px;padding:0.75rem 1.2rem;
                    margin-bottom:0.5rem;border:1.5px solid #f0ece5;flex-wrap:wrap;gap:0.5rem;'>
            <div>
                <div style='font-weight:700;font-size:0.9rem;color:#1c1c2e;'>{emoji} {full_name}</div>
            </div>
            <div style='display:flex;gap:1.8rem;font-size:0.85rem;align-items:center;flex-wrap:wrap;'>
                <span style='color:#999;'>Normal: <strong style='color:#1c1c2e;'>{normal:.1f}</strong></span>
                <span style='color:#999;'>Yours: <strong style='color:{color};'>{patient:.1f}</strong></span>
                <span style='background:{color};color:white;border-radius:50px;
                             padding:0.2rem 0.9rem;font-size:0.75rem;font-weight:700;'>{status}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SYSTEM + PROMPTS
# ─────────────────────────────────────────────
SYSTEM = (
    "You are a highly experienced senior medical analyst and physician with 20+ years of clinical experience. "
    "Analyse medical reports with precision, empathy, and clarity. "
    "Always reference specific values from the report. "
    "Use clear formatting with headers and bullet points. Be thorough but easy to understand."
)

PROMPTS = {
    "brief": """Analyse this medical report and provide a DETAILED BRIEF:

## 📊 Key Takeaways
List 6–10 most important findings with actual values.

## ⚠️ Borderline & Abnormal Values
For every abnormal parameter:
- **Parameter name** — Patient value | Normal range | EXCESS ↑ or DEFICIENT ↓
- One sentence on what it means

## 💡 How to Control Each Abnormal Value
For each abnormal value, give 2–3 specific actionable steps.

## ✅ What Looks Good
Parameters that are within normal range.""",

    "visual": """Extract measurable parameters from this medical report for charting.

CRITICAL RULES:
- Only include parameters where BOTH the normal AND patient values are in the SAME unit
- If the report shows a parameter as a percentage (%), the normal must also be a percentage
- If the report shows absolute counts, the normal must be an absolute count
- Use the EXACT midpoint of the reference range printed in the report as the normal value
- Do NOT guess or use textbook values — only use what is printed in this specific report
- Skip any parameter where units might differ or you are not 100% sure
- Skip parameters with no reference range printed
- Maximum 15 parameters — choose the most important ones
- Avoid including differential counts (like neutrophils %) alongside absolute counts of the same test

Return ONLY this block, nothing else:

CHART_DATA_START
Parameter | Normal | Patient
[short name max 3 words] | [normal midpoint number] | [patient value number]
CHART_DATA_END

Numbers only. No units. No symbols. No extra text outside the block.""",

    "issues": """Based on this medical report, provide POSSIBLE HEALTH ISSUES:

## 🚨 Possible Diseases & Conditions
For each condition:
- **Name** — 🟥 High / 🟧 Moderate / 🟨 Watch Out
- **Why:** exact values from report that indicate this risk
- **Affected system:** e.g. Cardiovascular, Metabolic

## 🔗 Combined Risk Factors
How multiple abnormal values together increase certain risks.

## 🧠 Overall Health Assessment
Honest summary — what needs attention and what is reassuring.""",

    "prevention": """Based on this medical report, create a PREVENTION & CURE PLAN.

First, find the patient's name from the report and output it on the very first line in this exact format:
PATIENT_NAME: [full name here]

Then provide the following sections:

## 🥗 Dietary Recommendations
Specific foods to eat and avoid with quantities where helpful.

## 🏃 Lifestyle & Exercise Plan
Exercise types, duration, frequency, sleep and stress management.

## 💊 Medical Follow-Up
Specialists to see, tests to recheck, supplement suggestions with dosages.

## 🌿 Natural & Supportive Remedies
Evidence-based natural approaches for identified issues.

## 📅 4-Week Action Plan
- **Week 1:**
- **Week 2:**
- **Week 3:**
- **Week 4:**

## ✅ Maintaining What's Healthy
Tips to keep normal parameters in good shape."""
}


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
defaults = {
    "report_text": None, "report_img_bytes": None,
    "report_media_type": None, "is_image_report": False,
    "active_section": None, "results": {}
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ─────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>Med<span>Scan</span> AI 🩺</h1>
    <p>Upload any medical report — blood test, lab panel, full body checkup — and get a complete AI-powered health analysis instantly.</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# UPLOAD
# ─────────────────────────────────────────────
_, col, _ = st.columns([1, 2, 1])

with col:
    st.markdown("""
    <div class="upload-card">
        <h3>📂 Upload Your Health Report</h3>
        <p>PDF · PNG · JPG &nbsp;·&nbsp; Max file size: 5MB &nbsp;·&nbsp; AI reads everything automatically</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload report",
        type=["pdf", "png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        if uploaded_file.size > 5 * 1024 * 1024:
            st.error("⚠️ File is too large. Please upload a file under 5MB.")
        else:
            file_bytes = uploaded_file.read()
            fname = uploaded_file.name.lower()

            with st.spinner("📄 Reading your report..."):
                if fname.endswith(".pdf"):
                    text = extract_text_from_pdf(file_bytes)
                    if not text or len(text.strip()) < 50:
                        st.error("⚠️ This PDF appears to be scanned. Please upload it as JPG or PNG instead.")
                    else:
                        if text != st.session_state.report_text:
                            st.session_state.report_text = text
                            st.session_state.is_image_report = False
                            st.session_state.results = {}
                            st.session_state.active_section = None
                        st.markdown(
                            f'<div class="status-box">✅ PDF read · {len(text.split())} words extracted · Ready ✓</div>',
                            unsafe_allow_html=True
                        )
                else:
                    media_map = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png"}
                    ext = fname.split(".")[-1]
                    media_type = media_map.get(ext, "image/png")
                    img = Image.open(io.BytesIO(file_bytes))
                    st.image(img, caption="Uploaded Report", use_container_width=True)
                    if file_bytes != st.session_state.report_img_bytes:
                        st.session_state.report_img_bytes = file_bytes
                        st.session_state.report_media_type = media_type
                        st.session_state.is_image_report = True
                        st.session_state.results = {}
                        st.session_state.active_section = None
                    st.markdown(
                        '<div class="status-box">✅ Image uploaded · AI reads it directly · Ready ✓</div>',
                        unsafe_allow_html=True
                    )


# ─────────────────────────────────────────────
# DISCLAIMER
# ─────────────────────────────────────────────
st.markdown("""
<div class="disclaimer">
    ⚠️ <strong>Medical Disclaimer:</strong> For informational and educational purposes only.
    Not medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional.
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# BUTTONS + RESULTS
# ─────────────────────────────────────────────
report_ready = (
    (not st.session_state.is_image_report and st.session_state.report_text) or
    (st.session_state.is_image_report and st.session_state.report_img_bytes is not None)
)

if report_ready:
    st.markdown('<div class="section-label">Choose your analysis 👇</div>', unsafe_allow_html=True)

    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("📋  Brief About the Report", use_container_width=True):
            st.session_state.active_section = "brief"
    with b2:
        if st.button("📊  Visual Description", use_container_width=True):
            st.session_state.active_section = "visual"
    with b3:
        if st.button("🔍  Possible Health Issues", use_container_width=True):
            st.session_state.active_section = "issues"
    with b4:
        if st.button("🛡️  Prevention & Cure", use_container_width=True):
            st.session_state.active_section = "prevention"

    section = st.session_state.active_section

    if section and section not in st.session_state.results:
        msgs = {
            "brief":      "🔬 Analysing your report...",
            "visual":     "📊 Extracting data for visualisation...",
            "issues":     "🧬 Identifying potential health issues...",
            "prevention": "🛡️ Building your prevention plan..."
        }
        with st.spinner(msgs[section]):
            if st.session_state.is_image_report:
                result = ask_ai_image(SYSTEM, st.session_state.report_img_bytes,
                                      st.session_state.report_media_type, PROMPTS[section])
            else:
                result = ask_ai_text(SYSTEM, st.session_state.report_text, PROMPTS[section])
            st.session_state.results[section] = result

    if section and section in st.session_state.results:
        titles = {
            "brief":      "📋 Brief About the Report",
            "visual":     "📊 Visual Description",
            "issues":     "🔍 Possible Health Issues",
            "prevention": "🛡️ Prevention & Cure Plan"
        }

        raw = st.session_state.results[section]

        st.markdown('<div class="result-card">', unsafe_allow_html=True)

        # ── Patient name extraction for prevention ──
        if section == "prevention" and "PATIENT_NAME:" in raw:
            name_line    = [l for l in raw.split("\n") if "PATIENT_NAME:" in l][0]
            patient_name = name_line.replace("PATIENT_NAME:", "").strip()
            raw          = raw.replace(name_line, "").strip()
            st.markdown(f"## 🛡️ Prevention & Cure Plan for {patient_name}")
        else:
            st.markdown(f"## {titles[section]}")

        if section == "visual":
            params, normals, patients = parse_chart_block(
                st.session_state.results[section]
            )
            if params:
                render_visual_dashboard(params, normals, patients)
            else:
                st.warning("Could not extract chart data. Please re-upload and try again.")
        else:
            st.markdown(raw)

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="cached-note">💾 Results cached — switching sections is instant. Upload a new report to reset.</div>', unsafe_allow_html=True)

else:
    st.markdown("""
    <div style='text-align:center;padding:3rem 1rem;'>
        <div style='font-size:4rem;'>📄</div>
        <p style='font-size:1rem;margin-top:0.6rem;color:#bbb;'>Upload a medical report above to begin</p>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<hr style='margin-top:3rem;border:none;border-top:1px solid #ddd8d0;'/>
<p style='text-align:center;font-size:0.82rem;color:#aaa;padding-bottom:1.2rem;font-family:DM Serif Display,serif;'>
    MedScan AI — Powered by Dhruv Parekh
</p>
""", unsafe_allow_html=True)