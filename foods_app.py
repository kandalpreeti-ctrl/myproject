import streamlit as st
import pandas as pd
import psycopg2

# Database connection (adjust parameters as needed)
conn = psycopg2.connect(
    host='localhost',
    user='postgres',
    password='12345',
    database='food_wastage1'
)
cursor = conn.cursor()

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Go to",
    [
        "Project Introduction",
        "View Tables",
        "CRUD Operations",
        "SQL Queries & Visualization",
        "Learner SQL Queries",
        "User Introduction"
    ]
)

# Project Introduction Page
if page == "Project Introduction":
    st.title(" Local Food Wastage Management System")
    st.write(
        """
        This project helps manage surplus food and reduce wastage 
        by connecting providers with receivers.

        - Providers: Restaurants, households and businesses list surpls food.
        - Receivers:NGOs and individuals claim availablefood.
        - Geolocation:helps locate nearby food.
        - SQL Analysis: Powerful insights using SQL queries.
        """
    )

# View Tables Page
elif page == "View Tables":
    st.title("Database Tables")
    st.write("Select")
    # Load data from CSV files
    providers = pd.read_csv("providers_data.csv")
    receivers = pd.read_csv("receivers_data.csv")
    food_listings = pd.read_csv("food_listings_data.csv")
    claims = pd.read_csv("claims_data.csv")

    tables = ["providers", "receivers", "food_listings", "claims"]
    selected_table = st.selectbox("Select Table", tables)

    # Show the selected table's data
    if selected_table == "providers":
        st.dataframe(providers)
    elif selected_table == "receivers":
        st.dataframe(receivers)
    elif selected_table == "food_listings":
        st.dataframe(food_listings)
    elif selected_table == "claims":
        st.dataframe(claims)

# CRUD Operations Page
elif page == "CRUD Operations":
    st.title("Manage Food Data")
    action = st.selectbox("choose an Action",["ADD","UPDATE","DELETE"])
    if action == "ADD":
        food_name = st.text_input("Food Name")
        quantity = st.number_input("Quantity", min_value=1)
        provider_id = st.number_input("Provider_ID", min_value=1)
        if st.button("Save Data"):
            cursor.execute(
                """
                INSERT INTO food_listings (Food_Name, Quantity, Provider_ID)
                VALUES (%s, %s, %s)
                """,
                (food_name, quantity, provider_id)
            )
            conn.commit()
            st.success("Food Data added successfully!")
    elif action == "UPDATE":
        food_id = st.number_input("Food ID to Update", min_value=1)
        new_quantity = st.number_input("New Quantity", min_value=1)
        if st.button("Update Data"):
            cursor.execute(
                """
                UPDATE food_listings SET Quantity = %s WHERE Food_ID = %s
                """,
                (new_quantity, food_id)
            )
            conn.commit()
            st.success("Food Data updated successfully!")
    elif action == "DELETE":
        food_id = st.number_input("Food ID to Delete", min_value=1)
        if st.button("Delete Data"):
            cursor.execute(
                """
                DELETE FROM food_listings WHERE Food_ID = %s
                """,
                (food_id,)
            )
            conn.commit()
            st.success("Food Data deleted successfully!")

# SQL Queries Page
elif page == "SQL Queries & Visualization":
    st.title(" SQL Analysis")
    st.write(" Choose a query")
    action = st.selectbox("Select Query", ["1Total Food Listings","2City with the Highest Number of Providers","3City with the Highest Number of Receivers","4Provider Type Contribution","5How many food providers and receivers are there in each city?","6Which receivers have claimed the most food?", "7What is the total quantity of food available from all providers?","8What are the most commonly available food types?","9How many food claims have been made for each food item?","10Which provider has had the highest number of successful food claims?","11What percentage of food claims are completed vs. pending vs. canceled?","12Which meal type (breakfast, lunch, dinner, snacks) is claimed the most?","13What is the total quantity of food donated by each provider?"])
    # Logic for different queries
    if action == "1Total Food Listings":
        query = """
            SELECT COUNT(*) FROM food_listings;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Total_Food_Listings"])
        st.dataframe(df)
    elif action == "2City with the Highest Number of Providers":
        query = """
            SELECT City, COUNT(*) AS Provider_Count
            FROM providers
            GROUP BY City
            ORDER BY Provider_Count DESC
            LIMIT 1;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["City", "Provider_Count"])
        st.dataframe(df)
    elif action == "3City with the Highest Number of Receivers":
        query = """
            SELECT City, COUNT(*) AS Receivers_Count
            FROM receivers
            GROUP BY City
            ORDER BY Receivers_Count DESC
            LIMIT 1;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["City", "Receivers_Count"])
        st.dataframe(df)
    elif action == "4Provider Type Contribution":
        query = """  
            SELECT 
            Provider_Type,
            COUNT(*) AS listing_count
            FROM 
            food_listings
            GROUP BY 
            Provider_Type
            ORDER BY 
            listing_count DESC;
        """

        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Provider_type", "listing_Count"])
        st.dataframe(df)
    elif action == "5How many food providers and receivers are there in each city?":
        query = """  
            SELECT 
            COALESCE(p.city, r.city) AS city,
            COUNT(DISTINCT p.Provider_ID) AS number_of_providers,
            COUNT(DISTINCT r.Receiver_ID) AS number_of_receivers
            FROM 
            providers p
            FULL OUTER JOIN 
            receivers r ON p.city = r.city
            GROUP BY 
            COALESCE(p.city, r.city)
            ORDER BY 
            city;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["city", "number_of_providers","number_of_receivers"])
        st.dataframe(df)
    elif action == "6Which receivers have claimed the most food?":
        query = """
            SELECT name 
            FROM receivers
            GROUP BY name
            ORDER BY name DESC
            LIMIT 1;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["name"])
        st.dataframe(df)
    elif action == "7What is the total quantity of food available from all providers?":
        query = """
            SELECT 
            COALESCE(SUM(quantity::numeric), 0) AS total_quantity
            FROM food_listings;
        """

        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["total_quantity"])
        st.dataframe(df)
    elif action == "8What are the most commonly available food types?":
        query = """
        SELECT 
        Food_Type, COUNT(*) AS total_listings
        FROM food_listings
        GROUP BY Food_Type
        ORDER BY total_listings DESC;
        """

        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Food_Type","total_listings"])
        st.dataframe(df)
    elif action == "9How many food claims have been made for each food item?":
        query = """
        SELECT 
        Food_Name, COUNT(*) AS total_claims
        FROM food_listings
        GROUP BY Food_Name
        ORDER BY total_claims DESC;
        """

        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Food_Name","total_claims"])
        st.dataframe(df)
    elif action == "10Which provider has had the highest number of successful food claims?":
        query = """
        SELECT 
        Name, COUNT(*) AS successful_claims
        FROM providers
        GROUP BY Name
        ORDER BY successful_claims DESC
        LIMIT 1;
        """

        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Name","successful_claims"])
        st.dataframe(df)
    elif action == "11What percentage of food claims are completed vs. pending vs. canceled?":
        query = """
            SELECT 
            status,
            ROUND( (COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims)), 2 ) AS percentage
            FROM claims
            GROUP BY status;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["Status","percentage"])
        st.dataframe(df)
    elif action == "12Which meal type (breakfast, lunch, dinner, snacks) is claimed the most?":
        query = """
            SELECT 
            meal_type, 
            COUNT(*) AS total_claims
            FROM food_listings
            GROUP BY meal_type
            ORDER BY total_claims DESC
            LIMIT 1;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["meal_type","total_claims"])
        st.dataframe(df)
    elif action == "13What is the total quantity of food donated by each provider?":
        query = """
            SELECT 
            provider_id, 
            COALESCE(SUM(quantity::numeric), 0) AS total_donated_quantity
            FROM food_listings
            GROUP BY provider_id
            ORDER BY total_donated_quantity DESC;
        """
        cursor.execute(query)
        result = cursor.fetchall()
        df = pd.DataFrame(result, columns=["provider_id","total_donated_quantity"])
        st.dataframe(df)
# Learner SQL Queries Page
elif page == "Learner SQL Queries":
    st.title("Learner SQL Queries")
    st.write("Practice writing SQL queries here. Enter a SELECT query below:")
    user_query = st.text_area("Write your SQL SELECT query:", "SELECT * FROM providers LIMIT 5;")
    if st.button("Run Query"):
        try:
            if user_query.strip().lower().startswith("select"):
                cursor.execute(user_query)
                result = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                df = pd.DataFrame(result, columns=columns)
                st.dataframe(df)
            else:
                st.warning("Only SELECT queries are allowed for safety.")
        except Exception as e:
            st.error(f"Error: {e}")
# User Introduction Page
elif page == "User Introduction":
    st.title("About The Creator")
    st.write("Name: Preeti")
    st.write("Role: Data Science specialist")

