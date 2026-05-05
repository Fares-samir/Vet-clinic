import pandas as pd
import numpy as np
import random
from datetime import datetime

# المدة
start_date = "2024-01-01"
end_date = "2024-12-31"

dates = pd.date_range(start_date, end_date)

data = []

diagnoses_winter = ["Flu", "Cold", "Infection"]
diagnoses_summer = ["Skin Allergy", "Heat Stress", "Dehydration"]
diagnoses_regular = ["Checkup", "Vaccination"]

for date in dates:
    
    # Seasonality
    if date.month in [6, 7, 8]:
        base_cases = 10
        diagnoses_list = diagnoses_summer
    elif date.month in [12, 1, 2]:
        base_cases = 8
        diagnoses_list = diagnoses_winter
    else:
        base_cases = 6
        diagnoses_list = diagnoses_regular
    
    # Random daily variation
    daily_cases = base_cases + np.random.randint(-2, 4)

    for _ in range(daily_cases):
        animal_id = random.randint(1, 5)
        doctor_id = random.randint(1, 3)
        diagnosis = random.choice(diagnoses_list)
        total_cost = random.randint(200, 800)

        data.append([
            animal_id,
            doctor_id,
            date,
            diagnosis,
            "Routine treatment",
            total_cost
        ])

df = pd.DataFrame(data, columns=[
    "animal_id",
    "doctor_id",
    "visit_date",
    "diagnosis",
    "treatment_notes",
    "total_cost"
])

df.to_csv("visits_2024.csv", index=False)

print("✅ Dataset for full year created successfully!")
print("Total records:", len(df))
