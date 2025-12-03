#1) After importing and displaying your DataFrame, implement at least 2-3 different input widgets that allow users to 
# dynamically filter the data that is displayed in the data table. These can be any Streamlit input widgets that you
#  want, but they should apply different filters on the data (i.e., not the same attributes). COMPLETE
#2) Display a simple Streamlit chart that visualizes one or more of the attributes in your dataset. Customize the 
# chart as needed. Include a written analysis (from a business perspective) of the visualized data below the chart. 
# Write this analysis as if your manager is the target audience.   COMPLETE
#) Generate and display a Plotly Express chart that visualizes one or more of the attributes in your dataset. 
# Customize the chart as needed. Include a written analysis (from a business perspective) of the visualized data 
# below the chart. Again, your manager is your target audience.    COMPLETE
#4) Display a different Plotly Express chart that visualizes one or more of the attributes in your dataset and also
#  includes an input widget that allows users to dynamically filter and/or change the contents of the figure. 
# Customize the chart as needed.    COMPLETE

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
# st.set_page_config(layout="wide", page_title="eBay Laptop Analysis")

@st.cache_data
def load_data():
    df = pd.read_csv('C:/Users/Owner/Desktop/WakeForest/Fall/DatabaseManagement/Module6/EbayCleanedDataSample.csv')
        
    # Clean up Ram Size - extract numeric value
    df['Ram_Numeric'] = df['Ram Size'].str.extract('(\d+\.?\d*)').astype(float)
    # Clean up Screen Size - extract numeric value
    df['Screen_Numeric'] = df['Screen Size'].str.extract('(\d+\.?\d*)').astype(float)
    return df

df = load_data()
st.title("🖥️eBay Laptop Listings Analysis")
st.markdown("This dashboard allows you to explore eBay laptop listings data.")
st.divider()

# sidebar filters
st.sidebar.header("Data Exploration")

if st.sidebar.checkbox("Show Dataset Info"):
    st.sidebar.write(f"**Total Rows:** {len(df)}")
    st.sidebar.write(f"**Total Columns:** {len(df.columns)}")
    st.sidebar.write(f"**Price Range:** ${df['Price'].min():.2f} - ${df['Price'].max():.2f}")
st.sidebar.divider()

st.sidebar.header("Filters")
#brand filter
brands = ['All'] + sorted(df['Brand'].dropna().unique().tolist())
selected_brand = st.sidebar.selectbox("Select Brand:", brands)

#price range filter
price_min, price_max = st.sidebar.slider(
    "Price Range ($):",
    min_value=float(df['Price'].min()),
    max_value=float(df['Price'].max()),
    value=(float(df['Price'].min()), float(df['Price'].max()))
)

# RAM filter
ram_options = ['All'] + sorted(df['Ram Size'].dropna().unique().tolist())
selected_ram = st.sidebar.multiselect("Select RAM Size (GB):", ram_options, default=['All'])
# OS filter
os_options = ['All'] + sorted(df['OS'].dropna().unique().tolist())
selected_os = st.sidebar.multiselect("Select Operating System:", os_options, default=['All'])

# Apply filters
filtered_df = df.copy()

if selected_brand != 'All':
    filtered_df = filtered_df[filtered_df['Brand'] == selected_brand]

filtered_df = filtered_df[(filtered_df['Price'] >= price_min) & (filtered_df['Price'] <= price_max)]

if 'All' not in selected_ram and len(selected_ram) > 0:
    filtered_df = filtered_df[filtered_df['Ram Size'].isin(selected_ram)]

if 'All' not in selected_os and len(selected_os) > 0:
    filtered_df = filtered_df[filtered_df['OS'].isin(selected_os)]

st.sidebar.divider()
st.sidebar.write(f"**Filtered Results:** {len(filtered_df)} laptops")

st.header("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_price = filtered_df['Price'].mean()
    st.metric(label="Average Price", value=f"${avg_price:.2f}")

with col2:
    median_price = filtered_df['Price'].median()
    st.metric(label="Median Price", value=f"${median_price:.2f}")

with col3:
    total_listings = len(filtered_df)
    st.metric(label="Total Listings", value=f"{total_listings:,}")

with col4:
    avg_ram = filtered_df['Ram_Numeric'].mean()
    st.metric(label="Avg RAM (GB)", value=f"{avg_ram:.1f}")
st.divider()


st.header("🔍 Data Explorer")
# Display the filtered dataframe
with st.expander("View Filtered Data", expanded=False):
    st.dataframe(filtered_df, use_container_width=True)

#download button for filtered data
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=csv,
    file_name='filtered_ebay_laptops.csv',
    mime='text/csv',
)
st.divider()


st.header("📈📉 Visualizations")
#creating tabs for different visualizations
tab1, tab2, tab3, tab4 = st.tabs(["Price Analysis", "Brand Comparison", "Specifications", "Custom Analysis"])

#tab 1 - price analysis
with tab1:
    st.subheader("Price Distribution")
    
    # Histogram of prices (overall)
    fig_hist = px.histogram(
        filtered_df,
        x='Price',
        nbins=30,
        title='Distribution of Laptop Prices',
        labels={'Price': 'Price ($)', 'count': 'Number of Laptops'},
        color_discrete_sequence=['#636EFA']
    )
    st.plotly_chart(fig_hist, use_container_width=True)
    st.markdown("""
    The price distribution reveals a right-skewed market with the majority of listings 
    concentrated between :blue[_200-600 dollars_], indicating strong demand in the mid-range segment. This concentration 
    presents an opportunity to optimize inventory mix toward budget-conscious consumers while maintaining 
    a selective premium inventory for the high-margin tail above 1000 dollars. The distribution suggests pricing 
    strategies should focus on competitive positioning within the :red[_300-500 dollars_] sweet spot where volume is highest.
    """)

    #box plot (by brand)
    # st.subheader("Price by Brand")
    fig_box = px.box(
        filtered_df,
        x='Brand',
        y='Price',
        title='Price Distribution by Brand',
        labels={'Price': 'Price ($)', 'Brand': 'Brand'}
    )
    st.plotly_chart(fig_box, use_container_width=True)


#tab 2 - brand comparison
with tab2:
    st.subheader("Brand Analysis")
    
    #count of laptops (by brand)
    brand_counts = filtered_df['Brand'].value_counts().reset_index()
    brand_counts.columns = ['Brand', 'Count']
    
    fig_brand = px.bar(
        brand_counts,
        x='Brand',
        y='Count',
        title='Number of Listings by Brand',
        labels={'Count': 'Number of Listings', 'Brand': 'Brand'},
        color='Count',
        color_continuous_scale='Viridis'
    )
    st.plotly_chart(fig_brand, use_container_width=True)
    st.markdown("""
    :blue[HP and Dell] dominate the marketplace in terms of listing volume, representing the majority 
    of available inventory. This high volume suggests strong consumer recognition and resale value for these brands. 
    However, brands like Apple and Microsoft, while lower in volume, command premium average prices (as seen in the 
    next chart), indicating opportunities for higher margins despite lower turnover. Strategic inventory decisions 
    should balance volume leaders for cash flow with premium brands for profitability.
    """)
    
    #average price (by brand)
    st.subheader("Average Price by Brand")
    avg_price_brand = filtered_df.groupby('Brand')['Price'].mean().reset_index()
    avg_price_brand.columns = ['Brand', 'Average Price']
    avg_price_brand['Average Price'] = avg_price_brand['Average Price'].round(2)
    avg_price_brand = avg_price_brand.sort_values('Average Price', ascending=False)
    
    fig_avg_price = px.bar(
        avg_price_brand,
        x='Brand',
        y='Average Price',
        title='Average Price by Brand',
        labels={'Average Price': 'Average Price ($)', 'Brand': 'Brand'},
        color='Average Price',
        color_continuous_scale='Blues'
    )
    st.plotly_chart(fig_avg_price, use_container_width=True)

#tab 3 - specification
with tab3:
    st.subheader("Hardware Specifications")
    
    # Price vs RAM
    fig_ram = px.scatter(
        filtered_df.dropna(subset=['Ram_Numeric']),
        x='Ram_Numeric',
        y='Price',
        color='Brand',
        title='Price vs RAM Size',
        labels={'Ram_Numeric': 'RAM (GB)', 'Price': 'Price ($)'},
        hover_data=['Model', 'Processor']
    )
    st.plotly_chart(fig_ram, use_container_width=True)
    st.markdown("""
    The scatter plot reveals a clear positive correlation between RAM capacity and price, 
    with distinct clustering by brand. Premium brands like Apple command higher prices at equivalent RAM levels, 
    demonstrating brand value beyond specifications. The 8GB-16GB range represents the competitive battleground 
    where price differentiation is most pronounced. This suggests marketing efforts should _emphasize RAM capacity 
    as a key value driver_, particularly for listings in the :blue[16GB+] segment where margins are strongest.
    """)
    
    # Price vs Screen Size
    fig_screen = px.scatter(
        filtered_df.dropna(subset=['Screen_Numeric', 'Ram_Numeric']),
        x='Screen_Numeric',
        y='Price',
        color='Brand',
        size='Ram_Numeric',
        title='Price vs Screen Size (bubble size = RAM)',
        labels={'Screen_Numeric': 'Screen Size (inches)', 'Price': 'Price ($)'},
        hover_data=['Model', 'Processor']
    )
    st.plotly_chart(fig_screen, use_container_width=True)
    
    #operating System (os) distribution
    st.subheader("Operating System Distribution")
    os_counts = filtered_df['OS'].value_counts().reset_index()
    os_counts.columns = ['OS', 'Count']
    
    fig_os = px.pie(
        os_counts,
        values='Count',
        names='OS',
        title='Distribution by Operating System'
    )
    st.plotly_chart(fig_os, use_container_width=True)

#tab 4 - custom analysis
with tab4:
    st.subheader("Build Your Own Chart") 
    col1, col2 = st.columns(2)
    
    with col1:
        chart_type = st.radio(
            "Select Chart Type:",
            ['Scatter Plot', 'Box Plot', 'Bar Chart', 'Histogram']
        )
    
    with col2:
        # Select variables
        numeric_cols = ['Price', 'Ram_Numeric', 'Screen_Numeric']
        categorical_cols = ['Brand', 'OS', 'Processor', 'Storage Type', 'Type']
        
        if chart_type == 'Scatter Plot':
            x_var = st.selectbox("X-axis:", numeric_cols, index=1)
            y_var = st.selectbox("Y-axis:", numeric_cols, index=0)
            color_var = st.selectbox("Color by:", categorical_cols, index=0)
            
            fig_custom = px.scatter(
                filtered_df.dropna(subset=[x_var, y_var]),
                x=x_var,
                y=y_var,
                color=color_var,
                title=f'{y_var} vs {x_var}',
                hover_data=['Model', 'Brand']
            )
            st.plotly_chart(fig_custom, use_container_width=True)
            
        elif chart_type == 'Box Plot':
            x_var = st.selectbox("Category:", categorical_cols, index=0)
            y_var = st.selectbox("Value:", numeric_cols, index=0)
            
            fig_custom = px.box(
                filtered_df,
                x=x_var,
                y=y_var,
                title=f'{y_var} by {x_var}'
            )
            st.plotly_chart(fig_custom, use_container_width=True)
            
        elif chart_type == 'Bar Chart':
            x_var = st.selectbox("Category:", categorical_cols, index=0)
            
            counts = filtered_df[x_var].value_counts().reset_index()
            counts.columns = [x_var, 'Count']
            
            fig_custom = px.bar(
                counts,
                x=x_var,
                y='Count',
                title=f'Count by {x_var}'
            )
            st.plotly_chart(fig_custom, use_container_width=True)
            
        elif chart_type == 'Histogram':
            x_var = st.selectbox("Variable:", numeric_cols, index=0)
            bins = st.slider("Number of Bins:", 10, 50, 30)
            
            fig_custom = px.histogram(
                filtered_df,
                x=x_var,
                nbins=bins,
                title=f'Distribution of {x_var}'
            )
            st.plotly_chart(fig_custom, use_container_width=True)

st.divider()
st.header("Summary Statistics")

with st.expander("View Detailed Statistics"):
    st.write("### Numerical Variables")
    st.dataframe(filtered_df[['Price', 'Ram_Numeric', 'Screen_Numeric']].describe())
    
    st.write("### Top 5 Most Common Processors")
    st.dataframe(filtered_df['Processor'].value_counts().head())
    
    st.write("### Top 5 Most Common Models")
    st.dataframe(filtered_df['Model'].value_counts().head())

st.divider()
st.caption("_eBay Laptop Data Analysis Dashboard_")
st.caption("_Created by Nickolas Bartle_")
