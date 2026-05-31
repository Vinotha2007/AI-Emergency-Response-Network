import pandas as pd
import plotly.express as px

data = pd.read_csv("emergency_dataset.csv")

fig1 = px.histogram(
    data,
    x="Severity",
    title="Emergency Severity Distribution"
)

fig1.write_html("severity_dashboard.html")

fig2 = px.histogram(
    data,
    x="Emergency_Type",
    title="Emergency Types Distribution"
)

fig2.write_html("emergency_types_dashboard.html")

print("Dashboards created successfully!")