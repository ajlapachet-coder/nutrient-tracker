import os
import pandas as pd
import streamlit as st

# importing all the tools ill need

base_dir = os.path.dirname(__file__)

data_folder = os.path.join(base_dir, "..", "Aidan_Lapachet_Data")

# making sure my app can access my data

csv_files = [
    "FOOD-DATA-GROUP1.csv",
    "FOOD-DATA-GROUP2.csv",
    "FOOD-DATA-GROUP3.csv",
    "FOOD-DATA-GROUP4.csv",
    "FOOD-DATA-GROUP5.csv"
]

file_paths = [os.path.join(data_folder, file) for file in csv_files]

df = pd.concat([pd.read_csv(file) for file in file_paths], ignore_index=True)

# functionally combining my data files into one

df = df.drop_duplicates()

# making sure there are no duplicates

daily_limits = {
    "Calories": (1800, 2200),          
    "Fat (g)": (44, 78),               
    "Saturated Fat (g)": (0, 20),      
    "Carbs (g)": (225, 325),           
    "Sugar (g)": (0, 50),              
    "Protein (g)": (50, 150),          
    "Fiber (g)": (28, 38),             
    "Cholesterol (mg)": (0, 300),      
    "Sodium (mg)": (0, 2300)           
}

# setting up my daily limits variable to be used to show if user is outside of typical health guidlines

if "food_log" not in st.session_state:
    st.session_state.food_log = []

# a place where food added to the log will be stored

st.set_page_config(
    page_title="Nutrition Tracker",
    page_icon="🍎",
    layout="wide"
)

# some small customization 

st.title("Daily Nutrition Tracker")

st.write(
    "Track your daily food intake and see how it compares to recommended nutritional ranges. "
    "Add foods, monitor totals, and get feedback on whether your intake is too low, too high, or within a healthy range."
)

# title and description for the app

food_list = df["food"].dropna().unique()

selected_food = st.selectbox("Choose a food:", food_list)

# creating my search functionality 

servings = st.number_input("How many servings?", min_value=0.5, value=1.0, step=0.5)

# letting users pick the number of servings

food_data = df[df["food"] == selected_food].iloc[0]

# showing the data I want to display for the chosen food

if st.button("Add Food"):
    st.session_state.food_log.append({
        "Food": selected_food,
        "Servings": servings,
        "Calories": int(food_data["Caloric Value"] * servings),
        "Fat (g)": round(float(food_data["Fat"] * servings), 1),
        "Saturated Fat (g)": round(float(food_data["Saturated Fats"] * servings), 1),
        "Carbs (g)": round(float(food_data["Carbohydrates"] * servings), 1),
        "Sugar (g)": round(float(food_data["Sugars"] * servings), 1),
        "Protein (g)": round(float(food_data["Protein"] * servings), 1),
        "Fiber (g)": round(float(food_data["Dietary Fiber"] * servings), 1),
        "Cholesterol (mg)": round(float(food_data["Cholesterol"] * servings), 1),
        "Sodium (mg)": round(float(food_data["Sodium"] * servings), 1)
    })

# making button that allows the user to add food to the log

if st.session_state.food_log:
    st.subheader("Daily Food Log")
    log_df = pd.DataFrame(st.session_state.food_log)
    st.dataframe(log_df, width='stretch')

# showing the added food 

if st.session_state.food_log:
    st.subheader("Remove an Item")

    
    options = [
        f"{item['Food']} ({item['Servings']} servings)"
        for item in st.session_state.food_log
    ]

    selected_index = st.selectbox("Select item to remove:", range(len(options)), format_func=lambda i: options[i])

    if st.button("Remove Selected Item"):
        st.session_state.food_log.pop(selected_index)
        st.rerun()

# adding the ability to delete items off of the log

    if st.button("Clear Daily Log"):
        st.session_state.food_log = []
        st.rerun()
    

# adding a button to reset the log

if st.session_state.food_log:
    totals = {
    "Calories": int(log_df["Calories"].sum()),
    "Fat (g)": round(float(log_df["Fat (g)"].sum()), 1),
    "Saturated Fat (g)": round(float(log_df["Saturated Fat (g)"].sum()), 1),
    "Carbs (g)": round(float(log_df["Carbs (g)"].sum()), 1),
    "Sugar (g)": round(float(log_df["Sugar (g)"].sum()), 1),
    "Protein (g)": round(float(log_df["Protein (g)"].sum()), 1),
    "Fiber (g)": round(float(log_df["Fiber (g)"].sum()), 1),
    "Cholesterol (mg)": round(float(log_df["Cholesterol (mg)"].sum()), 1),
    "Sodium (mg)": round(float(log_df["Sodium (mg)"].sum()), 1)
}

    st.subheader("Daily Totals")

    
    macros = ["Calories", "Protein (g)", "Carbs (g)", "Fat (g)"]
    others = [key for key in totals.keys() if key not in macros]


    st.markdown("### Macros")
    macro_cols = st.columns(len(macros))

    for col, key in zip(macro_cols, macros):
        col.metric(label=key, value=totals[key])


    st.markdown("### Other Nutrients")
    other_cols = st.columns(len(others))

    for col, key in zip(other_cols, others):
        col.metric(label=key, value=totals[key])

# adding up and showing the combined values of each food

    st.subheader("Nutrition Feedback")

    too_low = []
    too_high = []
    good = []

    for nutrient, total in totals.items():
        lower_limit, upper_limit = daily_limits[nutrient]

        if total < lower_limit:
            too_low.append((nutrient, total, lower_limit, upper_limit))
        elif total > upper_limit:
            too_high.append((nutrient, total, lower_limit, upper_limit))
        else:
            good.append((nutrient, total))

    if too_high:
        st.error("Too High")
        for nutrient, total, low, high in too_high:
            st.write(f"{nutrient}: {total} (limit: {high})")

    if too_low:
        st.warning("Too Low")
        for nutrient, total, low, high in too_low:
            st.write(f"{nutrient}: {total} (recommended: {low}–{high})")

    if good:
        st.success("Within Range")
        for nutrient, total in good:
            st.write(f"{nutrient}: {total}")

# adding a warning system that indicates if any nutrient intake value is too low or too high

    st.subheader("Progress Toward Minimum Target")

    progress_nutrients = ["Calories", "Protein (g)", "Carbs (g)", "Fat (g)", "Fiber (g)"]

    for nutrient in progress_nutrients:
        total = totals[nutrient]
        lower, upper = daily_limits[nutrient]

        progress = min(total / lower, 1.0)

        if total < lower:
            status = "Below recommended range"
        elif total > upper:
            status = "Above recommended range"
        else:
            status = "Within recommended range"

        st.write(f"{nutrient}: {total} / {lower} | {status}")
        st.progress(progress)

# added a progress bar that shows how close the user is to meeting the minimum recommended nutrients

else:
    st.info(
    "No foods added yet.\n\n"
    "To get started:\n"
    "1. Select a food from the dropdown\n"
    "2. Choose the number of servings\n"
    "3. Click 'Add Food'\n\n"
    "Your daily totals and nutrition feedback will appear here."
)

# text that will show up when no food is added







