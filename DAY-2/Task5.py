height_cm = "175"
weight_kg = "68.5"

# Convert strings to float and height from cm to meters
height_m = float(height_cm) / 100
weight = float(weight_kg)

# Calculate BMI
bmi = weight / (height_m * height_m)

print("Height in meters:", height_m)
print("Weight in kg:", weight)
print("BMI:", round(bmi, 2))