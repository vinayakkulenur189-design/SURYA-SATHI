import streamlit as st
import math

def render():
    st.title("🌾 Farmer Zone")
    st.subheader("Solar irrigation pump planner")
    st.write("Estimate the solar power required for an agricultural water pump.")

    with st.form("farmer_pump_form"):
        pump_power = st.number_input("Water pump power (kW)", 0.5, 100.0, 3.0, 0.5)
        hours = st.number_input("Daily pump operating hours", 1, 20, 6)
        sunlight = st.number_input("Peak sun hours per day", 1.0, 8.0, 5.0, 0.5)
        performance = st.slider("System performance ratio", 0.50, 0.90, 0.75, 0.05)
        panel_watt = st.selectbox("Solar panel rating (W)", [400, 450, 500, 550, 600], index=3)
        submitted = st.form_submit_button("Calculate solar requirement")

    if submitted:
        daily_energy = pump_power * hours
        capacity = daily_energy / (sunlight * performance)
        panel_count = math.ceil(capacity * 1000 / panel_watt)

        st.success("Preliminary solar requirement calculated.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Daily energy", f"{daily_energy:.2f} kWh")
        c2.metric("Estimated PV capacity", f"{capacity:.2f} kWp")
        c3.metric(f"{panel_watt} W panels", f"{panel_count}")

        st.info(
            "This is an energy-based preliminary estimate. Final pump-system design "
            "must consider total dynamic head, required water flow, pump efficiency, "
            "motor starting characteristics, controller/inverter compatibility, "
            "seasonal water demand and site conditions. Confirm with a qualified designer."
        )
