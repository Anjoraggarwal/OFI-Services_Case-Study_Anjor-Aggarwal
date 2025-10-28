import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="NexGen Fleet Manager | Advanced Analytics",
    page_icon="🚀",
    layout="wide"
)

# --- Helper Function for Downloads ---
@st.cache_data
def convert_df_to_csv(df):
    """Converts a DataFrame to a CSV string for downloading."""
    return df.to_csv(index=False).encode('utf-8')

# --- Data Loading and Caching ---
@st.cache_data
def load_data():
    """Loads all data files from the project's root directory and performs necessary merges and processing."""
    try:
        # Load all necessary datasets
        orders_df = pd.read_csv('orders.csv')
        fleet_df = pd.read_csv('vehicle_fleet.csv')
        performance_df = pd.read_csv('delivery_performance.csv')
        cost_df = pd.read_csv('cost_breakdown.csv')
        routes_df = pd.read_csv('routes_distance.csv')
        inventory_df = pd.read_csv('warehouse_inventory.csv')
        feedback_df = pd.read_csv('customer_feedback.csv')
    except FileNotFoundError as e:
        st.error(f"Error loading data file: {e}. Make sure all 7 CSV files are in the same folder as app.py.")
        return None, None, None, None, None, None, None

    # --- Data Processing and Feature Engineering ---
    category_weight_factors = {'Electronics': 0.05, 'Fashion': 0.1, 'Food & Beverage': 0.8, 'Healthcare': 0.2, 'Industrial': 1.2, 'Books': 0.3, 'Home Goods': 1.0}
    orders_df['Estimated_Weight_KG'] = orders_df.apply(lambda row: row['Order_Value_INR'] * category_weight_factors.get(row['Product_Category'], 0.5), axis=1).clip(upper=8000)
    orders_df['Special_Handling'] = orders_df['Special_Handling'].fillna('None')

    cost_df['Total_Cost'] = cost_df.drop('Order_ID', axis=1).sum(axis=1)
    
    full_data = orders_df.merge(performance_df, on='Order_ID', how='left')
    full_data = full_data.merge(routes_df, on='Order_ID', how='left')
    full_data = full_data.merge(cost_df[['Order_ID', 'Total_Cost']], on='Order_ID', how='left')
    
    # Calculate stock value for the new chart
    inventory_df['Stock_Value'] = inventory_df['Current_Stock_Units'] * inventory_df['Storage_Cost_per_Unit']


    return orders_df, fleet_df, inventory_df, feedback_df, full_data, cost_df, performance_df

# --- Main Application ---
st.title("🚀 NexGen Logistics: Advanced Fleet Command Center")
st.markdown("From high-level intelligence to ground-level decisions, optimize your entire logistics network.")

orders, fleet, inventory, feedback, full_data, costs, performance = load_data()

if orders is not None:
    tab1, tab2 = st.tabs(["📊 Logistics Intelligence Hub", "🤖 Dynamic Matching Engine"])

    with tab1:
        st.header("Logistics Intelligence Hub")
        st.markdown("An interactive overview of NexGen's operational landscape.")

        # --- Chart Row 1 ---
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Fleet Composition & Status")
            fig_sunburst = px.sunburst(fleet, path=['Vehicle_Type', 'Status'], title="<b>Interactive Fleet Breakdown</b>", color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_sunburst, use_container_width=True)
            st.download_button("📥 Download Fleet Data", convert_df_to_csv(fleet), "fleet_data.csv", "text/csv")
        
        with col2:
            st.subheader("Warehouse Inventory Value")
            # --- NEW WAREHOUSE INVENTORY TREEMAP ---
            fig_treemap = px.treemap(
                inventory,
                path=[px.Constant("All Warehouses"), 'Location', 'Product_Category'],
                values='Stock_Value',
                title="<b>Inventory Value (INR) by Location & Category</b>",
                hover_data=['Current_Stock_Units'],
                color='Location',
                color_discrete_map={'(?)':'#1f77b4', 'Mumbai':'#ff7f0e', 'Delhi':'#2ca02c', 'Bangalore':'#d62728', 'Chennai':'#9467bd', 'Kolkata':'#8c564b'}
            )
            st.plotly_chart(fig_treemap, use_container_width=True)
            st.download_button("📥 Download Inventory Data", convert_df_to_csv(inventory), "inventory_data.csv", "text/csv")

        st.divider()
        # --- Chart Row 2 ---
        col3, col4 = st.columns(2)
        with col3:
            st.subheader("Order Volume by Category")
            category_counts = full_data['Product_Category'].value_counts()
            fig_bar = px.bar(category_counts, y=category_counts.index, x=category_counts.values, orientation='h', title="<b>Order Distribution by Product Category</b>", labels={'x': 'Number of Orders', 'y': ''})
            fig_bar.update_layout(yaxis=dict(categoryorder='total ascending'))
            st.plotly_chart(fig_bar, use_container_width=True)
            st.download_button("📥 Download Order Category Data", convert_df_to_csv(category_counts.reset_index()), "order_by_category.csv", "text/csv")

        with col4:
            st.subheader("Customer Satisfaction Snapshot")
            feedback_counts = feedback['Rating'].value_counts().rename_axis('Rating').reset_index(name='Count')
            fig_funnel = px.funnel(feedback_counts, x='Count', y='Rating', title="<b>Customer Feedback Ratings Funnel</b>", orientation='h')
            fig_funnel.update_layout(yaxis=dict(categoryorder='total ascending'))
            st.plotly_chart(fig_funnel, use_container_width=True)
            st.download_button("📥 Download Feedback Data", convert_df_to_csv(feedback), "customer_feedback.csv", "text/csv")

    with tab2:
        st.header("Dynamic Matching Engine")
        st.markdown("Select an order to find the most suitable vehicle, with a transparent breakdown of the recommendation.")

        col_select, col_reason = st.columns([1, 2])
        with col_select:
            order_id = st.selectbox("Select an Order ID to Match:", options=orders['Order_ID'].unique(), key="matching_order_id")

        with col_reason:
            with st.expander("How does the matching work?", expanded=False):
                st.info("""
                Our algorithm scores each available vehicle based on three key pillars:
                - **Cost-Effectiveness (50%):** Prioritizes vehicles with lower estimated fuel costs for the route.
                - **Eco-Friendliness (30%):** Favors vehicles with lower CO2 emissions per kilometer.
                - **Proximity (20%):** Gives a bonus to vehicles already located at the order's origin city.
                Only vehicles that meet the order's capacity and special handling needs are considered.
                """)

        if st.button("🚀 Find Best Vehicle"):
            selected_order = orders[orders['Order_ID'] == order_id].iloc[0]
            
            feasible_fleet = fleet[fleet['Status'] == 'Available'].copy()
            if selected_order['Special_Handling'] == 'Temperature_Controlled':
                feasible_fleet = feasible_fleet[feasible_fleet['Vehicle_Type'] == 'Refrigerated']
            feasible_fleet = feasible_fleet[feasible_fleet['Capacity_KG'] >= selected_order['Estimated_Weight_KG']]

            if feasible_fleet.empty:
                st.error("No available vehicles meet the basic requirements (capacity, type) for this order.")
            else:
                scores = []
                for _, vehicle in feasible_fleet.iterrows():
                    components = {}
                    try:
                        route_info = full_data[full_data['Order_ID'] == order_id].iloc[0]
                        fuel_cost = (route_info['Distance_KM'] / vehicle['Fuel_Efficiency_KM_per_L']) * 95
                        components['cost_score'] = max(0, (1 - (min(fuel_cost, 20000) / 20000)) * 0.5)
                        components['Est. Fuel Cost (INR)'] = f"{fuel_cost:.2f}"
                    except (IndexError, ZeroDivisionError, TypeError, ValueError):
                        components['cost_score'] = 0.25
                        components['Est. Fuel Cost (INR)'] = "N/A"

                    if vehicle['Current_Location'] == selected_order['Origin']:
                        components['proximity_score'] = 0.20
                        components['Proximity'] = "At Origin"
                    else:
                        components['proximity_score'] = 0.05
                        components['Proximity'] = f"Not at Origin ({vehicle['Current_Location']})"
                    
                    eco_score = max(0, (1 - vehicle['CO2_Emissions_Kg_per_KM'])) * 0.3
                    components['eco_score'] = eco_score
                    components['CO2 (kg/km)'] = f"{vehicle['CO2_Emissions_Kg_per_KM']:.2f}"

                    final_score = components['cost_score'] + components['proximity_score'] + components['eco_score']
                    
                    scores.append({'Vehicle_ID': vehicle['Vehicle_ID'], 'Vehicle_Type': vehicle['Vehicle_Type'], 'Final_Score': final_score, 'Score_Components': components})

                if scores:
                    results_df = pd.DataFrame(scores).sort_values('Final_Score', ascending=False).reset_index(drop=True)
                    st.subheader("🏆 Top Recommendation")
                    best_vehicle_series = results_df.iloc[0]
                    
                    st.markdown("#### Reasoning Breakdown for Top Vehicle")
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Vehicle ID", best_vehicle_series['Vehicle_ID'])
                    c2.metric("Final Score", f"{best_vehicle_series['Final_Score']:.2%}")
                    c3.metric("Cost Score", f"{best_vehicle_series['Score_Components']['cost_score']:.2%}", help="Based on estimated fuel cost.")
                    c4.metric("Eco Score", f"{best_vehicle_series['Score_Components']['eco_score']:.2%}", help="Based on CO2 emissions.")

                    st.success(f"**Justification:** Vehicle **{best_vehicle_series['Vehicle_ID']}** is the best match. It provides an optimal balance of cost-efficiency and low environmental impact, while also being positioned favorably for this specific order.")

                    st.subheader("Full Ranking of Feasible Vehicles")
                    display_df = results_df.copy()
                    score_details = pd.json_normalize(display_df['Score_Components'])
                    final_display = pd.concat([display_df.drop(columns=['Score_Components']), score_details], axis=1)
                    st.dataframe(final_display)
                    st.download_button("📥 Download Recommendations", convert_df_to_csv(final_display), f"recs_{order_id}.csv", "text/csv")
