import os
import random
import datetime
from flask import Flask, render_template, redirect, url_for, request, send_file
from werkzeug.utils import secure_filename
from fpdf import FPDF

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ---------------- PRE-DEFINED DISEASE DATA ----------------

diseases = {
    "actinic-keratosis": {
        "name": "Actinic Keratosis",
        "description": "Actinic keratosis (AK) is a rough, scaly patch on the skin that develops from years of sun exposure. It's often found on the face, lips, ears, forearms, scalp, or neck.",
        "symptoms": ["Rough, dry, or scaly patch of skin", "Flat to slightly raised patch or bump", "Hard, wart-like surface in some cases", "Itching or burning sensation"],
        "causes": ["Frequent or intense exposure to UV rays from the sun or tanning beds."],
        "precautions": ["Limit time in the sun, especially between 10 a.m. and 2 p.m.", "Use sunscreen with SPF 30 or higher.", "Wear protective clothing."],
        "treatment": ["Cryotherapy (freezing)", "Topical creams or gels", "Laser therapy", "Photodynamic therapy"],
        "care": ["Moisturize the area frequently.", "Avoid picking at the scales.", "Monitor for any changes in size or color."],
        "dos": ["Apply sunscreen daily.", "Check your skin regularly."],
        "donts": ["Do not ignore new or changing skin patches.", "Do not use tanning beds."],
        "disclaimer": "This information is for educational purposes only. Always consult a dermatologist for a professional diagnosis."
    },
    "atopic-dermatitis": {
        "name": "Atopic Dermatitis (Eczema)",
        "description": "A condition that makes your skin red and itchy. It's common in children but can occur at any age. It's long-lasting (chronic) and tends to flare periodically.",
        "symptoms": ["Dry skin", "Itching, which may be severe, especially at night", "Red to brownish-gray patches", "Small, raised bumps, which may leak fluid when scratched"],
        "causes": ["Genetics", "Immune system dysfunction", "Environmental triggers", "Skin barrier issues"],
        "precautions": ["Identify and avoid triggers.", "Keep skin well-moisturized.", "Avoid harsh soaps."],
        "treatment": ["Corticosteroid creams", "Antibiotic creams (if infected)", "Oral anti-itch drugs", "Light therapy"],
        "care": ["Use lukewarm water for baths.", "Apply moisturizer within 3 minutes of bathing.", "Wear soft, cotton fabrics."],
        "dos": ["Keep your environment cool.", "Manage stress levels."],
        "donts": ["Do not scratch the affected area.", "Do not use fragranced products."],
        "disclaimer": "This information is for educational purposes only. Please see a medical professional for treatment."
    },
    "benign-keratosis": {
        "name": "Benign Keratosis (Seborrheic)",
        "description": "One of the most common noncancerous skin growths in older adults. It usually appears as a brown, black, or light tan growth on the face, chest, shoulders, or back.",
        "symptoms": ["Waxy or pasted-on look", "Round or oval shape", "Range in color from light tan to black", "Usually painless but can itch"],
        "causes": ["The exact cause is unknown, but they tend to run in families and appear with aging."],
        "precautions": ["They are not contagious.", "Avoid irritation by not rubbing or scratching them."],
        "treatment": ["Usually not required unless irritated.", "Can be removed by cryotherapy or electrocautery."],
        "care": ["Monitor for any changes to ensure they are not becoming cancerous.", "Keep the area clean."],
        "dos": ["Consult a doctor if they bleed or become painful.", "Wear sunscreen."],
        "donts": ["Do not try to remove them yourself.", "Do not assume all growths are benign."],
        "disclaimer": "Medical disclaimer: Consult a dermatologist for persistent or changing skin growths."
    },
    "dermatofibroma": {
        "name": "Dermatofibroma",
        "description": "Common noncancerous skin growths. They are small, firm bumps that usually develop on the legs, though they can appear anywhere.",
        "symptoms": ["Small, firm, red to brown bump", "Often feel like a hard pea under the skin", "Usually asymptomatic but can be itchy or tender", "Dimples inward when pinched"],
        "causes": ["Minor trauma like a bug bite or splinter can trigger growth.", "Often occur spontaneously."],
        "precautions": ["Generally harmless.", "Avoid irritation from shaving or tight clothing."],
        "treatment": ["Usually no treatment is needed.", "Surgical excision if desired for aesthetic reasons."],
        "care": ["No special care required for most cases.", "Keep the area clean if it becomes irritated."],
        "dos": ["Observe for changes in size or color.", "Protect from sun exposure."],
        "donts": ["Do not worry unless there are rapid changes.", "Avoid picking at the growth."],
        "disclaimer": "Educational content only. Seek professional medical advice for skin abnormalities."
    },
    "melanocytic-nevus": {
        "name": "Melanocytic Nevus (Mole)",
        "description": "A common type of skin growth that often appears as a small, dark brown spot. Most people have between 10 and 40 moles.",
        "symptoms": ["Small brown, tan, or black spots", "Usually round or oval", "Can be flat or raised", "Consistent color and border"],
        "causes": ["Clumps of pigmented cells (melanocytes) growing in clusters."],
        "precautions": ["Protect moles from UV radiation.", "Monitor using the ABCDE rule (Asymmetry, Border, Color, Diameter, Evolving)."],
        "treatment": ["Most moles don't need treatment.", "Surgical removal if suspected to be atypical or cancerous."],
        "care": ["Perform regular skin self-exams.", "Apply sunscreen to exposed moles."],
        "dos": ["Wear SPF 50+.", "Get annual skin checks."],
        "donts": ["Do not ignore moles that bleed or change.", "Avoid 'do-it-yourself' mole removal."],
        "disclaimer": "Always consult a doctor for any changing moles."
    },
    "melanoma": {
        "name": "Melanoma",
        "description": "The most serious type of skin cancer. It develops in the cells (melanocytes) that produce melanin — the pigment that gives your skin its color.",
        "symptoms": ["A large brownish spot with darker speckles", "A mole that changes in color, size, or feel", "A small lesion with an irregular border and portions that appear red, pink, white, or blue", "Dark lesions on palms, soles, fingertips, or toes"],
        "causes": ["DNA damage from UV radiation is a primary cause.", "Genetic predisposition."],
        "precautions": ["Avoid peak sun hours.", "Use broad-spectrum sunscreen.", "Never use tanning beds."],
        "treatment": ["Surgery", "Immunotherapy", "Targeted therapy", "Radiation or chemotherapy"],
        "care": ["Strict follow-ups with an oncologist/dermatologist.", "Total sun avoidance on affected areas."],
        "dos": ["Check skin every month.", "Wear UV-protective clothing."],
        "donts": ["Do not delay seeing a doctor if a mole looks suspicious.", "Do not rely on home remedies for cancer."],
        "disclaimer": "CRITICAL: This is a life-threatening condition. Immediate medical attention is required."
    },
    "squamous-cell-carcinoma": {
        "name": "Squamous Cell Carcinoma",
        "description": "Common skin cancer starting in squamous cells (the middle/outer layers of skin). Usually not life-threatening if caught early, but can spread.",
        "symptoms": ["A firm, red nodule", "A flat sore with a scaly crust", "A new sore or raised area on an old scar or ulcer", "A rough, scaly patch on the lip"],
        "causes": ["Cumulative UV exposure over many years.", "Weakened immune system."],
        "precautions": ["Regular skin screenings for those with sun-damaged skin.", "Aggressive sun protection."],
        "treatment": ["Excision", "Mohs surgery", "Cryotherapy", "Radiation therapy"],
        "care": ["Keep surgical sites clean.", "Monitor the area for recurrence."],
        "dos": ["Follow up closely with a dermatologist.", "Wear hats and long sleeves."],
        "donts": ["Avoid sun exposure post-treatment.", "Do not ignore non-healing sores."],
        "disclaimer": "Requires professional medical diagnosis and treatment."
    },
    "tinea-ringworm-candidiasis": {
        "name": "Fungal Infection (Tinea/Ringworm)",
        "description": "Highly contagious fungal infections of the skin or scalp. Characterized by ring-shaped red, itchy patches.",
        "symptoms": ["Scaly, ring-shaped area, typically on the buttocks, trunk, arms, and legs", "May itch", "Clear or scaly area inside the ring", "Slightly raised, expanding rings"],
        "causes": ["Fungi that live on the dead tissue of the skin, hair, and nails."],
        "precautions": ["Avoid sharing personal items like towels or razors.", "Keep skin clean and dry.", "Treat infected pets."],
        "treatment": ["Anti-fungal creams/lotions", "Anti-fungal powders", "Oral anti-fungal medication for severe cases"],
        "care": ["Wash the infected area daily.", "Dry thoroughly, especially between skin folds.", "Change clothes and socks daily."],
        "dos": ["Keep common areas clean.", "Wear shower shoes in public gyms."],
        "donts": ["Do not share clothes with infected persons.", "Avoid tight, non-breathable footwear."],
        "disclaimer": "Informative only. Consult a GP for appropriate medication."
    },
    "vascular-lesion": {
        "name": "Vascular Lesion (Angioma/Port-wine stain)",
        "description": "Skin marks caused by abnormal blood vessels. Can be present at birth or develop later in life.",
        "symptoms": ["Red, purple, or blue marks on the skin", "Port-wine stains (flat, violet patches)", "Cherry angiomas (small red bumps)", "Spider angiomas (web-like red lines)"],
        "causes": ["Often congenital (birthmarks).", "Aging", "Pregnancy or liver issues (for spider angiomas)."],
        "precautions": ["Most are cosmetic concerns.", "Avoid scratching as they may bleed easily."],
        "treatment": ["Laser therapy", "Sclerotherapy", "Surgery (rare)"],
        "care": ["No special care for stable lesions.", "Gentle cleansing."],
        "dos": ["Protect from injury.", "Consult if the lesion grows rapidly."],
        "donts": ["Do not attempt to 'pop' or scrape off lesions.", "Do not apply harsh chemicals."],
        "disclaimer": "Consult a healthcare provider for any new or growing vascular marks."
    }
}

# ---------------- ROUTES ----------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/disease-guide")
@app.route("/disease")
def disease():
    return render_template("disease_guide.html", diseases=diseases, selected=None)

@app.route("/disease-guide/<disease_id>")
def disease_guide_single(disease_id):
    selected_disease = diseases.get(disease_id)
    if not selected_disease:
        return "Disease not found", 404
    
    # Get patient data from query params if available
    patient_data = {
        "name": request.args.get("name"),
        "age": request.args.get("age"),
        "gender": request.args.get("gender"),
        "img": request.args.get("img"),
        "score": request.args.get("score"),
        "disease_id": disease_id
    }
    
    return render_template("disease_guide.html", 
                           diseases=diseases, 
                           selected=selected_disease, 
                           report=patient_data if patient_data.get("name") else None)

@app.route("/prediction")
def prediction():
    return render_template("prediction.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return redirect(request.url)
    
    file = request.files["image"]
    if file.filename == "":
        return redirect(request.url)
    
    patient_name = request.form.get("patient_name", "Unknown")
    patient_age = request.form.get("patient_age", "N/A")
    patient_gender = request.form.get("patient_gender", "N/A")

    if file:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # MOCK PREDICTION LOGIC
        predicted_id = random.choice(list(diseases.keys()))
        confidence = round(random.uniform(85, 99), 2)
        
        # Redirect to the specific disease guide page with report data
        return redirect(url_for("disease_guide_single", 
                               disease_id=predicted_id, 
                               name=patient_name, 
                               age=patient_age, 
                               gender=patient_gender,
                               img=filename,
                               score=confidence))

@app.route("/download-report")
def download_report():
    name = request.args.get("name", "Unknown")
    age = request.args.get("age", "N/A")
    gender = request.args.get("gender", "N/A")
    disease_id = request.args.get("disease_id")
    img_name = request.args.get("img")
    score = request.args.get("score", "0")
    
    if not disease_id or disease_id not in diseases:
        return "Invalid report data", 400
        
    disease_info = diseases[disease_id]
    date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # PDF Generation
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_fill_color(13, 110, 253) # Primary color
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 24)
    pdf.cell(0, 15, "DermaAI Medical Report", ln=True, align="C")
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Analysis Date: {date_str}", ln=True, align="C")
    
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)
    
    # Patient Info Table
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Patient Information", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(40, 10, "Name:", border=0)
    pdf.cell(0, 10, name, border=0, ln=True)
    pdf.cell(40, 10, "Age / Gender:", border=0)
    pdf.cell(0, 10, f"{age} / {gender}", border=0, ln=True)
    pdf.ln(10)
    
    # Analysis Results
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Clinical Analysis Results", ln=True)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(40, 10, "Detected Condition:", border=0)
    pdf.set_text_color(13, 110, 253)
    pdf.cell(0, 10, disease_info['name'], border=0, ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(40, 10, "Confidence Score:", border=0)
    pdf.cell(0, 10, f"{score}%", border=0, ln=True)
    pdf.ln(10)
    
    # Image (if exists)
    img_path = os.path.join(app.config['UPLOAD_FOLDER'], img_name) if img_name else None
    if img_path and os.path.exists(img_path):
        try:
            pdf.image(img_path, x=60, w=90)
            pdf.ln(10)
        except:
            pdf.cell(0, 10, "[Error displaying image]", ln=True)
    
    # Disease Details
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "About the Condition:", ln=True)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 5, disease_info['description'])
    pdf.ln(5)
    
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Recommended Treatment:", ln=True)
    pdf.set_font("Arial", "", 10)
    for t in disease_info['treatment']:
        pdf.cell(5)
        pdf.cell(0, 5, f"- {t}", ln=True)
    pdf.ln(5)
    
    # Disclaimer
    pdf.set_y(-40)
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.multi_cell(0, 4, f"Disclaimer: {disease_info.get('disclaimer', 'Consult a doctor.')}. This report is generated by an AI assistant and should be reviewed by a certified dermatologist.", align="C")
    
    report_filename = f"DermaAI_Report_{name.replace(' ', '_')}.pdf"
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], report_filename)
    pdf.output(pdf_path)
    
    return send_file(pdf_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
