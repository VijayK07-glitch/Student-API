
import pandas as pd

df = pd.read_excel("students.xlsx")

# Clean column names
df.columns = df.columns.str.strip().str.lower()

# Rename ID No to id
df = df.rename(columns={"id no": "id"})

print("Cleaned Column Names:")
print(df.columns.tolist())

print("\nCleaned Student Records:")
print(df)
