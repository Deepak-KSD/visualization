import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

try:
    # Set page config
    st.set_page_config(
        page_title="Online Learning Platform Analysis",
        page_icon="📊",
        layout="wide"
    )
except Exception as e:
    st.write(f"Error setting page config: {str(e)}")

# Custom CSS for styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 0rem;
    }
    .st-emotion-cache-18ni7ap.e8zbici2 {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Function to load data
@st.cache_data
def load_data():
    try:
        import os
        file_path = 'streaming_platform_processed.csv'
        if not os.path.exists(file_path):
            st.error(f"Data file not found: {file_path}")
            # Fall back to original file if processed doesn't exist
            file_path = 'streaming_platform_cleaned.csv'
            if not os.path.exists(file_path):
                st.error("Neither processed nor original data file found!")
                return None
        
        df = pd.read_csv(file_path)
        st.success(f"Successfully loaded data from {file_path}")
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        import traceback
        st.error(f"Detailed error: {traceback.format_exc()}")
        return None

# Initialize session state for filters
if 'df' not in st.session_state:
    st.session_state.df = load_data()

# Sidebar
st.sidebar.title("📊 Dashboard Controls")

# File uploader (optional for future use)
uploaded_file = st.sidebar.file_uploader("Upload your CSV file", type=['csv'])
if uploaded_file is not None:
    st.session_state.df = pd.read_csv(uploaded_file)

df = st.session_state.df

if df is not None:
    # Filters
    st.sidebar.subheader("Filters")
    
    # Age filter
    age_ranges = sorted(df['Age'].unique().tolist())
    age_ranges = [x for x in age_ranges if isinstance(x, str)]  # Filter out any non-string values
    selected_age = st.sidebar.multiselect('Select Age Range', age_ranges, default=age_ranges)
    
    # Gender filter
    genders = sorted(df['Gender'].unique().tolist())
    genders = [x for x in genders if isinstance(x, str)]  # Filter out any non-string values
    selected_gender = st.sidebar.multiselect('Select Gender', genders, default=genders)
    
    # Reset filters button
    if st.sidebar.button('Reset Filters'):
        selected_age = age_ranges
        selected_gender = genders

    # Apply filters
    filtered_df = df[
        (df['Age'].isin(selected_age)) &
        (df['Gender'].isin(selected_gender))
    ]

    # Main content with tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10 = st.tabs([
        "Overview", "Platform Analysis", "Content Insights",
        "Subscription & Experience", "Skill Courses", "Demographics", "Timeline", "Advanced Analytics",
        "Statistical Analysis", "Complex Visualizations"
    ])

    # Tab 1: Overview
    with tab1:
        st.header("📈 Overview Dashboard")
        
        # KPI metrics rows
        col1, col2, col3, col4 = st.columns(4)
        col5, col6, col7, col8 = st.columns(4)
        
        def get_age_range_mid(age_range):
            if isinstance(age_range, str):
                # Extract numbers from strings like "18-25", "25-35", etc.
                parts = age_range.split('-')
                if len(parts) == 2:
                    try:
                        start = int(parts[0])
                        end = int(parts[1])
                        return (start + end) / 2
                    except ValueError:
                        return None
            return None

        with col1:
            st.metric("Total Responses", len(filtered_df))
        with col2:
            # Calculate average age using the middle of each age range
            age_midpoints = filtered_df['Age'].apply(get_age_range_mid)
            avg_age = age_midpoints.mean()
            st.metric("Average Age", f"{avg_age:.1f}" if pd.notnull(avg_age) else "N/A")
        with col3:
            gender_counts = filtered_df['Gender'].value_counts()
            gender_ratio = f"M:{gender_counts.get('Male', 0)} F:{gender_counts.get('Female', 0)}"
            st.metric("Gender Distribution", gender_ratio)
        with col4:
            avg_exp = filtered_df['Experience_Level'].mean() if 'Experience_Level' in filtered_df.columns else 0
            st.metric("Avg Experience", f"{avg_exp:.1f}")
        
        # Additional KPI metrics
        with col5:
            total_platforms = len(filtered_df['Certificate_Platform'].unique())
            st.metric("Total Platforms", total_platforms)
        with col6:
            most_common_platform = filtered_df['Certificate_Platform'].mode()[0]
            st.metric("Most Popular Platform", most_common_platform)
        with col7:
            total_content_types = len(filtered_df['Content_Type'].unique())
            st.metric("Content Categories", total_content_types)
        with col8:
            responses_today = len(filtered_df[pd.to_datetime(filtered_df['Timestamp']).dt.date == pd.to_datetime('today').date()])
            st.metric("Today's Responses", responses_today)

        # Visualizations in grid
        col1, col2 = st.columns(2)
        
        with col1:
            fig_gender = px.pie(
                filtered_df,
                names='Gender',
                title='Gender Distribution'
            )
            st.plotly_chart(fig_gender, width='stretch')
        
        with col2:
            # Create a bar chart for age ranges instead of a histogram
            age_dist = filtered_df['Age'].value_counts().reset_index()
            age_dist.columns = ['Age Range', 'Count']
            fig_age = px.bar(
                age_dist,
                x='Age Range',
                y='Count',
                title='Age Distribution'
            )
            st.plotly_chart(fig_age, width='stretch')

        # Add more overview visualizations
        st.markdown("### Additional Overview Charts")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Experience Rating Distribution
            exp_dist = filtered_df['Experience_Rating'].value_counts()
            fig_exp_dist = px.pie(values=exp_dist.values, names=exp_dist.index,
                                  title='Experience Rating Distribution', hole=0.4)
            st.plotly_chart(fig_exp_dist, width='stretch')
        
        with col2:
            # Subscription Plan Distribution
            sub_dist = filtered_df['Subscription_Plan'].value_counts()
            fig_sub_dist = px.pie(values=sub_dist.values, names=sub_dist.index,
                                title='Subscription Plan Distribution', hole=0.3)
            st.plotly_chart(fig_sub_dist, width='stretch')
        
        with col3:
            # Top Platforms Overall
            platform_count = filtered_df['Certificate_Platform'].value_counts().head(5).reset_index()
            platform_count.columns = ['Platform', 'Count']
            fig_top_platforms = px.bar(platform_count, x='Count', y='Platform',
                                     orientation='h', title='Top 5 Platforms')
            st.plotly_chart(fig_top_platforms, width='stretch')

        # User Satisfaction Matrix
        st.markdown("### User Satisfaction Analysis")
        satisfaction_matrix = pd.crosstab(filtered_df['Age'], filtered_df['Experience_Rating'])
        fig_satisfaction = px.imshow(satisfaction_matrix, 
                                   title='User Satisfaction by Age Group',
                                   labels=dict(x='Experience Rating', y='Age Group', color='Count'))
        st.plotly_chart(fig_satisfaction, width='stretch')

    # Tab 2: Platform Analysis
    with tab2:
        st.header("🎯 Platform Preferences")

        # Platform insights in columns
        col1, col2, col3 = st.columns(3)
        with col1:
            st.subheader("Certificates & Recognition")
        with col2:
            st.subheader("Learning Experience")
        with col3:
            st.subheader("Affordability")
        
        # Platform preferences charts
        platform_cols = [col for col in filtered_df.columns if 'Platform' in col]
        if platform_cols:
            platform_data = filtered_df[platform_cols].sum().reset_index()
            platform_data.columns = ['Platform', 'Count']
            
            fig_platforms = px.bar(
                platform_data,
                x='Platform',
                y='Count',
                title='Platform Preferences'
            )
            st.plotly_chart(fig_platforms, width='stretch')

            # Add trend analysis
            st.markdown("### Platform Trend Analysis")
            temp_df = filtered_df.copy()
            temp_df['month'] = pd.to_datetime(temp_df['Timestamp']).dt.to_period('M').astype(str)
            platform_trends = temp_df.groupby(['month', 'Certificate_Platform']).size().unstack(fill_value=0)
            fig_trends = px.line(platform_trends, 
                               title='Monthly Platform Trends',
                               labels={'index': 'Month', 'value': 'Number of Users'})
            st.plotly_chart(fig_trends, width='stretch')

        # Platform vs Gender stacked bar
        if platform_cols:
            platform_gender_data = filtered_df.melt(
                id_vars=['Gender'],
                value_vars=platform_cols,
                var_name='Platform',
                value_name='Count'
            )
            
            fig_platform_gender = px.bar(
                platform_gender_data,
                x='Platform',
                y='Count',
                color='Gender',
                title='Platform Preferences by Gender',
                barmode='stack'
            )
            st.plotly_chart(fig_platform_gender, width='stretch')

        # More platform analysis
        st.markdown("### Detailed Platform Analysis")
        
        col1, col2 = st.columns(2)
        with col1:
            # Platform Comparison Radar Chart
            platform_metrics = filtered_df.groupby('Certificate_Platform').agg({
                'Experience_Rating': lambda x: (x == 'Excellent').sum(),
                'Subscription_Plan': lambda x: (x == 'Yearly').sum(),
                'Age': 'count'
            }).reset_index()
            
            fig_radar = go.Figure()
            for platform in platform_metrics['Certificate_Platform'].unique()[:3]:  # Top 3 platforms
                subset = platform_metrics[platform_metrics['Certificate_Platform'] == platform]
                fig_radar.add_trace(go.Scatterpolar(
                    r=[subset['Experience_Rating'].iloc[0], subset['Subscription_Plan'].iloc[0], subset['Age'].iloc[0]],
                    theta=['Excellent Ratings', 'Yearly Subscriptions', 'Total Users'],
                    fill='toself',
                    name=platform
                ))
            fig_radar.update_layout(title='Platform Performance Comparison')
            st.plotly_chart(fig_radar, width='stretch')
        
        with col2:
            # Platform Market Share
            market_share = filtered_df['Certificate_Platform'].value_counts(normalize=True) * 100
            fig_market = px.treemap(
                names=market_share.index,
                values=market_share.values,
                title='Platform Market Share (%)'
            )
            st.plotly_chart(fig_market, width='stretch')

        # Platform Evolution Over Time
        st.markdown("### Platform Growth Trends")
        filtered_df['month'] = pd.to_datetime(filtered_df['Timestamp']).dt.to_period('M').astype(str)
        monthly_platform = filtered_df.groupby(['month', 'Certificate_Platform']).size().unstack(fill_value=0)
        
        fig_evolution = px.area(monthly_platform, 
                              title='Platform Usage Evolution Over Time',
                              labels={'index': 'Month', 'value': 'Number of Users'})
        st.plotly_chart(fig_evolution, width='stretch')

    # Tab 3: Content Insights
    with tab3:
        st.header("📚 Content Type Analysis")
        
        # Create three columns for different content insights
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Content Preferences by Age Group")
            content_age = filtered_df.groupby(['Age', 'Content_Type']).size().unstack()
            fig_content_age = px.bar(content_age, 
                                   title='Content Type by Age Group',
                                   barmode='group')
            st.plotly_chart(fig_content_age, width='stretch')
            
        with col2:
            st.subheader("Content Preferences by Gender")
            content_gender = filtered_df.groupby(['Gender', 'Content_Type']).size().unstack()
            fig_content_gender = px.bar(content_gender, 
                                      title='Content Type by Gender',
                                      barmode='group')
            st.plotly_chart(fig_content_gender, width='stretch')

        # Overall content distribution
        content_cols = [col for col in filtered_df.columns if 'Content' in col]
        if content_cols:
            content_data = filtered_df[content_cols].sum().reset_index()
            content_data.columns = ['Content Type', 'Count']
            
            fig_content = px.pie(
                content_data,
                names='Content Type',
                values='Count',
                title='Content Type Preferences'
            )
            st.plotly_chart(fig_content, width='stretch')

        # Advanced Content Analysis
        st.markdown("### Content Preference Deep Dive")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Content Type Popularity Score
            content_score = filtered_df.groupby('Content_Type').agg({
                'Experience_Rating': lambda x: (x.isin(['Better', 'Excellent'])).sum(),
                'Age': 'count'
            })
            content_score['popularity_score'] = content_score['Experience_Rating'] / content_score['Age'] * 100
            
            content_score_data = content_score.reset_index()
            content_score_data.columns = ['Content Type', 'Excellent', 'Total', 'Score']
            fig_content_score = px.bar(content_score_data,
                x='Content Type',
                y='Score',
                title='Content Type Satisfaction Score (%)'
            )
            st.plotly_chart(fig_content_score, width='stretch')
        
        with col2:
            # Content Type Distribution by Platform
            content_platform = pd.crosstab(filtered_df['Content_Type'], filtered_df['Certificate_Platform'])
            fig_content_platform = px.imshow(
                content_platform,
                title='Content Type vs Platform Heatmap',
                labels=dict(x='Platform', y='Content Type', color='Count')
            )
            st.plotly_chart(fig_content_platform, width='stretch')
        
        with col3:
            # Content Preference Funnel
            content_funnel = filtered_df['Content_Type'].value_counts()
            fig_funnel = go.Figure(go.Funnel(
                y=content_funnel.index,
                x=content_funnel.values,
                textinfo="value+percent initial"
            ))
            fig_funnel.update_layout(title='Content Preference Funnel')
            st.plotly_chart(fig_funnel, width='stretch')

        # Content Engagement Timeline
        st.markdown("### Content Engagement Over Time")
        filtered_df['date'] = pd.to_datetime(filtered_df['Timestamp']).dt.date.astype(str)
        content_timeline = filtered_df.groupby(['date', 'Content_Type']).size().unstack(fill_value=0)
        
        fig_content_timeline = px.line(content_timeline,
                                     title='Daily Content Type Engagement',
                                     labels={'index': 'Date', 'value': 'Engagements'})
        st.plotly_chart(fig_content_timeline, width='stretch')

    # Tab 4: Subscription & Experience
    with tab4:
        st.header("💳 Subscription Plans & Experience")
        
        # Create a grid of visualizations
        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)
        
        with col1:
            if 'Subscription_Plan' in filtered_df.columns:
                subs_data = filtered_df['Subscription_Plan'].value_counts().reset_index()
                subs_data.columns = ['Plan', 'Count']
                fig_subs = px.bar(subs_data, x='Plan', y='Count',
                                title='Subscription Plan Distribution')
                st.plotly_chart(fig_subs, width='stretch')
        
        with col2:
            if 'Experience_Rating' in filtered_df.columns:
                exp_data = filtered_df['Experience_Rating'].value_counts().reset_index()
                exp_data.columns = ['Rating', 'Count']
                fig_exp = px.pie(exp_data, names='Rating', values='Count',
                               title='Experience Rating Distribution')
                st.plotly_chart(fig_exp, width='stretch')
        
        with col3:
            # Subscription by Age
            sub_age = filtered_df.groupby(['Age', 'Subscription_Plan']).size().unstack()
            fig_sub_age = px.bar(sub_age,
                                title='Subscription Plans by Age Group',
                                barmode='group')
            st.plotly_chart(fig_sub_age, width='stretch')
        
        with col4:
            # Experience vs Platform correlation
            exp_platform = filtered_df.groupby(['Certificate_Platform', 'Experience_Rating']).size().unstack()
            fig_exp_platform = px.imshow(exp_platform,
                                       title='Platform Experience Heatmap',
                                       labels=dict(x='Experience Rating', y='Platform', color='Count'))
            st.plotly_chart(fig_exp_platform, width='stretch')

    # Tab 5: Skill Courses
    with tab5:
        st.header("🎓 Skill Course Preferences")
        
        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)
        
        with col1:
            # Overall Platform Preferences for Skill Courses
            if 'Short_Course_Platform' in filtered_df.columns:
                skill_data = filtered_df['Short_Course_Platform'].value_counts().reset_index()
                skill_data.columns = ['Platform', 'Count']
                fig_skill = px.bar(skill_data, x='Platform', y='Count',
                                 title='Preferred Platforms for Short Skill Courses')
                st.plotly_chart(fig_skill, width='stretch')
        
        with col2:
            # Skill Course Platform by Age
            if 'Short_Course_Platform' in filtered_df.columns:
                skill_age = pd.crosstab(filtered_df['Age'], filtered_df['Short_Course_Platform'])
                fig_skill_age = px.bar(skill_age, title='Skill Course Platform by Age',
                                     barmode='group')
                st.plotly_chart(fig_skill_age, width='stretch')
        
        with col3:
            # Platform Efficiency Score
            if 'Short_Course_Platform' in filtered_df.columns:
                efficiency = filtered_df.groupby('Short_Course_Platform').agg({
                    'Experience_Rating': lambda x: (x == 'Excellent').sum(),
                    'Age': 'count'
                })
                efficiency['score'] = efficiency['Experience_Rating'] / efficiency['Age'] * 100
                efficiency_data = efficiency.reset_index()
                efficiency_data.columns = ['Platform', 'Excellent', 'Total', 'Score']
                fig_efficiency = px.scatter(efficiency_data, x='Platform', y='Score',
                                          size='Total',
                                          title='Platform Efficiency Score')
                st.plotly_chart(fig_efficiency, width='stretch')
        
        with col4:
            # Skill Platform Market Evolution
            if 'Short_Course_Platform' in filtered_df.columns:
                filtered_df['month'] = pd.to_datetime(filtered_df['Timestamp']).dt.to_period('M').astype(str)
                skill_evolution = filtered_df.groupby(['month', 'Short_Course_Platform']).size().unstack(fill_value=0)
                fig_skill_evo = px.area(skill_evolution,
                                      title='Skill Platform Market Evolution')
                st.plotly_chart(fig_skill_evo, width='stretch')

    # Tab 6: Demographics
    with tab6:
        st.header("👥 Demographic Analysis")
        
        # Age vs Gender distribution
        fig_demo = px.histogram(
            filtered_df,
            x='Age',
            color='Gender',
            barmode='stack',
            title='Age Distribution by Gender'
        )
        st.plotly_chart(fig_demo, width='stretch')

        # Enhanced Demographics Analysis
        st.markdown("### Advanced Demographic Insights")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Age Group Platform Preference
            age_platform_pref = pd.crosstab(filtered_df['Age'], filtered_df['Certificate_Platform'])
            fig_age_platform = px.bar(age_platform_pref, 
                                    title='Platform Preference by Age Group',
                                    barmode='stack')
            st.plotly_chart(fig_age_platform, width='stretch')
        
        with col2:
            # Gender vs Experience Rating
            gender_exp = pd.crosstab(filtered_df['Gender'], filtered_df['Experience_Rating'])
            fig_gender_exp = px.bar(gender_exp,
                                  title='Experience Rating by Gender',
                                  barmode='group')
            st.plotly_chart(fig_gender_exp, width='stretch')
        
        with col3:
            # Demographics Sunburst
            fig_sunburst = px.sunburst(
                filtered_df,
                path=['Gender', 'Age', 'Experience_Rating'],
                title='Demographic Breakdown (Gender → Age → Experience)'
            )
            st.plotly_chart(fig_sunburst, width='stretch')

        # Demographic Distribution Matrix
        st.markdown("### User Segment Analysis")
        demo_matrix = filtered_df.groupby(['Age', 'Gender']).size().unstack(fill_value=0)
        fig_demo_matrix = px.imshow(demo_matrix,
                                  title='User Distribution Matrix (Age vs Gender)',
                                  labels=dict(x='Gender', y='Age Group', color='Count'))
        st.plotly_chart(fig_demo_matrix, width='stretch')

    # Tab 7: Timeline
    with tab7:
        st.header("⏰ Response Timeline")
        
        if 'Timestamp' in filtered_df.columns:
            # Convert timestamp to datetime if needed
            if isinstance(filtered_df['Timestamp'].iloc[0], str):
                filtered_df['Timestamp'] = pd.to_datetime(filtered_df['Timestamp'])
            
            # Daily response count
            daily_responses = filtered_df.resample('D', on='Timestamp').size()
            
            fig_timeline = px.line(
                daily_responses,
                title='Daily Response Count'
            )
            st.plotly_chart(fig_timeline, width='stretch')

            # Enhanced Timeline Analysis
            st.markdown("### Advanced Timeline Analytics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Hourly Response Pattern
                filtered_df['hour'] = pd.to_datetime(filtered_df['Timestamp']).dt.hour
                hourly_pattern = filtered_df['hour'].value_counts().sort_index().reset_index()
                hourly_pattern.columns = ['Hour', 'Responses']
                fig_hourly = px.bar(hourly_pattern, x='Hour', y='Responses',
                                  title='Response Pattern by Hour of Day')
                st.plotly_chart(fig_hourly, width='stretch')
            
            with col2:
                # Day of Week Pattern
                filtered_df['day_of_week'] = pd.to_datetime(filtered_df['Timestamp']).dt.day_name()
                dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                dow_pattern = filtered_df['day_of_week'].value_counts().reindex(dow_order, fill_value=0).reset_index()
                dow_pattern.columns = ['Day', 'Responses']
                fig_dow = px.bar(dow_pattern, x='Day', y='Responses',
                               title='Response Pattern by Day of Week')
                st.plotly_chart(fig_dow, width='stretch')

            # Monthly Trends by Demographics
            st.markdown("### Demographic Trends Over Time")
            filtered_df['month'] = pd.to_datetime(filtered_df['Timestamp']).dt.to_period('M').astype(str)
            monthly_demo = filtered_df.groupby(['month', 'Gender']).size().unstack(fill_value=0)
            
            fig_monthly_demo = px.area(monthly_demo,
                                     title='Monthly User Growth by Gender',
                                     labels={'index': 'Month', 'value': 'Number of Users'})
            st.plotly_chart(fig_monthly_demo, width='stretch')

            # Response Velocity (Cumulative)
            filtered_df_sorted = filtered_df.sort_values('Timestamp')
            filtered_df_sorted['cumulative_responses'] = range(1, len(filtered_df_sorted) + 1)
            
            fig_velocity = px.line(filtered_df_sorted,
                                 x='Timestamp', y='cumulative_responses',
                                 title='Cumulative Response Growth',
                                 labels={'cumulative_responses': 'Total Responses'})
            st.plotly_chart(fig_velocity, width='stretch')

    # Tab 8: Advanced Analytics
    with tab8:
        st.header("🔬 Advanced Analytics & Correlations")
        
        st.markdown("### Cross-Variable Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            # Correlation Heatmap
            numeric_data = pd.get_dummies(filtered_df.select_dtypes(include=['object']))
            correlation_matrix = numeric_data.corr()
            fig_corr = px.imshow(correlation_matrix,
                               title='Feature Correlation Heatmap',
                               color_continuous_scale='RdBu')
            st.plotly_chart(fig_corr, width='stretch')
        
        with col2:
            # User Journey Analysis
            user_journey = filtered_df.groupby(['Certificate_Platform', 'Content_Type']).size().reset_index()
            user_journey.columns = ['Platform', 'Content', 'Users']
            fig_journey = px.parallel_categories(
                user_journey, 
                dimensions=['Platform', 'Content'],
                color='Users',
                title='User Journey Flow'
            )
            st.plotly_chart(fig_journey, width='stretch')

        # Advanced Metrics
        st.markdown("### Platform Performance Analytics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Platform Retention Score
            platform_retention = filtered_df.groupby('Certificate_Platform').agg({
                'Experience_Rating': lambda x: (x.isin(['Better', 'Excellent'])).mean() * 100,
                'Subscription_Plan': lambda x: (x == 'Yearly').mean() * 100
            })
            platform_retention.columns = ['Satisfaction %', 'Long-term Commitment %']
            
            fig_retention = px.scatter(platform_retention, 
                                     x='Satisfaction %', y='Long-term Commitment %',
                                     size=filtered_df['Certificate_Platform'].value_counts(),
                                     hover_name=platform_retention.index,
                                     title='Platform Performance Matrix')
            st.plotly_chart(fig_retention, width='stretch')
        
        with col2:
            # Content Effectiveness
            content_effectiveness = filtered_df.groupby('Content_Type').agg({
                'Experience_Rating': lambda x: (x == 'Excellent').sum(),
                'Certificate_Platform': 'count'
            })
            content_effectiveness['effectiveness'] = (
                content_effectiveness['Experience_Rating'] / 
                content_effectiveness['Certificate_Platform'] * 100
            )
            
            effectiveness_data = content_effectiveness.reset_index()
            effectiveness_data.columns = ['Content Type', 'Excellent', 'Total', 'Effectiveness']
            fig_effectiveness = px.bar(effectiveness_data,
                x='Content Type',
                y='Effectiveness',
                title='Content Type Effectiveness (%)'
            )
            st.plotly_chart(fig_effectiveness, width='stretch')
        
        with col3:
            # User Segmentation
            user_segments = filtered_df.groupby(['Age', 'Gender']).agg({
                'Certificate_Platform': lambda x: x.mode().iloc[0],
                'Content_Type': lambda x: x.mode().iloc[0],
                'Experience_Rating': 'count'
            }).reset_index()
            
            fig_segments = px.scatter_3d(
                user_segments, x='Age', y='Gender', z='Experience_Rating',
                color='Certificate_Platform',
                size='Experience_Rating',
                title='3D User Segmentation'
            )
            st.plotly_chart(fig_segments, width='stretch')

        # Predictive Insights
        st.markdown("### Predictive Insights")
        
        # Platform Success Probability
        platform_success = filtered_df.groupby(['Certificate_Platform', 'Age']).agg({
            'Experience_Rating': lambda x: (x.isin(['Better', 'Excellent'])).mean() * 100
        }).unstack(fill_value=0)
        
        fig_success = px.imshow(platform_success,
                              title='Platform Success Rate by Age Group (%)',
                              labels=dict(x='Age Group', y='Platform', color='Success Rate %'))
        st.plotly_chart(fig_success, width='stretch')

    # Tab 9: Statistical Analysis
    with tab9:
        st.header("📊 Statistical Analysis & Advanced Charts")
        
        # Box Plot Analysis
        st.markdown("### Box Plot Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            # Box plot for Experience Level by Platform
            fig_box1 = px.box(filtered_df, x='Certificate_Platform', y='Experience_Level',
                            title='Experience Level Distribution by Platform',
                            color='Certificate_Platform')
            st.plotly_chart(fig_box1, width='stretch')
        
        with col2:
            # Violin plot
            fig_violin = px.violin(filtered_df, x='Age', y='Experience_Level',
                                 box=True, points='all',
                                 title='Experience Distribution by Age (Violin Plot)',
                                 color='Gender')
            st.plotly_chart(fig_violin, width='stretch')
        
        # Histogram & Distribution
        st.markdown("### Distribution Analysis")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Histogram with multiple variables
            fig_hist = px.histogram(filtered_df, x='Experience_Level',
                                  color='Gender', barmode='overlay',
                                  title='Experience Level Histogram by Gender')
            st.plotly_chart(fig_hist, width='stretch')
        
        with col2:
            # Density Heatmap
            fig_density = px.density_heatmap(filtered_df, x='Age', y='Experience_Rating',
                                           title='Age vs Experience Density Heatmap')
            st.plotly_chart(fig_density, width='stretch')
        
        with col3:
            # Strip plot
            fig_strip = px.strip(filtered_df, x='Certificate_Platform', y='Experience_Level',
                               color='Gender', title='Experience Distribution (Strip Plot)')
            st.plotly_chart(fig_strip, width='stretch')
        
        # Scatter Matrix
        st.markdown("### Scatter Matrix Analysis")
        numeric_cols = ['Experience_Level']
        if len(numeric_cols) > 0:
            # Create dummy variables for categorical columns
            plot_df = filtered_df[['Experience_Level', 'Age', 'Gender']].copy()
            plot_df['Age_numeric'] = plot_df['Age'].map({'18-25': 1, '26-35': 2, '36-45': 3, '46+': 4})
            plot_df['Gender_numeric'] = plot_df['Gender'].map({'Male': 1, 'Female': 2, 'Other': 3})
            
            fig_scatter_matrix = px.scatter_matrix(plot_df,
                dimensions=['Experience_Level', 'Age_numeric', 'Gender_numeric'],
                color='Gender',
                title='Scatter Matrix: Experience, Age, Gender')
            st.plotly_chart(fig_scatter_matrix, width='stretch')
        
        # Parallel Coordinates
        st.markdown("### Parallel Coordinates Plot")
        parallel_df = filtered_df[['Age', 'Gender', 'Certificate_Platform', 'Experience_Rating']].copy()
        parallel_df['Age_num'] = parallel_df['Age'].map({'18-25': 1, '26-35': 2, '36-45': 3, '46+': 4})
        parallel_df['Gender_num'] = parallel_df['Gender'].map({'Male': 1, 'Female': 2, 'Other': 3})
        parallel_df['Exp_num'] = parallel_df['Experience_Rating'].map({'Poor': 1, 'Average': 2, 'Better': 3, 'Excellent': 4})
        
        fig_parallel = px.parallel_coordinates(parallel_df,
            dimensions=['Age_num', 'Gender_num', 'Exp_num'],
            color='Exp_num',
            labels={'Age_num': 'Age Group', 'Gender_num': 'Gender', 'Exp_num': 'Experience'},
            title='Parallel Coordinates: User Profile Analysis')
        st.plotly_chart(fig_parallel, width='stretch')
        
        # Radar Chart Comparison
        st.markdown("### Radar Chart: Platform Comparison")
        col1, col2 = st.columns(2)
        
        with col1:
            # Multi-dimensional radar for platforms
            platform_metrics = filtered_df.groupby('Certificate_Platform').agg({
                'Experience_Rating': lambda x: (x == 'Excellent').sum(),
                'Age': 'count',
                'Gender': lambda x: len(x.unique())
            }).reset_index()
            
            fig_radar = go.Figure()
            for idx, platform in enumerate(platform_metrics['Certificate_Platform'].head(5)):
                row = platform_metrics[platform_metrics['Certificate_Platform'] == platform]
                fig_radar.add_trace(go.Scatterpolar(
                    r=[row['Experience_Rating'].iloc[0], row['Age'].iloc[0]/10, row['Gender'].iloc[0]*30],
                    theta=['Excellence', 'Popularity', 'Diversity'],
                    fill='toself',
                    name=platform
                ))
            fig_radar.update_layout(title='Platform Performance Radar')
            st.plotly_chart(fig_radar, width='stretch')
        
        with col2:
            # Polar bar chart
            content_counts = filtered_df['Content_Type'].value_counts().reset_index()
            content_counts.columns = ['Content', 'Count']
            fig_polar = px.bar_polar(content_counts, r='Count', theta='Content',
                                   title='Content Type Polar Distribution')
            st.plotly_chart(fig_polar, width='stretch')

    # Tab 10: Complex Visualizations
    with tab10:
        st.header("🎨 Complex & Creative Visualizations")
        
        # Bubble Chart
        st.markdown("### Bubble Charts")
        col1, col2 = st.columns(2)
        
        with col1:
            # 3D Bubble chart
            bubble_data = filtered_df.groupby(['Certificate_Platform', 'Age']).agg({
                'Experience_Rating': lambda x: (x == 'Excellent').sum(),
                'Gender': 'count'
            }).reset_index()
            bubble_data.columns = ['Platform', 'Age', 'Excellence', 'Total']
            bubble_data['Satisfaction'] = (bubble_data['Excellence'] / bubble_data['Total'] * 100)
            
            fig_bubble = px.scatter(bubble_data, x='Age', y='Satisfaction',
                                  size='Total', color='Platform',
                                  hover_name='Platform',
                                  title='Platform Performance Bubble Chart',
                                  size_max=60)
            st.plotly_chart(fig_bubble, width='stretch')
        
        with col2:
            # 3D Scatter
            scatter_3d_data = filtered_df.copy()
            scatter_3d_data['Age_num'] = scatter_3d_data['Age'].map({'18-25': 21.5, '26-35': 30.5, '36-45': 40.5, '46+': 50})
            
            fig_3d = px.scatter_3d(scatter_3d_data, x='Age_num', y='Experience_Level',
                                 z='Age_num', color='Certificate_Platform',
                                 title='3D User Profile Scatter',
                                 size_max=10)
            st.plotly_chart(fig_3d, width='stretch')
        
        # Treemap & Circle Packing
        st.markdown("### Hierarchical Visualizations")
        col1, col2 = st.columns(2)
        
        with col1:
            # Treemap
            tree_data = filtered_df.groupby(['Certificate_Platform', 'Content_Type']).size().reset_index()
            tree_data.columns = ['Platform', 'Content', 'Count']
            
            fig_treemap = px.treemap(tree_data, path=['Platform', 'Content'],
                                   values='Count',
                                   title='Hierarchical Treemap: Platform → Content')
            st.plotly_chart(fig_treemap, width='stretch')
        
        with col2:
            # Sunburst (Circle Packing alternative)
            fig_sunburst2 = px.sunburst(tree_data, path=['Platform', 'Content'],
                                      values='Count',
                                      title='Sunburst: Platform → Content Distribution')
            st.plotly_chart(fig_sunburst2, width='stretch')
        
        # Sankey Diagram
        st.markdown("### Flow Diagrams")
        col1, col2 = st.columns(2)
        
        with col1:
            # Sankey diagram for user flow
            flow_data = filtered_df.groupby(['Age', 'Certificate_Platform', 'Experience_Rating']).size().reset_index()
            flow_data.columns = ['Age', 'Platform', 'Experience', 'Count']
            
            # Create labels
            age_labels = flow_data['Age'].unique().tolist()
            platform_labels = flow_data['Platform'].unique().tolist()
            exp_labels = flow_data['Experience'].unique().tolist()
            all_labels = age_labels + platform_labels + exp_labels
            
            # Create mapping
            label_to_idx = {label: idx for idx, label in enumerate(all_labels)}
            
            # Create links
            source = [label_to_idx[age] for age in flow_data['Age']]
            target = [label_to_idx[platform] for platform in flow_data['Platform']]
            value = flow_data['Count'].tolist()
            
            fig_sankey = go.Figure(data=[go.Sankey(
                node=dict(label=all_labels, pad=15, thickness=20),
                link=dict(source=source, target=target, value=value)
            )])
            fig_sankey.update_layout(title='User Journey Flow: Age → Platform')
            st.plotly_chart(fig_sankey, width='stretch')
        
        with col2:
            # Waterfall chart
            platform_changes = filtered_df['Certificate_Platform'].value_counts().head(5)
            fig_waterfall = go.Figure(go.Waterfall(
                x=platform_changes.index,
                y=platform_changes.values,
                text=platform_changes.values,
                textposition='outside',
                connector={'line': {'color': 'rgb(63, 63, 63)'}}
            ))
            fig_waterfall.update_layout(title='Platform Distribution Waterfall')
            st.plotly_chart(fig_waterfall, width='stretch')
        
        # Contour & Density Plots
        st.markdown("### Contour & Density Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            # Contour plot
            scatter_3d_data['Platform_num'] = pd.Categorical(scatter_3d_data['Certificate_Platform']).codes
            fig_contour = px.density_contour(scatter_3d_data, x='Age_num', y='Experience_Level',
                                           title='Experience Density Contour by Age')
            st.plotly_chart(fig_contour, width='stretch')
        
        with col2:
            # Heatmap with annotations
            pivot_data = pd.crosstab(filtered_df['Age'], filtered_df['Content_Type'])
            fig_annotated_heat = px.imshow(pivot_data,
                text_auto=True,
                title='Annotated Heatmap: Age vs Content Type',
                color_continuous_scale='Viridis')
            st.plotly_chart(fig_annotated_heat, width='stretch')
        
        # Multi-axis Charts
        st.markdown("### Dual & Multi-Axis Charts")
        
        # Dual Y-axis chart
        monthly_data = filtered_df.copy()
        monthly_data['month'] = pd.to_datetime(monthly_data['Timestamp']).dt.to_period('M').astype(str)
        monthly_stats = monthly_data.groupby('month').agg({
            'Experience_Level': 'mean',
            'Age': 'count'
        }).reset_index()
        
        fig_dual = go.Figure()
        fig_dual.add_trace(go.Scatter(x=monthly_stats['month'], y=monthly_stats['Age'],
                                     mode='lines+markers', name='Total Users',
                                     yaxis='y'))
        fig_dual.add_trace(go.Scatter(x=monthly_stats['month'], y=monthly_stats['Experience_Level'],
                                     mode='lines+markers', name='Avg Experience',
                                     yaxis='y2'))
        fig_dual.update_layout(
            title='Dual Y-Axis: Users vs Experience Over Time',
            yaxis=dict(title='Number of Users'),
            yaxis2=dict(title='Average Experience', overlaying='y', side='right')
        )
        st.plotly_chart(fig_dual, width='stretch')
        
        # Ribbon/Area with multiple series
        st.markdown("### Multi-Series Area Chart (Theme River Style)")
        platform_timeline = filtered_df.copy()
        platform_timeline['date'] = pd.to_datetime(platform_timeline['Timestamp']).dt.date.astype(str)
        daily_platforms = platform_timeline.groupby(['date', 'Certificate_Platform']).size().unstack(fill_value=0)
        
        fig_river = px.area(daily_platforms, title='Theme River: Platform Usage Evolution')
        st.plotly_chart(fig_river, width='stretch')
        
        # Candlestick-style chart
        st.markdown("### Statistical Range Charts")
        col1, col2 = st.columns(2)
        
        with col1:
            # Error bar chart
            platform_stats = filtered_df.groupby('Certificate_Platform').agg({
                'Experience_Level': ['mean', 'std', 'count']
            }).reset_index()
            platform_stats.columns = ['Platform', 'Mean', 'Std', 'Count']
            platform_stats['Error'] = platform_stats['Std'] / np.sqrt(platform_stats['Count'])
            
            fig_error = px.scatter(platform_stats, x='Platform', y='Mean',
                                 error_y='Error',
                                 title='Platform Experience with Error Bars',
                                 size='Count')
            st.plotly_chart(fig_error, width='stretch')
        
        with col2:
            # Range chart
            age_exp_range = filtered_df.groupby('Age').agg({
                'Experience_Level': ['min', 'max', 'mean']
            }).reset_index()
            age_exp_range.columns = ['Age', 'Min', 'Max', 'Mean']
            
            fig_range = go.Figure()
            fig_range.add_trace(go.Scatter(x=age_exp_range['Age'], y=age_exp_range['Max'],
                                         fill=None, mode='lines', name='Max'))
            fig_range.add_trace(go.Scatter(x=age_exp_range['Age'], y=age_exp_range['Min'],
                                         fill='tonexty', mode='lines', name='Min'))
            fig_range.add_trace(go.Scatter(x=age_exp_range['Age'], y=age_exp_range['Mean'],
                                         mode='lines+markers', name='Mean'))
            fig_range.update_layout(title='Experience Range by Age Group')
            st.plotly_chart(fig_range, width='stretch')
        
        # Word Cloud (using text data if available)
        st.markdown("### Word Cloud Visualization")
        try:
            from wordcloud import WordCloud
            import matplotlib.pyplot as plt
            
            # Create word cloud from platform names
            text = ' '.join(filtered_df['Certificate_Platform'].tolist() + filtered_df['Content_Type'].tolist())
            wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)
            
            fig_wc, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            plt.title('Word Cloud: Platforms & Content Types')
            st.pyplot(fig_wc)
        except Exception as e:
            st.info("Word cloud visualization requires text data")

else:
    st.error("No data available. Please check if the CSV file is present in the correct location.")