import pandas as pd

def clean_data(df):
    # Rename columns for consistency
    df.columns = [
        'Timestamp', 'Name', 'Age', 'Gender',
        'Certificate_Platform', 'Content_Type',
        'University_Platform', 'Subscription_Plan',
        'Experience_Rating', 'Short_Course_Platform'
    ]
    
    # Clean timestamps - using a more flexible approach
    df['Timestamp'] = pd.to_datetime(df['Timestamp'].str.replace(' Gmt+5:30', ''), format='%Y/%m/%d %I:%M:%S %p')
    
    # Map experience ratings to numeric values
    experience_map = {
        'Poor': 1,
        'Average': 2,
        'Better': 3,
        'Excellent': 4
    }
    df['Experience_Level'] = df['Experience_Rating'].map(experience_map)
    
    return df

# Read and clean the data
df = pd.read_csv('streaming_platform_cleaned.csv')
cleaned_df = clean_data(df)

# Save the cleaned data
cleaned_df.to_csv('streaming_platform_processed.csv', index=False)