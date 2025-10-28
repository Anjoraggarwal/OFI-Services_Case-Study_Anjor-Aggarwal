# Dynamic Fleet Management System for NexGen Logistics

This project is a Streamlit web application that serves as a Dynamic Fleet Management System. It provides data-driven insights into the current logistics operations of the Nextgen Logistics and then includes 
intelligent algorithm to match pending orders with the most suitable vehicle from the fleet.

# Business Impacts 
This system assists NexGen Logistics in enhancing its operations to:
* Lower Costs: By choosing the most cost-effective and fuel-efficient vehicle for every task.
* Increase Efficiency: Automates the complicated process of vehicle allocation.
* Promote Sustainability: Gives preference to cars with lower CO2 emissions.
* Enhance Customer Satisfaction: Guarantees special handling needs are fulfilled, which minimizes the possibility of damage to goods.

### Key Features:
* Operations Dashboard:Displays Key Performance Indicators (KPIs) such as cost distribution, delivery performance, and fleet status.
* Dynamic Matching Algorithm:Ranks available vehicles for an order on the basis of a weighted score of:
  * Cost-Effectiveness: Fuel and operational costs.
  * Compatibility: Vehicle type versus special handling requirements.
  *   Capacity: Order quantity vs. vehicle capacity.
  *   Eco-Friendliness: CO2 emissions per kilometer.
*   Interactive UI: Enables managers to choose an order and immediately view the best vehicle recommendation as well as the reasoning behind it.

## Installation & Setup

1.  **Clone the repository (or set up the folder manually):**
    ```
    git clone <your-repo-url>
    cd NEXTGEN_FLEET_MANAGER_Anjor Aggarwal
    ```

2.  **Create and activate a virtual environment:**
    ```
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # macOS/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```
    pip install -r requirements.txt
    ```

4.  **Place Data:** Ensure all company CSV files are located in a `data/` sub-directory.

## How to Run the Application

1.  Make sure your virtual environment is activated.
2.  Run the following command in your terminal:
    ```
    streamlit run app.py
    ```
3.  The application will open in your default web browser.

