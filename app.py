import streamlit as st
import requests

# ------------------ CONFIG ------------------
API_KEY = "03ZobtA9T4GXpHe1qy5OXWD0B0l6263fXMG5apGO"

CAL_TARGET = 3000       # daily calorie target
PROTEIN_TARGET = 120    # daily protein target (grams)

st.set_page_config(
    page_title="Tracker",
    layout="centered"
)

# ------------------ INDIAN FOOD MAP ------------------
INDIAN_FOOD_MAP = {
    "roti": "whole wheat flatbread",
    "chapati": "whole wheat flatbread",
    "dal": "lentils cooked",
    "paneer": "paneer cheese",
    "curd": "plain yogurt",
    "dahi": "plain yogurt",
    "idli": "steamed rice cake",
    "dosa": "rice pancake",
    "poha": "flattened rice cooked",
    "upma": "semolina cooked",
    "rajma": "kidney beans cooked",
    "chole": "chickpeas cooked",
    "sabzi": "vegetable curry",
    "rice": "boiled white rice",
    "egg": "whole egg raw",
    "milk": "whole milk"
}

def normalize_food(food):
    return INDIAN_FOOD_MAP.get(food.lower(), food.lower())

# ------------------ API CALL (CACHED) ------------------
@st.cache_data(show_spinner=False)
def fetch_food_nutrition(food):
    url = "https://api.nal.usda.gov/fdc/v1/foods/search"
    params = {
        "query": food,
        "pageSize": 1,
        "api_key": API_KEY
    }

    try:
        res = requests.get(url, params=params, timeout=10).json()
    except:
        return None

    if "foods" not in res or not res["foods"]:
        return None

    nutrients = res["foods"][0].get("foodNutrients", [])

    data = {"protein":0, "carbs":0, "fat":0, "calories":0}

    for n in nutrients:
        name = n["nutrientName"].lower()
        val = n.get("value", 0)

        if "protein" in name:
            data["protein"] = val
        elif "carbohydrate" in name:
            data["carbs"] = val
        elif "total lipid" in name or "fat" in name:
            data["fat"] = val
        elif "energy" in name:
            data["calories"] = val

    return data   # values per 100g

# ------------------ UI ------------------
st.title("🥗 Personal Nutrition Calculator")
st.caption("Enter food name and grams (one per line)")

input_text = st.text_area(
    "Food & grams",
    height=180,
    placeholder="Example:\nroti 80\ndal 150\npaneer 100\nmilk 200"
)

if st.button("Calculate Nutrition"):
    total = {"protein":0, "carbs":0, "fat":0, "calories":0}
    errors = False

    for line in input_text.strip().split("\n"):
        if not line.strip():
            continue

        try:
            food, grams = line.rsplit(" ", 1)
            grams = float(grams)

            food_query = normalize_food(food)
            nutrition = fetch_food_nutrition(food_query)

            if nutrition is None:
                st.warning(f"Food not found: {food}")
                continue

            for k in total:
                total[k] += (nutrition[k] * grams) / 100

        except:
            st.error(f"Invalid format: {line}")
            errors = True

    if not errors:
        st.divider()
        st.subheader("Total Intake")

        col1, col2 = st.columns(2)
        col1.metric("Calories", f"{total['calories']:.0f} kcal")
        col2.metric("Protein", f"{total['protein']:.1f} g")

        col3, col4 = st.columns(2)
        col3.metric("Carbs", f"{total['carbs']:.1f} g")
        col4.metric("Fat", f"{total['fat']:.1f} g")

        st.divider()
        st.subheader("Daily Progress")

        st.progress(min(total["calories"] / CAL_TARGET, 1.0))
        st.write(f"Calories: {total['calories']:.0f} / {CAL_TARGET} kcal")

        st.progress(min(total["protein"] / PROTEIN_TARGET, 1.0))
        st.write(f"Protein: {total['protein']:.1f} / {PROTEIN_TARGET} g")

        if total["protein"] >= PROTEIN_TARGET:
            st.success("Protein target achieved 💪")
        else:
            st.info("Add more protein to hit your goal")

