import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)

# Number of responses to generate
n_responses = 500

# Define possible values for each field
platforms = ['Coursera', 'Udemy', 'edX', 'Khan Academy', 'LinkedIn Learning', 'Pluralsight']
content_types = ['Professional Skills', 'Technical Courses', 'Personal Development', 
                'Academic Subjects', 'Hobby-Based Learning', 'Language Learning']
subscription_plans = ['Monthly', 'Quarterly', 'Yearly', 'Pay-per-course', 'Free tier']
experience_ratings = ['Poor', 'Average', 'Better', 'Excellent']
age_ranges = ['18-25', '26-35', '36-45', '46+']
genders = ['Male', 'Female', 'Other']

# Generate random names
first_names = ['Alex', 'Jordan', 'Taylor', 'Morgan', 'Sam', 'Casey', 'Drew', 'Jamie', 
              'Robin', 'Avery', 'Charlie', 'Phoenix', 'River', 'Sky', 'Winter']
last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 
              'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Lee', 'Khan', 'Patel']

# Generate data
def generate_timestamp():
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 11, 4)
    delta = end_date - start_date
    random_days = random.randrange(delta.days)
    random_hours = random.randrange(24)
    random_minutes = random.randrange(60)
    return start_date + timedelta(days=random_days, hours=random_hours, minutes=random_minutes)

data = {
    'Timestamp': [generate_timestamp().strftime('%Y/%m/%d %I:%M:%S %p Gmt+5:30') for _ in range(n_responses)],
    'NAME': [f"{random.choice(first_names)} {random.choice(last_names)}" for _ in range(n_responses)],
    'AGE': np.random.choice(age_ranges, n_responses, p=[0.4, 0.3, 0.2, 0.1]),
    'GENDER': np.random.choice(genders, n_responses, p=[0.48, 0.48, 0.04]),
    '1. Which platform do people say offers the most university-recognized certificates ?': 
        np.random.choice(platforms, n_responses),
    '2.Which type of Contents you mostly watch in Online platforms ?':
        np.random.choice(content_types, n_responses),
    '3. Which platform do people view as offering the most university-level learning experience?':
        np.random.choice(platforms, n_responses),
    '4.Which type of Subscription plan is Very Convenient for You':
        np.random.choice(subscription_plans, n_responses),
    '5.Reviews for the Experience of Online Streaming Platforms':
        np.random.choice(experience_ratings, n_responses, p=[0.1, 0.3, 0.4, 0.2]),
    '6. Which platform is most preferred by learners who want short and affordable skill courses?':
        np.random.choice(platforms, n_responses)
}

# Create DataFrame
df = pd.DataFrame(data)

# Add some realistic patterns and correlations
# 1. Make younger people prefer certain platforms
for idx, row in df.iterrows():
    if row['AGE'] == '18-25':
        if random.random() < 0.7:  # 70% chance
            df.at[idx, '6. Which platform is most preferred by learners who want short and affordable skill courses?'] = 'Udemy'
    elif row['AGE'] == '46+':
        if random.random() < 0.6:  # 60% chance
            df.at[idx, '6. Which platform is most preferred by learners who want short and affordable skill courses?'] = 'LinkedIn Learning'

# 2. Correlate subscription plans with age
for idx, row in df.iterrows():
    if row['AGE'] == '18-25':
        if random.random() < 0.6:  # 60% chance
            df.at[idx, '4.Which type of Subscription plan is Very Convenient for You'] = 'Monthly'
    elif row['AGE'] == '46+':
        if random.random() < 0.7:  # 70% chance
            df.at[idx, '4.Which type of Subscription plan is Very Convenient for You'] = 'Yearly'

# 3. Add some correlation between content type and gender
for idx, row in df.iterrows():
    if row['GENDER'] == 'Male' and random.random() < 0.6:
        df.at[idx, '2.Which type of Contents you mostly watch in Online platforms ?'] = 'Technical Courses'
    elif row['GENDER'] == 'Female' and random.random() < 0.6:
        df.at[idx, '2.Which type of Contents you mostly watch in Online platforms ?'] = 'Personal Development'

# Save to CSV
df.to_csv('streaming_platform_cleaned.csv', index=False)
print("Dataset created successfully with", len(df), "responses!")
print("\nSample of the generated data:")
print(df.head())

# Print some basic statistics
print("\nBasic statistics:")
print("\nAge distribution:")
print(df['AGE'].value_counts(normalize=True))
print("\nGender distribution:")
print(df['GENDER'].value_counts(normalize=True))
print("\nPlatform preferences:")
print(df['1. Which platform do people say offers the most university-recognized certificates ?'].value_counts(normalize=True))