import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd

st.set_page_config(page_title='Climate Greenhouse Designer', layout='wide')

# -----------------------------
# Sidebar Controls
# -----------------------------
st.sidebar.title('🌱 Greenhouse Designer')

length = st.sidebar.slider('Length (m)', 5, 50, 20)
width = st.sidebar.slider('Width (m)', 5, 30, 10)
height = st.sidebar.slider('Height (m)', 2, 15, 5)

solar_area = st.sidebar.slider('Solar Panel Area (m²)', 0, 500, 100)
wind_turbines = st.sidebar.slider('Wind Turbines', 0, 10, 2)
battery = st.sidebar.slider('Battery Capacity (kWh)', 0, 5000, 500)

sun_hours = st.sidebar.slider('Average Sun Hours/day', 1, 12, 6)
wind_speed = st.sidebar.slider('Average Wind Speed (m/s)', 1, 15, 7)

# -----------------------------
# Calculations
# -----------------------------
# Rough estimates
solar_power = solar_area * 0.2 * sun_hours  # kWh/day
wind_power = wind_turbines * (wind_speed ** 3) * 0.05  # kWh/day
total_daily = solar_power + wind_power
yearly_energy = total_daily * 365

# Assume grid emits 0.45 kg CO2 per kWh
co2_saved = yearly_energy * 0.45 / 1000  # tonnes

trees = int(co2_saved * 45)

# -----------------------------
# Layout
# -----------------------------
st.title('🌎 Interactive Climate Greenhouse Simulator')
st.write('Design a greenhouse and instantly see its environmental impact.')

col1, col2 = st.columns([2, 1])

# -----------------------------
# 3D Greenhouse
# -----------------------------
with col1:
    st.subheader('3D Greenhouse')

    x = [0, length, length, 0, 0, length, length, 0]
    y = [0, 0, width, width, 0, 0, width, width]
    z = [0, 0, 0, 0, height, height, height, height]

    edges = [
        (0,1),(1,2),(2,3),(3,0),
        (4,5),(5,6),(6,7),(7,4),
        (0,4),(1,5),(2,6),(3,7)
    ]

    fig = go.Figure()

    for e in edges:
        fig.add_trace(go.Scatter3d(
            x=[x[e[0]], x[e[1]]],
            y=[y[e[0]], y[e[1]]],
            z=[z[e[0]], z[e[1]]],
            mode='lines',
            line=dict(width=8)
        ))

    # Solar panels on roof
    if solar_area > 0:
        fig.add_trace(go.Mesh3d(
            x=[0, length, length, 0],
            y=[0, 0, width, width],
            z=[height, height, height, height],
            opacity=0.5
        ))

    # Wind turbines
    for i in range(wind_turbines):
        tx = (i + 1) * length / (wind_turbines + 1)
        fig.add_trace(go.Scatter3d(
            x=[tx, tx],
            y=[-3, -3],
            z=[0, 8],
            mode='lines',
            line=dict(width=6)
        ))

    fig.update_layout(
        scene=dict(
            xaxis_title='Length',
            yaxis_title='Width',
            zaxis_title='Height',
            aspectmode='data'
        ),
        height=650,
        margin=dict(l=0, r=0, b=0, t=30)
    )

    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Climate Impact Panel
# -----------------------------
with col2:
    st.subheader('Climate Impact')

    st.metric('☀️ Solar Energy/day', f'{solar_power:.1f} kWh')
    st.metric('🌬️ Wind Energy/day', f'{wind_power:.1f} kWh')
    st.metric('⚡ Total Energy/day', f'{total_daily:.1f} kWh')
    st.metric('🔋 Battery Capacity', f'{battery} kWh')

    st.divider()

    st.metric('📅 Yearly Energy', f'{yearly_energy:,.0f} kWh')
    st.metric('🌎 CO₂ Saved', f'{co2_saved:.1f} tonnes/year')
    st.metric('🌳 Equivalent Trees', f'{trees:,}')

    progress = min(co2_saved / 100, 1.0)
    st.progress(progress)

# -----------------------------
# Energy Over Time
# -----------------------------
st.subheader('Projected Energy Generation')

months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

variation = np.array([0.8,0.85,0.95,1.0,1.1,1.15,1.2,1.15,1.0,0.95,0.85,0.8])
monthly = yearly_energy / 12 * variation

df = pd.DataFrame({
    'Month': months,
    'Energy (kWh)': monthly
})

st.bar_chart(df.set_index('Month'))

# -----------------------------
# Climate Score
# -----------------------------
st.subheader('Sustainability Score')

score = (
    min(solar_area / 300, 1) * 40 +
    min(wind_turbines / 5, 1) * 30 +
    min(battery / 1000, 1) * 20 +
    min(length * width / 400, 1) * 10
)

st.metric('🏆 Sustainability Score', f'{score:.0f}/100')

if score < 30:
    st.error('Low sustainability')
elif score < 70:
    st.warning('Moderate sustainability')
else:
    st.success('Excellent sustainability')

# -----------------------------
# Download Report
# -----------------------------
report = f'''
GREENHOUSE CLIMATE REPORT

Dimensions:
Length: {length} m
Width: {width} m
Height: {height} m

Renewable Energy:
Solar area: {solar_area} m²
Wind turbines: {wind_turbines}
Battery: {battery} kWh

Results:
Daily energy: {total_daily:.1f} kWh
Yearly energy: {yearly_energy:,.0f} kWh
CO2 reduction: {co2_saved:.1f} tonnes/year
Equivalent trees: {trees:,}
Sustainability score: {score:.0f}/100
'''

st.download_button(
    '📄 Download Climate Report',
    report,
    file_name='greenhouse_report.txt'
)

st.caption('Built with Streamlit + Plotly for interactive climate simulations.')
