import streamlit as st
import pandas as pd
import sqlite3

# Connect to the database
conn = sqlite3.connect("food_waste.db")

# App title
st.title("Local Food Wastage Management System")
st.write("Welcome! Explore food donations and claims.")

st.markdown("---")

# ---------------- Query 1 ----------------
if st.button("1️⃣ Show Providers per City"):
    query = """
    SELECT city, COUNT(*) AS total_providers
    FROM providers
    GROUP BY city;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 2 ----------------
if st.button("2️⃣ Show Receivers per City"):
    query = """
    SELECT city, COUNT(*) AS total_receivers
    FROM receivers
    GROUP BY city;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 3 with Bar Chart ----------------
if st.button("3️⃣ Show Top Provider Types (Chart)"):
    query = """
    SELECT provider_type, SUM(quantity) AS total_food
    FROM food_listings
    GROUP BY provider_type
    ORDER BY total_food DESC;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)
    
    # Bar chart
    st.bar_chart(df.set_index('provider_type'))


# ---------------- Query 4: Provider Contact Info with Dropdown ----------------
st.subheader("4️⃣ Provider Contacts by City")

# Fetch all unique cities
cities = pd.read_sql("SELECT DISTINCT City FROM providers", conn)
city_list = cities['City'].tolist()

# Dropdown for city selection
selected_city = st.selectbox("Select a city", city_list)

if st.button("Show Providers in Selected City"):
    query = f"""
    SELECT Name, Contact, City
    FROM providers
    WHERE City = '{selected_city}';
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)



# ---------------- Query 5 ----------------
if st.button("5️⃣ Most Active Receivers"):
    query = """
    SELECT r.name, COUNT(c.claim_id) AS total_claims
    FROM claims c
    JOIN receivers r ON c.receiver_id = r.receiver_id
    GROUP BY r.name
    ORDER BY total_claims DESC;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 6 ----------------
if st.button("6️⃣ Total Food Available"):
    query = """
    SELECT SUM(quantity) AS total_food_available
    FROM food_listings;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 7 ----------------
if st.button("7️⃣ City with Most Food Listings"):
    query = """
    SELECT location AS city, COUNT(*) AS total_listings
    FROM food_listings
    GROUP BY location
    ORDER BY total_listings DESC
    LIMIT 1;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 8 ----------------
if st.button("8️⃣ Most Common Food Types"):
    query = """
    SELECT food_type, COUNT(*) AS total_listings
    FROM food_listings
    GROUP BY food_type
    ORDER BY total_listings DESC;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 9 ----------------
if st.button("9️⃣ Claims per Food Item"):
    query = """
    SELECT f.food_name, COUNT(c.claim_id) AS total_claims
    FROM claims c
    JOIN food_listings f ON c.food_id = f.food_id
    GROUP BY f.food_name
    ORDER BY total_claims DESC;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 10 ----------------
if st.button("🔟 Provider with Highest Successful Claims"):
    query = """
    SELECT p.name AS provider_name, COUNT(c.claim_id) AS completed_claims
    FROM claims c
    JOIN food_listings f ON c.food_id = f.food_id
    JOIN providers p ON f.provider_id = p.provider_id
    WHERE c.status = 'Completed'
    GROUP BY p.name
    ORDER BY completed_claims DESC
    LIMIT 1;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 11 ----------------
if st.button("1️⃣1️⃣ Percentage of Claims by Status"):
    query = """
    SELECT status,
           ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS percentage
    FROM claims
    GROUP BY status;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 12 ----------------
if st.button("1️⃣2️⃣ Average Quantity Claimed per Receiver"):
    query = """
    SELECT ROUND(AVG(total_quantity), 2) AS avg_quantity_per_receiver
    FROM (
        SELECT r.receiver_id, SUM(f.quantity) AS total_quantity
        FROM claims c
        JOIN receivers r ON c.receiver_id = r.receiver_id
        JOIN food_listings f ON c.food_id = f.food_id
        GROUP BY r.receiver_id
    ) AS receiver_totals;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 13: Most Claimed Meal Type with Dropdown ----------------
st.subheader("1️⃣3️⃣ Claims by Meal Type")

# Fetch unique meal types
meal_types = pd.read_sql("SELECT DISTINCT Meal_Type FROM food_listings", conn)
meal_list = meal_types['Meal_Type'].tolist()  # <- Use exact column name

selected_meal = st.selectbox("Select a Meal Type", meal_list)

if st.button("Show Claims for Selected Meal"):
    query = f"""
    SELECT f.Meal_Type, COUNT(c.Claim_ID) AS total_claims
    FROM claims c
    JOIN food_listings f ON c.Food_ID = f.Food_ID
    WHERE f.Meal_Type = '{selected_meal}'
    GROUP BY f.Meal_Type;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)


# ---------------- Query 14 ----------------
if st.button("1️⃣4️⃣ Total Food Donated per Provider"):
    query = """
    SELECT p.name AS provider_name, SUM(f.quantity) AS total_donated
    FROM food_listings f
    JOIN providers p ON f.provider_id = p.provider_id
    GROUP BY p.name
    ORDER BY total_donated DESC;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------------- Query 15 ----------------
if st.button("1️⃣5️⃣ Top 10 Active Receivers per City"):
    query = """
    SELECT r.city, r.name AS receiver_name, COUNT(c.claim_id) AS total_claims
    FROM claims c
    JOIN receivers r ON c.receiver_id = r.receiver_id
    GROUP BY r.city, r.name
    ORDER BY total_claims DESC
    LIMIT 10;
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

    # ---------------- CRUD Section ----------------
st.markdown("---")
st.subheader("⚡ Manage Food Listings (Add / Update / Delete)")

# Add Food Listing
food_name = st.text_input("Food Name")
quantity = st.number_input("Quantity", min_value=1)
expiry = st.date_input("Expiry Date")
provider_id = st.number_input("Provider ID", min_value=1)
food_type = st.selectbox("Food Type", ["Vegetarian", "Non-Vegetarian", "Vegan"])
meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snacks"])
location = st.text_input("City")

if st.button("Add Food Listing"):
    query = f"""
    INSERT INTO food_listings (food_name, quantity, expiry_date, provider_id, food_type, meal_type, location)
    VALUES ('{food_name}', {quantity}, '{expiry}', {provider_id}, '{food_type}', '{meal_type}', '{location}');
    """
    conn.execute(query)
    conn.commit()
    st.success("Food Listing Added Successfully!")