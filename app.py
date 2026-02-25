import streamlit as st
import pandas as pd
import plotly.express as px

# Set the page configuration for the web app
st.set_page_config(page_title="Game Schedule Analyzer", layout="wide")

st.title("Game Schedule Analyzer")
st.write("Upload your schedule CSV file to visualize team locations and matchups.")

# File uploader
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None:
    # Read the CSV file
    df = pd.read_csv(uploaded_file)

    # Check if the required columns exist
    required_columns = ['Away Team', 'Home Team', 'Location']
    if not all(col in df.columns for col in required_columns):
        st.error(f"Error: The CSV must contain the following columns: {', '.join(required_columns)}")
    else:
        st.success("File successfully loaded!")

        st.divider()

        # ---------------------------------------------------------
        # Visualization 1: How many times each team plays at each location
        # ---------------------------------------------------------
        st.subheader("📍 Games Played at Each Location by Team")

        # To count locations accurately, we need to gather both Home and Away instances
        home_df = df[['Home Team', 'Location']].rename(columns={'Home Team': 'Team'})
        away_df = df[['Away Team', 'Location']].rename(columns={'Away Team': 'Team'})
        combined_locations = pd.concat([home_df, away_df])

        # Group by Team and Location, then pivot into a matrix for the heatmap
        loc_counts = combined_locations.groupby(['Team', 'Location']).size().reset_index(name='Games')
        loc_matrix = loc_counts.pivot(index='Team', columns='Location', values='Games').fillna(0)

        # Plotly Heatmap
        fig1 = px.imshow(
        loc_matrix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale='Blues',
        labels=dict(color="Number of Games")
        )
        st.plotly_chart(fig1, use_container_width=True)

        st.divider()

        # ---------------------------------------------------------
        # Visualization 2: How many times each team plays one another
        # ---------------------------------------------------------
        st.subheader("🤝 Head-to-Head Matchups")

        # Get a list of all unique teams
        all_teams = sorted(list(set(df['Away Team']).union(set(df['Home Team']))))

        # Create an empty matrix
        matchup_matrix = pd.DataFrame(0, index=all_teams, columns=all_teams)

        # Populate the matrix
        for index, row in df.iterrows():
            away = row['Away Team']
            home = row['Home Team']
            # Add 1 to both sides of the matchup so the matrix is symmetrical
            matchup_matrix.at[away, home] += 1
            matchup_matrix.at[home, away] += 1

        # Plotly Heatmap
        fig2 = px.imshow(
        matchup_matrix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale='Greens',
        labels=dict(color="Number of Matchups")
        )

        # Optional: Hide the diagonal (teams playing themselves, which is always 0)
        fig2.update_traces(xgap=1, ygap=1)
        st.plotly_chart(fig2, use_container_width=True)
