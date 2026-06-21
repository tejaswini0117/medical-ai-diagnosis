import pandas as pd
import os
import shutil
from sklearn.model_selection import train_test_split

CSV_FILE = r"dataset\Data_Entry_2017.csv"
IMAGE_DIR = r"dataset\images-224\images-224"
OUTPUT_DIR = r"dataset_4class"

df = pd.read_csv(CSV_FILE)

# Select classes
normal = df[df["Finding Labels"] == "No Finding"].sample(
    n=1353, random_state=42
)

cardio = df[
    df["Finding Labels"].str.contains("Cardiomegaly", na=False)
].sample(n=1353, random_state=42)

effusion = df[
    df["Finding Labels"].str.contains("Effusion", na=False)
].sample(n=1353, random_state=42)

pneumonia = df[
    df["Finding Labels"].str.contains("Pneumonia", na=False)
]

selected = pd.concat([
    normal,
    cardio,
    effusion,
    pneumonia
])

records = []

for _, row in selected.iterrows():

    label = row["Finding Labels"]

    if "Pneumonia" in label:
        cls = "Pneumonia"
    elif "Cardiomegaly" in label:
        cls = "Cardiomegaly"
    elif "Effusion" in label:
        cls = "Effusion"
    else:
        cls = "Normal"

    records.append({
        "image": row["Image Index"],
        "class": cls
    })

data = pd.DataFrame(records)

train_df, temp_df = train_test_split(
    data,
    test_size=0.30,
    stratify=data["class"],
    random_state=42
)

val_df, test_df = train_test_split(
    temp_df,
    test_size=0.50,
    stratify=temp_df["class"],
    random_state=42
)

for split in ["train", "val", "test"]:
    for cls in ["Normal", "Pneumonia", "Cardiomegaly", "Effusion"]:
        os.makedirs(
            os.path.join(OUTPUT_DIR, split, cls),
            exist_ok=True
        )

def copy_images(df_part, split):
    count = 0

    for _, row in df_part.iterrows():

        src = os.path.join(
            IMAGE_DIR,
            row["image"]
        )

        dst = os.path.join(
            OUTPUT_DIR,
            split,
            row["class"],
            row["image"]
        )

        if os.path.exists(src):
            shutil.copy2(src, dst)
            count += 1

    print(split, "copied:", count)

copy_images(train_df, "train")
copy_images(val_df, "val")
copy_images(test_df, "test")

print("DONE")