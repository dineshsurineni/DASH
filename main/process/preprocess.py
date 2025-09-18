import pandas as pd


def remove_and_fill_null(df):
    df['Avg Monthly Long Distance Charges'] = df['Avg Monthly Long Distance Charges'].fillna(df['Avg Monthly Long Distance Charges'].mean())
    df['Avg Monthly GB Download'] = df['Avg Monthly GB Download'].fillna(df['Avg Monthly GB Download'].median())
    df = df.drop(columns=['Offer', 'Churn Category', 'Churn Reason'])
    categorical_cols = ["Multiple Lines", "Internet Type", "Online Security", 
                        "Online Backup", "Device Protection Plan", 
                        "Premium Tech Support", "Streaming TV", 
                        "Streaming Movies", "Streaming Music", 
                        "Unlimited Data"]
    for col in categorical_cols:
        df[col].fillna(df[col].mode()[0], inplace=True)

    print("Null values after processing - ", sum(df.isna().sum()))
    return df

def preprocess_data(file_path, export_path):
    print(file_path)
    df = pd.read_csv(file_path)
    print("Handling Missing Values ...")
    print("Null values before processing - ", sum(df.isna().sum()))
    df = remove_and_fill_null(df)
    df.to_csv(f"{export_path}/processed.csv", index=False)

    return f"{export_path}/processed.csv", df
