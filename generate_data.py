import pandas as pd
import random
from datetime import datetime, timedelta

# -------- CROPS --------
crops = [
"Tomato","Onion","Potato","Wheat","Rice","Maize","Barley","Soybean","Groundnut","Cotton",
"Sugarcane","Chili","Garlic","Ginger","Turmeric","Cabbage","Cauliflower","Carrot","Peas","Brinjal",
"Cucumber","Pumpkin","Spinach","Methi","Banana","Apple","Mango","Grapes","Orange","Papaya",
"Guava","Pomegranate","Watermelon","Muskmelon","Lentil","Chickpea","Mustard","Sunflower","Sesame","Jowar",
"Bajra","Ragi","Tea","Coffee","Cashew","Coconut","Rubber","Arecanut","Blackgram","Greengram"
]

# -------- CITIES + FULL SUBMARKETS --------
markets = {
    "Pune": ["Market Yard","Hadapsar","Shivajinagar","Wagholi","Pimpri","Katraj"],
    "Mumbai": ["Vashi","Dadar","Andheri","Borivali","Thane"],
    "Nashik": ["Lasalgaon","Niphad","Satpur"],
    "Nagpur": ["Kalamna","Itwari","Sitabuldi"],
    "Kolhapur": ["Shahupuri","Ichalkaranji"],
    "Aurangabad": ["CIDCO","Waluj"],
    "Solapur": ["Barshi","Pandharpur"],
    "Satara": ["Karad","Phaltan"],
    "Amravati": ["Badnera","Achalpur"],
    "Latur": ["Udgir","Nilanga"]
}

# -------- START DATE --------
start_date = datetime(2025, 10, 1)

rows = []

# -------- GENERATE DATA --------
for i in range(180):
    date = start_date + timedelta(days=i)

    for crop in crops:
        for city, subs in markets.items():
            for sub in subs:

                base = random.randint(20, 80)

                if city in ["Mumbai", "Pune"]:
                    base += 10
                elif city in ["Nashik", "Nagpur"]:
                    base += 5

                price = base + random.randint(-5, 10)

                rows.append([
                    date.strftime("%Y-%m-%d"),
                    crop,
                    city,
                    sub,
                    price
                ])

# -------- DATAFRAME --------
df = pd.DataFrame(rows, columns=["Date","Crop","City","SubMarket","Price"])

# -------- SAVE --------
df.to_csv("data.csv", index=False)

print("✅ Dataset updated successfully with all submarkets!")