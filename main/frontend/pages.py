import requests
import plotly.express as px
from .helpers import *

# ----------------- Page Builders (2x2 each) -----------------
def build_page(df, page_label: str):
    """
    Returns:
      plot1, plot2, plot3, plot4, matrix_lines(list[str])
    """
    # Page 1: Demographics - Mixed chart types
    if page_label == "Page 1 • Demographics":
        # 1,1 Gender - Donut chart
        fig1_name = "Gender Distribution"
        plot1_type = "Donut Chart"
        gender_counts = df["Gender"].value_counts()
        fig1 = px.pie(values=gender_counts.values, names=gender_counts.index, 
                      title=f"{plot1_type}: {fig1_name}", hole=0.4)
        data1 = top_counts(df["Gender"])

        # 1,2 Age vs Monthly Charge - Scatter plot
        fig2_name = "Age vs Monthly Charge"
        plot2_type = "Scatter Plot"
        fig2 = px.scatter(df, x="Age", y="Monthly Charge", 
                          color="Customer Status",
                          title=f"{plot2_type}: {fig2_name}",
                          hover_data=["Tenure in Months"])
        data2 = {
            "age_summary": numeric_summary(df["Age"]),
            "charge_summary": numeric_summary(df["Monthly Charge"])
        }

        # 2,1 Dependents vs Age - Box plot
        fig3_name = "Age Distribution by Number of Dependents"
        plot3_type = "Box Plot"
        fig3 = px.box(df, x="Number of Dependents", y="Age", 
                      title=f"{plot3_type}: {fig3_name}",
                      color="Number of Dependents")
        data3 = df.groupby("Number of Dependents")["Age"].agg(['mean', 'median', 'std']).to_dict('index')

        # 2,2 Monthly Charge Distribution - Violin plot
        fig4_name = "Monthly Charge Distribution by Marriage Status"
        plot4_type = "Violin Plot"
        fig4 = px.violin(df, x="Married", y="Monthly Charge", 
                         title=f"{plot4_type}: {fig4_name}",
                         box=True, color="Married")
        data4 = df.groupby("Married")["Monthly Charge"].agg(['mean', 'median', 'std']).to_dict('index')

    # Page 2: Geography & Tenure - Geographic and time series
    elif page_label == "Page 2 • Geography & Tenure":
        # 1,1 Geographic heatmap
        fig1_name = "Customer Density Heatmap"
        plot1_type = "Density Heatmap"
        fig1 = px.density_heatmap(df, x="Longitude", y="Latitude", 
                                  title=f"{plot1_type}: {fig1_name}",
                                  marginal_x="histogram", marginal_y="histogram")
        data1 = {
            "lat_summary": numeric_summary(df["Latitude"]),
            "lon_summary": numeric_summary(df["Longitude"]),
        }

        # 1,2 Tenure trend by Customer Status - Line chart
        fig2_name = "Average Tenure by Customer Status"
        plot2_type = "Bar Chart"
        tenure_by_status = df.groupby("Customer Status")["Tenure in Months"].mean().reset_index()
        fig2 = px.bar(tenure_by_status, x="Customer Status", y="Tenure in Months",
                      title=f"{plot2_type}: {fig2_name}", color="Customer Status")
        data2 = tenure_by_status.set_index("Customer Status").to_dict()["Tenure in Months"]

        # 2,1 Tenure Distribution - Histogram with KDE
        fig3_name = "Tenure Distribution"
        plot3_type = "Histogram"
        fig3 = px.histogram(df, x="Tenure in Months", nbins=30, 
                            title=f"{plot3_type}: {fig3_name}",
                            marginal="box")
        data3 = numeric_summary(df["Tenure in Months"])

        # 2,2 City analysis - Horizontal bar
        fig4_name = "Top 15 Cities by Average Revenue"
        plot4_type = "Horizontal Bar"
        city_revenue = df.groupby("City")["Total Revenue"].mean().sort_values(ascending=False).head(15).reset_index()
        fig4 = px.bar(city_revenue, x="Total Revenue", y="City", 
                      title=f"{plot4_type}: {fig4_name}",
                      orientation='h', color="Total Revenue")
        data4 = city_revenue.set_index("City").to_dict()["Total Revenue"]

    # Page 3: Core Services - Service adoption patterns
    elif page_label == "Page 3 • Core Services":
        # 1,1 Service adoption sunburst
        fig1_name = "Service Adoption Pattern"
        plot1_type = "Sunburst Chart"
        # Create hierarchical data for sunburst
        service_data = df.groupby(["Phone Service", "Internet Service", "Multiple Lines"]).size().reset_index(name='count')
        fig1 = px.sunburst(service_data, path=["Phone Service", "Internet Service", "Multiple Lines"], 
                           values='count', title=f"{plot1_type}: {fig1_name}")
        data1 = top_counts(df["Phone Service"])

        # 1,2 Internet Speed vs Usage - Scatter
        fig2_name = "Internet Type vs Monthly GB Download"
        plot2_type = "Box Plot"
        fig2 = px.box(df, x="Internet Type", y="Avg Monthly GB Download", 
                      title=f"{plot2_type}: {fig2_name}",
                      color="Internet Type")
        data2 = df.groupby("Internet Type")["Avg Monthly GB Download"].agg(['mean', 'median']).to_dict('index')

        # 2,1 Service correlation heatmap
        fig3_name = "Long Distance Charges by Phone Service"
        plot3_type = "Violin Plot"
        fig3 = px.violin(df, x="Phone Service", y="Avg Monthly Long Distance Charges",
                         title=f"{plot3_type}: {fig3_name}",
                         box=True, color="Phone Service")
        data3 = df.groupby("Phone Service")["Avg Monthly Long Distance Charges"].agg(['mean', 'median']).to_dict('index')

        # 2,2 Data usage patterns
        fig4_name = "Data Usage by Internet Service"
        plot4_type = "Strip Plot"
        fig4 = px.strip(df, x="Internet Service", y="Avg Monthly GB Download",
                        title=f"{plot4_type}: {fig4_name}",
                        color="Unlimited Data")
        data4 = top_counts(df["Internet Service"])

    # Page 4: Security & Support - Feature adoption analysis
    elif page_label == "Page 4 • Security & Support":
        # 1,1 Security services treemap
        fig1_name = "Security Services Adoption"
        plot1_type = "Treemap"
        security_cols = ["Online Security", "Online Backup", "Device Protection Plan", "Premium Tech Support"]
        security_counts = []
        for col in security_cols:
            counts = df[col].value_counts()
            for value, count in counts.items():
                security_counts.append({"Service": col, "Status": value, "Count": count})
        security_df = pd.DataFrame(security_counts)
        fig1 = px.treemap(security_df, path=["Service", "Status"], values="Count",
                          title=f"{plot1_type}: {fig1_name}")
        data1 = top_counts(df["Online Security"])

        # 1,2 Support service vs charges
        fig2_name = "Premium Tech Support vs Monthly Charges"
        plot2_type = "Box Plot"
        fig2 = px.box(df, x="Premium Tech Support", y="Monthly Charge",
                      title=f"{plot2_type}: {fig2_name}",
                      color="Premium Tech Support")
        data2 = df.groupby("Premium Tech Support")["Monthly Charge"].agg(['mean', 'median']).to_dict('index')

        # 2,1 Security adoption by tenure
        fig3_name = "Security Service Adoption by Tenure"
        plot3_type = "Scatter Plot"
        fig3 = px.scatter(df, x="Tenure in Months", y="Monthly Charge",
                          color="Online Security", size="Total Revenue",
                          title=f"{plot3_type}: {fig3_name}")
        data3 = top_counts(df["Device Protection Plan"])

        # 2,2 Backup vs Protection correlation
        fig4_name = "Backup and Protection Services"
        plot4_type = "Parallel Categories"
        fig4 = px.parallel_categories(df[["Online Backup", "Device Protection Plan", "Customer Status"]],
                                      title=f"{plot4_type}: {fig4_name}")
        data4 = top_counts(df["Premium Tech Support"])

    # Page 5: Streaming & Data - Entertainment patterns
    elif page_label == "Page 5 • Streaming & Data":
        # 1,1 Streaming services radar/polar
        fig1_name = "Streaming Services Distribution"
        plot1_type = "Stacked Bar"
        streaming_cols = ["Streaming TV", "Streaming Movies", "Streaming Music"]
        streaming_summary = df[streaming_cols + ["Customer Status"]].melt(
            id_vars=["Customer Status"], var_name="Service", value_name="Status")
        streaming_counts = streaming_summary.groupby(["Service", "Status"]).size().reset_index(name="Count")
        fig1 = px.bar(streaming_counts, x="Service", y="Count", color="Status",
                      title=f"{plot1_type}: {fig1_name}")
        data1 = top_counts(df["Streaming TV"])

        # 1,2 Data usage vs streaming
        fig2_name = "Data Usage vs Streaming Services"
        plot2_type = "Scatter Plot"
        df_temp = df.copy()
        df_temp['Streaming_Count'] = (df_temp[streaming_cols] == 'Yes').sum(axis=1)
        df_temp["Monthly Charge"] = df_temp["Monthly Charge"].clip(lower=1)
        fig2 = px.scatter(df_temp, x="Streaming_Count", y="Avg Monthly GB Download",
                          color="Unlimited Data", size="Monthly Charge",
                          title=f"{plot2_type}: {fig2_name}")
        data2 = df_temp.groupby("Streaming_Count")["Avg Monthly GB Download"].mean().to_dict()

        # 2,1 Unlimited data impact
        fig3_name = "Data Charges by Unlimited Data Plan"
        plot3_type = "Violin Plot"
        fig3 = px.violin(df, x="Unlimited Data", y="Total Extra Data Charges",
                         title=f"{plot3_type}: {fig3_name}",
                         box=True, color="Unlimited Data")
        data3 = df.groupby("Unlimited Data")["Total Extra Data Charges"].agg(['mean', 'sum']).to_dict('index')

        # 2,2 Entertainment spend analysis
        fig4_name = "Monthly Charge Distribution by Streaming TV"
        plot4_type = "Ridge Plot (Violin)"
        fig4 = px.violin(df, x="Streaming TV", y="Monthly Charge",
                         title=f"{plot4_type}: {fig4_name}",
                         color="Streaming Movies", box=True)
        data4 = top_counts(df["Unlimited Data"])

    # Page 6: Billing & Status - Financial analysis
    elif page_label == "Page 6 • Billing & Status":
        # 1,1 Revenue waterfall (using bar for now)
        fig1_name = "Revenue Components"
        plot1_type = "Stacked Bar"
        revenue_data = df[["Monthly Charge", "Total Extra Data Charges", "Total Long Distance Charges", "Contract"]].copy()
        revenue_melted = revenue_data.melt(id_vars=["Contract"], 
                                           value_vars=["Monthly Charge", "Total Extra Data Charges", "Total Long Distance Charges"],
                                           var_name="Charge_Type", value_name="Amount")
        revenue_summary = revenue_melted.groupby(["Contract", "Charge_Type"])["Amount"].mean().reset_index()
        fig1 = px.bar(revenue_summary, x="Contract", y="Amount", color="Charge_Type",
                      title=f"{plot1_type}: {fig1_name}")
        data1 = top_counts(df["Contract"])

        # 1,2 Payment method trends
        fig2_name = "Average Total Revenue by Payment Method"
        plot2_type = "Funnel Chart"
        payment_revenue = df.groupby("Payment Method")["Total Revenue"].mean().sort_values(ascending=False).reset_index()
        fig2 = px.bar(payment_revenue, x="Payment Method", y="Total Revenue",
                      title=f"Bar Chart: {fig2_name}", color="Total Revenue")
        fig2.update_xaxes(tickangle=45)
        data2 = payment_revenue.set_index("Payment Method").to_dict()["Total Revenue"]

        # 2,1 Charges vs tenure relationship
        fig3_name = "Monthly Charges vs Tenure (by Status)"
        plot3_type = "Scatter Plot"
        fig3 = px.scatter(df, x="Tenure in Months", y="Monthly Charge",
                          color="Customer Status", size="Total Revenue",
                          title=f"{plot3_type}: {fig3_name}",
                          hover_data=["Contract"])
        data3 = numeric_summary(df["Monthly Charge"])

        # 2,2 Customer status analysis
        fig4_name = "Customer Status Financial Impact"
        plot4_type = "Box Plot"
        fig4 = px.box(df, x="Customer Status", y="Total Revenue",
                      title=f"{plot4_type}: {fig4_name}",
                      color="Customer Status")
        data4 = df.groupby("Customer Status")["Total Revenue"].agg(['mean', 'median', 'sum']).to_dict('index')

    else:
        # Fallback (shouldn't hit)
        fig1 = fig2 = fig3 = fig4 = px.scatter()
        plot1_type = plot2_type = plot3_type = plot4_type = "N/A"
        fig1_name = fig2_name = fig3_name = fig4_name = "N/A"
        data1 = data2 = data3 = data4 = {}

    # Matrix summary (2x2 cells) - now includes plot type
    figs_meta = [
        (1, 1, plot1_type, fig1_name, data1),
        (1, 2, plot2_type, fig2_name, data2),
        (2, 1, plot3_type, fig3_name, data3),
        (2, 2, plot4_type, fig4_name, data4),
    ]
    matrix_lines = to_matrix_lines(figs_meta)

    return fig1, fig2, fig3, fig4, matrix_lines

def chat_with_data(user_message, chat_history, page_label, matrix_lines):
    """
    Builds the messages list with user query + context, 
    sends it to the Flask backend, and updates chat history.
    """
    # Pack context data
    packed = "\n".join(matrix_lines)

    # Convert chat_history into OpenAI-style messages
    messages = [
        {"role": "system", "content": "You are a helpful assistant who can perform data analysis based on the context shared with you."},
    ]

    # Add previous turns
    for user, bot in chat_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": bot})

    # Add the new user message with context
    new_user_message = f"""
    The user is currently viewing a data dashboard with multiple pages 
    and needs help in understanding the problem.

    Please answer the query below:
    {user_message}

    Data Context for the visualization:
    {packed}
    """
    messages.append({"role": "user", "content": new_user_message})

    # Send request to backend
    api_endpoint = "http://localhost:5000/chat"
    print("MSG was sent")
    response = requests.post(api_endpoint, json={"messages": messages})
    print(response)

    bot_reply = response.json().get("response", "Sorry, I couldn't get a response.")

    # Update history
    chat_history.append((user_message, bot_reply))
    return "", chat_history


