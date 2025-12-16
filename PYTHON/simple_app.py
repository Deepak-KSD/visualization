import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

# Print debug information
print(f"Python version: {sys.version}")
print(f"Current working directory: {os.getcwd()}")
print(f"File exists: {os.path.exists('streaming_platform_cleaned.csv')}")

# Basic app with error handling
try:
    st.set_page_config(page_title="Learning Platform Analysis", layout="wide")
    st.title("Online Learning Platform Analysis")
    
    # Load data with explicit error handling
    try:
        df = pd.read_csv('streaming_platform_cleaned.csv')
        st.success(f"Successfully loaded data with {len(df)} rows")
        
        # Simple visualization
        st.header("Platform Preferences")
        platform_data = df['1. Which platform do people say offers the most university-recognized certificates ?'].value_counts()
        fig = px.bar(x=platform_data.index, y=platform_data.values)
        st.plotly_chart(fig)
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        print(f"Data loading error: {str(e)}")

except Exception as e:
    st.error(f"Application error: {str(e)}")
    print(f"Application error: {str(e)}")