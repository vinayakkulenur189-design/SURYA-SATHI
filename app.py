import streamlit as st
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from database.db import (
    init_db,
    save_dpr_request,
    get_dpr_requests,
    save_enquiry,
    get_enquiries,
    update_enquiry_status,
)
from app_pages.farmer_zone import render as render_farmer_zone
# -------------------- APP CONFIGURATION --------------------
st.set_page_config(
    page_title="Surya Saathi",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# -------------------- HELPERS --------------------
def show_estimate_notice(message):
    st.info("ℹ️ " + message)

def solar_capacity(daily_energy_kwh, peak_sun_hours, performance_ratio):
    if peak_sun_hours <= 0 or performance_ratio <= 0:
        raise ValueError("Sun hours and performance ratio must be greater than zero.")
    return daily_energy_kwh / (peak_sun_hours * performance_ratio)

def build_dpr_pdf(project_name, location, capacity, sunlight, performance,
                  cost_per_kw, tariff, emission_factor):
    daily_generation = capacity * sunlight * performance
    annual_generation = daily_generation * 365
    project_cost = capacity * cost_per_kw
    annual_savings = annual_generation * tariff
    payback = project_cost / annual_savings if annual_savings > 0 else None
    carbon_tonnes = annual_generation * emission_factor / 1000

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 55

    pdf.setTitle("Surya Saathi Preliminary Solar DPR")
    pdf.setFont("Helvetica-Bold", 19)
    pdf.drawString(48, y, "SURYA SAATHI")
    y -= 28
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(48, y, "PRELIMINARY SOLAR PROJECT REPORT")
    y -= 34

    sections = [
        ("PROJECT INFORMATION", [
            f"Project: {project_name}",
            f"Location: {location}",
            f"Proposed capacity: {capacity:.2f} kWp",
        ]),
        ("DESIGN ASSUMPTIONS", [
            f"Peak sun hours per day: {sunlight:.2f}",
            f"Performance ratio: {performance:.2f}",
            "Generation estimate assumes the entered sun-hours and performance ratio.",
        ]),
        ("ENERGY ESTIMATE", [
            f"Estimated daily generation: {daily_generation:,.2f} kWh",
            f"Estimated annual generation: {annual_generation:,.2f} kWh",
        ]),
        ("FINANCIAL ESTIMATE", [
            f"Estimated project cost: INR {project_cost:,.2f}",
            f"Estimated annual electricity value: INR {annual_savings:,.2f}",
            f"Simple payback: {payback:.2f} years" if payback else "Simple payback: Not available",
        ]),
        ("ENVIRONMENTAL ESTIMATE", [
            f"Indicative annual avoided emissions: {carbon_tonnes:.2f} tonnes CO2",
        ]),
        ("IMPORTANT DISCLAIMER", [
            "This document is a preliminary planning estimate only.",
            "It is not a bankable, approved, or construction-ready DPR.",
            "Final design requires site survey, load assessment, structural and",
            "electrical design, grid study, quotations, permits and professional review.",
            "Actual savings, generation, emissions and payback may differ.",
        ]),
    ]

    for heading, lines in sections:
        if y < 105:
            pdf.showPage()
            y = height - 55
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(48, y, heading)
        y -= 19
        pdf.setFont("Helvetica", 9)
        for line in lines:
            if y < 55:
                pdf.showPage()
                y = height - 55
                pdf.setFont("Helvetica", 9)
            pdf.drawString(52, y, line[:115])
            y -= 15
        y -= 10

    pdf.save()
    buffer.seek(0)
    return buffer.getvalue(), {
        "daily_generation": daily_generation,
        "annual_generation": annual_generation,
        "project_cost": project_cost,
        "annual_savings": annual_savings,
        "payback": payback,
        "carbon_tonnes": carbon_tonnes,
    }

# -------------------- SIDEBAR --------------------
st.sidebar.title("☀️ Surya Saathi")
st.sidebar.caption("Rural Solar Energy Management Platform")
language = st.sidebar.selectbox(
    "Language / ಭಾಷೆ / भाषा",
    ["English", "ಕನ್ನಡ (Kannada)", "हिन्दी (Hindi)"],
)
page = st.sidebar.radio(
    "Navigation",
    [
        "Home Dashboard",
        "Farmer Zone",
        "Household Solar",
        "Village Planner",
        "Solar Calculator",
        "AI Solar Assistant",
        "Government Schemes",
        "DPR Generator",
        "Solar Knowledge Hub",
        "Admin Dashboard",
    ],
)
st.sidebar.divider()
st.sidebar.caption("Designed for farmers, households and villages.")

# -------------------- HOME --------------------
if page == "Home Dashboard":
    st.title("☀️ Welcome to Surya Saathi")
    st.subheader("Smart Solar Solutions for Rural India")
    st.write(
        "A practical platform to explore solar irrigation, rooftop solar, "
        "village energy planning, project estimates and preliminary DPRs."
    )
    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Platform", "Active prototype")
    c2.metric("Core focus", "Rural solar projects")
    c3.metric("Languages", "3")
    st.subheader("Explore the platform")
    cards = [
        ("🌾 Farmer Zone", "Estimate solar requirements for irrigation pumps."),
        ("🏠 Household Solar", "Estimate rooftop solar capacity and panel count."),
        ("🏘️ Village Planner", "Estimate community-wide daily energy demand."),
        ("🧮 Solar Calculator", "Estimate cost, generation, savings and payback."),
        ("📄 DPR Generator", "Create a downloadable preliminary solar report."),
        ("🧑‍💼 Admin Dashboard", "Record enquiries and review submitted DPR requests."),
    ]
    for start in range(0, len(cards), 3):
        cols = st.columns(3)
        for col, item in zip(cols, cards[start:start + 3]):
            with col:
                st.info(f"**{item[0]}**\n\n{item[1]}")
    st.caption("All sizing and financial outputs are indicative estimates, not engineering or subsidy approvals.")

# -------------------- FARMER ZONE --------------------
elif page == "Farmer Zone":
    render_farmer_zone()

# -------------------- HOUSEHOLD SOLAR --------------------
elif page == "Household Solar":
    st.title("🏠 Household Solar Planner")
    st.subheader("Rooftop solar requirement estimator")
    monthly_units = st.number_input("Monthly electricity use (kWh)", 30, 3000, 150, 10)
    sunlight = st.number_input("Peak sun hours per day", 1.0, 8.0, 5.0, 0.5)
    performance = st.slider("System performance ratio", 0.50, 0.90, 0.75, 0.05)
    panel_watt = st.selectbox("Panel rating (W)", [400, 450, 500, 550, 600], index=3)
    if st.button("Calculate rooftop solar requirement"):
        daily_units = monthly_units / 30
        capacity = solar_capacity(daily_units, sunlight, performance)
        panels = int((capacity * 1000 + panel_watt - 1) // panel_watt)
        st.success("Estimate calculated.")
        a, b, c = st.columns(3)
        a.metric("Estimated capacity", f"{capacity:.2f} kWp")
        b.metric("Panel count", str(panels))
        c.metric("Daily energy use", f"{daily_units:.2f} kWh")
        st.metric("Indicative panel area", f"{panels * 2:.1f} m²")
        show_estimate_notice(
            "Actual rooftop suitability depends on shading, orientation, roof structure, "
            "local solar conditions, inverter design and applicable grid rules."
        )

# -------------------- VILLAGE PLANNER --------------------
elif page == "Village Planner":
    st.title("🏘️ Village Solar Energy Planner")
    st.write("Estimate daily demand for homes, public services, agriculture and businesses.")
    households = st.number_input("Number of households", 1, 100000, 200)
    monthly_usage = st.number_input("Average monthly use per household (kWh)", 10, 3000, 100)
    public_load = st.number_input("Public services (kWh/day)", 0.0, 100000.0, 100.0)
    agriculture_load = st.number_input("Agriculture and pumps (kWh/day)", 0.0, 100000.0, 200.0)
    business_load = st.number_input("Small businesses (kWh/day)", 0.0, 100000.0, 100.0)
    sunlight = st.number_input("Peak sun hours per day", 1.0, 8.0, 5.0, 0.5)
    performance = st.slider("System performance ratio", 0.50, 0.90, 0.75, 0.05)
    panel_watt = st.selectbox("Panel rating (W)", [400, 450, 500, 550, 600], index=3)
    if st.button("Generate village energy estimate"):
        household_daily = households * monthly_usage / 30
        total_daily = household_daily + public_load + agriculture_load + business_load
        capacity = solar_capacity(total_daily, sunlight, performance)
        panels = int((capacity * 1000 + panel_watt - 1) // panel_watt)
        st.success("Village estimate generated.")
        x, y, z = st.columns(3)
        x.metric("Daily demand", f"{total_daily:,.1f} kWh")
        y.metric("Estimated capacity", f"{capacity:,.2f} kWp")
        z.metric("Estimated panels", f"{panels:,}")
        st.bar_chart({
            "Daily energy (kWh)": {
                "Households": household_daily,
                "Public services": public_load,
                "Agriculture": agriculture_load,
                "Businesses": business_load,
            }
        })
        show_estimate_notice(
            "A real village project requires load surveys, peak-demand analysis, "
            "storage and distribution studies, land assessment and engineering validation."
        )

# -------------------- SOLAR FINANCIAL CALCULATOR --------------------
elif page == "Solar Calculator":
    st.title("🧮 Solar Financial Calculator")
    st.subheader("Estimate solar cost, generation, savings and simple payback")
    capacity = st.number_input("Solar system capacity (kWp)", 1.0, 1000.0, 5.0, 1.0)
    cost_per_kw = st.number_input("Installation cost per kWp (₹)", 10000, 1000000, 50000, 5000)
    sunlight = st.number_input("Peak sun hours per day", 1.0, 8.0, 5.0, 0.5)
    performance = st.slider("System performance ratio", 0.50, 0.90, 0.75, 0.05)
    tariff = st.number_input("Value per generated unit (₹/kWh)", 1.0, 50.0, 7.0, 0.5)
    emission_factor = st.number_input("Assumed grid emission factor (kg CO₂/kWh)", 0.0, 2.0, 0.70, 0.05)
    if st.button("Calculate solar benefits"):
        daily = capacity * sunlight * performance
        annual = daily * 365
        cost = capacity * cost_per_kw
        savings = annual * tariff
        payback = cost / savings if savings > 0 else None
        carbon = annual * emission_factor / 1000
        st.success("Calculation completed.")
        cols = st.columns(3)
        cols[0].metric("Estimated project cost", f"₹{cost:,.0f}")
        cols[1].metric("Annual generation", f"{annual:,.0f} kWh")
        cols[2].metric("Annual value", f"₹{savings:,.0f}")
        cols = st.columns(3)
        cols[0].metric("Daily generation", f"{daily:,.2f} kWh")
        cols[1].metric("Simple payback", f"{payback:.1f} years" if payback else "N/A")
        cols[2].metric("Indicative avoided emissions", f"{carbon:.2f} tonnes/year")
        show_estimate_notice(
            "This simplified estimate excludes financing, degradation, maintenance, "
            "replacement, tariff changes, export limits and differences between generation "
            "and electricity actually used or credited."
        )

# -------------------- AI ASSISTANT --------------------
elif page == "AI Solar Assistant":
    st.title("🤖 Surya Saathi Solar Assistant")
    st.write("Choose a language and ask a basic solar-energy question.")
    lang = st.selectbox(
        "Assistant language",
        ["English", "ಕನ್ನಡ (Kannada)", "हिन्दी (Hindi)"],
        index=["English", "ಕನ್ನಡ (Kannada)", "हिन्दी (Hindi)"].index(language),
    )
    answer_sets = {
        "English": {
            "pump": "A solar pump uses electricity from solar panels to run a water pump. Final sizing must consider pump head, flow, operating hours and site conditions.",
            "panel": "Solar panels convert sunlight into DC electricity. An inverter may convert it to AC electricity where required.",
            "battery": "A battery stores electricity for later use. The required capacity depends on loads and backup duration.",
            "subsidy": "Subsidy depends on the current scheme, state implementation, applicant eligibility and application window. Verify through official portals.",
            "cost": "Solar cost depends on capacity, equipment, site conditions, installation and approvals.",
        },
        "ಕನ್ನಡ (Kannada)": {
            "pump": "ಸೌರ ಪಂಪ್ ಸೌರ ಫಲಕಗಳಿಂದ ವಿದ್ಯುತ್ ಪಡೆದು ನೀರನ್ನು ಪಂಪ್ ಮಾಡುತ್ತದೆ. ಸರಿಯಾದ ವಿನ್ಯಾಸಕ್ಕೆ ನೀರಿನ ಎತ್ತರ, ಹರಿವು ಮತ್ತು ಬಳಕೆಯ ಸಮಯ ತಿಳಿಯಬೇಕು.",
            "panel": "ಸೌರ ಫಲಕಗಳು ಸೂರ್ಯನ ಬೆಳಕನ್ನು DC ವಿದ್ಯುತ್ ಆಗಿ ಪರಿವರ್ತಿಸುತ್ತವೆ.",
            "battery": "ಬ್ಯಾಟರಿ ವಿದ್ಯುತ್ ಅನ್ನು ನಂತರ ಬಳಕೆ ಮಾಡಲು ಸಂಗ್ರಹಿಸುತ್ತದೆ.",
            "subsidy": "ಸಬ್ಸಿಡಿ ಪ್ರಸ್ತುತ ಯೋಜನೆ, ರಾಜ್ಯದ ನಿಯಮಗಳು ಮತ್ತು ಅರ್ಹತೆಯನ್ನು ಅವಲಂಬಿಸಿರುತ್ತದೆ. ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.",
            "cost": "ಸೌರ ವ್ಯವಸ್ಥೆಯ ವೆಚ್ಚ ಸಾಮರ್ಥ್ಯ, ಉಪಕರಣಗಳು ಮತ್ತು ಸ್ಥಳದ ಪರಿಸ್ಥಿತಿಗಳನ್ನು ಅವಲಂಬಿಸಿರುತ್ತದೆ.",
        },
        "हिन्दी (Hindi)": {
            "pump": "सोलर पंप सौर पैनलों से बिजली लेकर पानी पंप करता है। सही डिजाइन के लिए पंप हेड, पानी का प्रवाह और उपयोग का समय जानना जरूरी है।",
            "panel": "सौर पैनल सूर्य के प्रकाश को DC बिजली में बदलते हैं।",
            "battery": "बैटरी बिजली को बाद में उपयोग के लिए संग्रहित करती है।",
            "subsidy": "सब्सिडी वर्तमान योजना, राज्य के नियमों और पात्रता पर निर्भर करती है। आधिकारिक पोर्टल पर जांच करें।",
            "cost": "सौर प्रणाली की लागत क्षमता, उपकरणों और स्थल की परिस्थितियों पर निर्भर करती है।",
        },
    }
    prompts = {
        "English": "Ask about a pump, panel, battery, subsidy or cost...",
        "ಕನ್ನಡ (Kannada)": "ಪಂಪ್, ಫಲಕ, ಬ್ಯಾಟರಿ, ಸಬ್ಸಿಡಿ ಅಥವಾ ವೆಚ್ಚದ ಬಗ್ಗೆ ಕೇಳಿ...",
        "हिन्दी (Hindi)": "पंप, पैनल, बैटरी, सब्सिडी या लागत के बारे में पूछें...",
    }
    question = st.text_input("Your question", placeholder=prompts[lang])
    if st.button("Ask Surya Saathi"):
        q = question.lower().strip()
        terms = {
            "pump": ["pump", "ಪಂಪ್", "पंप"],
            "panel": ["panel", "solar module", "ಫಲಕ", "पैनल"],
            "battery": ["battery", "ಬ್ಯಾಟರಿ", "बैटरी"],
            "subsidy": ["subsidy", "ಸಬ್ಸಿಡಿ", "सब्सिडी"],
            "cost": ["cost", "price", "ವೆಚ್ಚ", "ಬೆಲೆ", "लागत", "कीमत"],
        }
        matched = next((key for key, words in terms.items() if any(w in q for w in words)), None)
        if not q:
            st.warning("Please enter a question.")
        elif matched:
            st.info(answer_sets[lang][matched])
        else:
            st.warning("This prototype has limited predefined answers. A live AI service is not connected yet.")
    st.caption("Prototype assistant: answers are predefined, not generated by a connected AI model.")

# -------------------- GOVERNMENT SCHEMES --------------------
elif page == "Government Schemes":
    st.title("🇮🇳 Government Solar Schemes")
    st.write("Use official portals to confirm current eligibility, subsidy amounts and application status.")
    with st.expander("🌾 PM-KUSUM — agriculture", expanded=True):
        st.write("The scheme has supported decentralised renewable power and solarisation of agricultural pumps under its applicable components.")
        st.markdown("[Official PM-KUSUM portal](https://pmkusum.mnre.gov.in/)")
        st.warning("Check current scheme period, state allocation, implementing agency, application window and eligibility before applying.")
    with st.expander("🏠 PM Surya Ghar — residential rooftop solar"):
        st.write("The programme supports eligible residential rooftop solar installations subject to current guidelines and portal processes.")
        st.markdown("[Official PM Surya Ghar portal](https://www.pmsuryaghar.gov.in/)")
        st.warning("Confirm current subsidy rules and eligibility on the official portal; do not rely on this prototype for an eligibility decision.")
    with st.expander("📍 Karnataka information"):
        st.write("Consumers should check the relevant electricity distribution company (DISCOM) for local rooftop solar and net-metering procedures.")
        st.markdown("[BESCOM rooftop solar portal](https://srtpv.bescom.org/SRTPV/home.jsp)")
        st.caption("BESCOM information applies to its service area; other DISCOM consumers should check their own provider.")
    st.info("Avoid unofficial agents or websites promising guaranteed subsidies. Use government portals and authorised agencies.")

# -------------------- DPR GENERATOR --------------------
elif page == "DPR Generator":
    st.title("📄 Solar DPR Generator")
    st.subheader("Generate a downloadable preliminary solar project report")
    with st.form("dpr_form"):
        project_name = st.text_input("Project name", "Village Solar Energy Project")
        applicant_name = st.text_input("Applicant / organisation name")
        location = st.text_input("Village / project location", "Karnataka, India")
        district = st.text_input("District")
        project_type = st.selectbox("Project type", ["Village solar plant", "Agriculture pump", "Household rooftop", "Community facility"])
        capacity = st.number_input("Solar plant capacity (kWp)", 1.0, 100000.0, 100.0, 1.0)
        sunlight = st.number_input("Peak sun hours per day", 1.0, 8.0, 5.0, 0.5)
        performance = st.slider("System performance ratio", 0.50, 0.90, 0.75, 0.05)
        cost_per_kw = st.number_input("Estimated cost per kWp (₹)", 10000, 1000000, 50000, 5000)
        tariff = st.number_input("Estimated value per unit (₹/kWh)", 1.0, 50.0, 7.0, 0.5)
        emission_factor = st.number_input("Assumed grid emission factor (kg CO₂/kWh)", 0.0, 2.0, 0.70, 0.05)
        submitted = st.form_submit_button("Generate and save preliminary DPR")
    if submitted:
        if not project_name.strip() or not location.strip():
            st.error("Please provide a project name and location.")
        else:
            pdf_bytes, figures = build_dpr_pdf(
                project_name, location, capacity, sunlight, performance,
                cost_per_kw, tariff, emission_factor
            )
            save_dpr_request(
                applicant_name=applicant_name.strip() or "Not provided",
                village=location.strip(),
                district=district.strip(),
                project_type=project_type,
                capacity=capacity,
            )
            st.success("Preliminary DPR generated and project request saved to SQLite.")
            st.metric("Estimated project cost", f"₹{figures['project_cost']:,.0f}")
            st.metric("Estimated annual generation", f"{figures['annual_generation']:,.0f} kWh")
            st.download_button(
                "📥 Download Solar DPR PDF",
                data=pdf_bytes,
                file_name="Surya_Saathi_Preliminary_DPR.pdf",
                mime="application/pdf",
            )
            show_estimate_notice("This report is preliminary. Obtain professional engineering review, site surveys, quotations and required approvals before investment or construction.")

# -------------------- KNOWLEDGE HUB --------------------
elif page == "Solar Knowledge Hub":
    st.title("📚 Solar Knowledge Hub")
    st.write("Simple learning material for rural solar users.")
    topics = {
        "☀️ How solar panels work": "Photovoltaic cells convert sunlight into DC electricity. An inverter converts DC to AC where needed.",
        "🔋 Solar batteries": "Batteries store electricity for later use. Capacity, power rating and backup duration must be selected for the actual loads.",
        "⚡ Solar inverters": "An inverter converts DC electricity into AC electricity and may provide monitoring and system protection functions.",
        "🌾 Solar pump maintenance": "Keep modules clear of avoidable shade, inspect for visible damage from a safe distance and arrange qualified servicing.",
        "🛡️ Electrical safety": "Never touch exposed conductors or open electrical equipment. Use qualified technicians and follow manufacturer instructions.",
        "🌍 Benefits and limitations": "Solar can reduce grid energy use, but output varies with weather, shading, orientation, equipment and maintenance.",
    }
    for title, body in topics.items():
        with st.expander(title):
            st.write(body)
    st.divider()
    st.subheader("Quick knowledge quiz")
    choice = st.radio("What do photovoltaic solar panels produce?", ["Mechanical energy", "Electrical energy", "Sound energy", "Chemical energy"])
    if st.button("Check answer"):
        if choice == "Electrical energy":
            st.success("Correct! Solar photovoltaic modules produce electrical energy.")
        else:
            st.error("Try again. Photovoltaic modules produce electrical energy.")

# -------------------- ADMIN DASHBOARD --------------------
elif page == "Admin Dashboard":
    st.title("🧑‍💼 Admin Dashboard")
    st.subheader("Enquiry and project request management")
    st.caption("Prototype administration page. Add authentication before exposing this dashboard publicly.")
    with st.form("enquiry_form", clear_on_submit=True):
        name = st.text_input("Applicant name")
        category = st.selectbox("Project category", ["Farmer Solar Pump", "Household Rooftop Solar", "Village Solar Plant", "Small Business Solar"])
        location = st.text_input("Village / location")
        district = st.text_input("District")
        phone = st.text_input("Contact number")
        submitted = st.form_submit_button("Save enquiry")
    if submitted:
        if not name.strip() or not location.strip() or not phone.strip():
            st.error("Applicant name, location and contact number are required.")
        else:
            save_enquiry(name.strip(), category, location.strip(), district.strip(), phone.strip())
            st.success("Enquiry saved permanently in the SQLite database.")

    st.divider()
    enquiries = get_enquiries()
    total = len(enquiries)
    pending = sum(1 for item in enquiries if item["status"] == "Pending")
    approved = sum(1 for item in enquiries if item["status"] == "Approved")
    rejected = sum(1 for item in enquiries if item["status"] == "Rejected")
    a, b, c, d = st.columns(4)
    a.metric("Total enquiries", total)
    b.metric("Pending", pending)
    c.metric("Approved", approved)
    d.metric("Rejected", rejected)

    st.subheader("Enquiry records")
    if not enquiries:
        st.info("No enquiries saved yet.")
    else:
        for item in enquiries:
            with st.expander(f"#{item['id']} — {item['applicant_name']} | {item['category']}"):
                st.write(f"Location: {item['village']}, {item['district']}")
                st.write(f"Contact: {item['phone']}")
                new_status = st.selectbox(
                    "Status",
                    ["Pending", "Approved", "Rejected"],
                    index=["Pending", "Approved", "Rejected"].index(item["status"]),
                    key=f"enquiry_status_{item['id']}",
                )
                if st.button("Update status", key=f"update_enquiry_{item['id']}"):
                    update_enquiry_status(item["id"], new_status)
                    st.success("Status updated. Refreshing records...")
                    st.rerun()

    st.divider()
    st.subheader("Saved DPR requests")
    dpr_rows = get_dpr_requests()
    if not dpr_rows:
        st.info("No DPR requests saved yet.")
    else:
        st.dataframe(dpr_rows, use_container_width=True, hide_index=True)

st.sidebar.caption("Surya Saathi • Preliminary planning tool")
