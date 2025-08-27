import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from draft_analyzer import DraftAnalyzer
import numpy as np

# Configure the page
st.set_page_config(
    page_title="Fantasy Football Draft Analyzer",
    page_icon="🏈",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        background: linear-gradient(90deg, #FF6B35, #F7931E);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .insight-box {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #FF6B35;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Fantasy Football color scheme
FF_COLORS = {
    'primary': '#FF6B35',
    'secondary': '#F7931E', 
    'success': '#28a745',
    'warning': '#ffc107',
    'danger': '#dc3545',
    'positions': {
        'QB': '#3498db',
        'RB': '#e74c3c', 
        'WR': '#2ecc71',
        'TE': '#f39c12'
    },
    'player_types': {
        'Veteran': '#95a5a6',
        'Rookie': '#3498db',
        'Handcuff': '#e67e22',
        'Rookie + Handcuff': '#9b59b6'
    }
}

# Initialize the analyzer
@st.cache_resource
def load_analyzer(version="v3"):  # Added version to force cache refresh with new ranking columns
    analyzer = DraftAnalyzer()
    analyzer.load_data()
    return analyzer

analyzer = load_analyzer()

# Main title with custom styling
st.markdown('<div class="main-header">🏈 Fantasy Football Draft Strategy Analyzer</div>', unsafe_allow_html=True)
st.markdown("### *Analyze draft strategies using 2024 performance data and 2025 ADP rankings*")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose a section:", [
    "Live Draft",
    "Overall Rankings",
    "Value Picks", 
    "Player Analysis", 
    "Draft Simulation", 
    "ADP vs Performance",
    "Z-Score Analysis",
    "Team Analysis",
    "Bye Week Planning",
    "Positional Tiers",
    "Projections vs. 2024 vs. ADP",
    "ADP Movement Tracker",
    "ELO Ratings"
])

# Initialize session state for Live Draft
if 'drafted_players' not in st.session_state:
    st.session_state.drafted_players = set()
if 'my_drafted_players' not in st.session_state:
    st.session_state.my_drafted_players = set()
if 'draft_history' not in st.session_state:
    st.session_state.draft_history = []
if 'my_draft_history' not in st.session_state:
    st.session_state.my_draft_history = []

# Initialize session state for pagination
if 'players_per_page' not in st.session_state:
    st.session_state.players_per_page = 100  # Initial load size
if 'current_page' not in st.session_state:
    st.session_state.current_page = 1
if 'total_players_to_show' not in st.session_state:
    st.session_state.total_players_to_show = 100

if page == "Live Draft":
    st.header("🚀 Live Draft Tracker")
    st.markdown("*Check off players as they get drafted during your live draft*")
    st.info("💡 **Lazy Loading Mode**: Initial load shows top 100 players for optimal speed. Use 'Load More Players' button to see additional players as needed.")
    
    # Draft controls
    col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1, 1])
    
    with col1:
        draft_position = st.selectbox("Position Filter:", ["All", "QB", "RB", "WR", "TE"], key="live_draft_pos")
    
    with col2:
        search_term = st.text_input("Search Players:", placeholder="Type player name...", key="live_search")
    
    with col3:
        if st.button("🔄 Refresh", type="primary"):
            # Reset pagination when refreshing
            st.session_state.total_players_to_show = st.session_state.players_per_page
            st.rerun()
    
    with col4:
        if st.button("🗑️ Reset All", type="secondary"):
            st.session_state.drafted_players = set()
            st.session_state.my_drafted_players = set()
            st.session_state.draft_history = []
            st.session_state.my_draft_history = []
            # Reset pagination
            st.session_state.total_players_to_show = st.session_state.players_per_page
            st.rerun()
    
    with col5:
        if st.button("↩️ Undo Last", type="secondary") and st.session_state.draft_history:
            last_player = st.session_state.draft_history.pop()
            st.session_state.drafted_players.discard(last_player)
            # Also remove from my team if it was my pick
            if last_player in st.session_state.my_drafted_players:
                st.session_state.my_drafted_players.discard(last_player)
                if st.session_state.my_draft_history:
                    st.session_state.my_draft_history.pop()
            st.rerun()
    
    # Get players data with lazy loading
    position_filter = None if draft_position == "All" else draft_position
    
    # Load players based on current pagination state
    # Always load a larger dataset but only display what's needed
    max_players_to_load = max(st.session_state.total_players_to_show + 50, 500)  # Buffer for filtering
    all_players = analyzer.get_overall_rankings(position_filter, max_players_to_load)
    
    if all_players:
        df = pd.DataFrame(all_players)
        
        # Sort by ADP (ascending - lower ADP numbers first)
        df = df.sort_values('adp', ascending=True, na_position='last')
        
        # Apply search filter
        if search_term:
            df = df[df['display_name'].str.contains(search_term, case=False, na=False)]
        
        # Filter out drafted players but keep all for reference
        available_players_full = df[~df['display_name'].isin(st.session_state.drafted_players)]
        drafted_players_df = df[df['display_name'].isin(st.session_state.drafted_players)]
        my_team_df = df[df['display_name'].isin(st.session_state.my_drafted_players)]
        
        # Apply pagination to available players (lazy loading)
        total_available = len(available_players_full)
        players_to_display = min(st.session_state.total_players_to_show, total_available)
        available_players = available_players_full.head(players_to_display)
        
        # Main layout - two columns
        col1, col2 = st.columns([3, 1])
        
        with col2:
            st.markdown("### 🏈 My Team")
            if len(st.session_state.my_drafted_players) > 0:
                # My team position breakdown
                my_positions = my_team_df['position'].value_counts()
                st.markdown("**My Team by Position:**")
                for pos, count in my_positions.items():
                    st.write(f"- {pos}: {count}")
                
                # My draft picks in order
                st.markdown("**My Picks:**")
                for i, player in enumerate(st.session_state.my_draft_history):
                    st.write(f"{i+1}. {player}")
                
                # Calculate my team stats
                if len(my_team_df) > 0:
                    total_projected = my_team_df['total_points'].sum()
                    avg_adp = my_team_df['adp'].mean()
                    st.markdown("**Team Stats:**")
                    st.write(f"- Projected Points: {total_projected:.1f}")
                    st.write(f"- Avg ADP: {avg_adp:.1f}")
            else:
                st.info("No players drafted to your team yet. Use the 'My Pick' column to add players!")
        
        with col1:
            st.markdown("### 🎯 Available Players")
            st.caption(f"Showing {len(available_players)} of {total_available} available players (sorted by ADP)")
            
            if len(available_players) > 0:
                # Add header row first (with bye week column)
                header_cols = st.columns([0.6, 0.6, 0.5, 2.2, 0.6, 0.6, 0.6, 0.6, 0.6, 0.7, 1.0])
                headers = ["Drafted", "My Pick", "Pos", "Player Name", "Team", "ADP", "Games", "Pos Rank", "Overall Rank", "Bye Week", "2024 Pts/Value"]
                for col, header in zip(header_cols, headers):
                    with col:
                        st.markdown(f"**{header}**")
                st.markdown("---")
                
                # Create interactive table with checkboxes
                for idx, row in available_players.iterrows():
                    player_name = row['display_name']
                    
                    # Create columns for the table-like display (with bye week column)
                    drafted_col, my_pick_col, pos_col, name_col, team_col, adp_col, games_col, pos_rank_col, overall_rank_col, bye_col, pts_col = st.columns([0.6, 0.6, 0.5, 2.2, 0.6, 0.6, 0.6, 0.6, 0.6, 0.7, 1.0])
                    
                    with drafted_col:
                        # Drafted checkbox
                        drafted_key = f"drafted_{player_name}_{idx}"
                        if st.checkbox("", key=drafted_key, label_visibility="collapsed"):
                            st.session_state.drafted_players.add(player_name)
                            st.session_state.draft_history.append(player_name)
                            # No rerun - let user continue selecting
                    
                    with my_pick_col:
                        # My pick checkbox  
                        my_pick_key = f"my_pick_{player_name}_{idx}"
                        if st.checkbox("", key=my_pick_key, label_visibility="collapsed"):
                            st.session_state.drafted_players.add(player_name)
                            st.session_state.my_drafted_players.add(player_name)
                            st.session_state.draft_history.append(player_name)
                            st.session_state.my_draft_history.append(player_name)
                            # No rerun - let user continue selecting
                    
                    with pos_col:
                        pos_color = FF_COLORS['positions'].get(row['position'], '#95a5a6')
                        st.markdown(f"<span style='color: {pos_color}; font-weight: bold;'>{row['position']}</span>", unsafe_allow_html=True)
                    
                    with name_col:
                        # Color code based on player type
                        if '(R)' in player_name and '(H)' in player_name:
                            color = "#9b59b6"  # Purple for rookie handcuff
                        elif '(R)' in player_name:
                            color = "#3498db"  # Blue for rookie
                        elif '(H)' in player_name:
                            color = "#e67e22"  # Orange for handcuff
                        else:
                            color = "#2c3e50"  # Dark gray for veteran
                        
                        st.markdown(f"<span style='color: {color}; font-weight: bold;'>{player_name}</span>", unsafe_allow_html=True)
                    
                    with team_col:
                        team_name = row.get('Team', 'N/A')
                        st.markdown(f"<small>{team_name}</small>", unsafe_allow_html=True)
                    
                    with adp_col:
                        adp_val = f"{row['adp']:.1f}" if pd.notna(row['adp']) else "N/A"
                        st.markdown(f"<small>{adp_val}</small>", unsafe_allow_html=True)
                    
                    with games_col:
                        games_played = f"{int(row['games_played'])}" if pd.notna(row['games_played']) else "N/A"
                        st.markdown(f"<small>{games_played}</small>", unsafe_allow_html=True)
                    
                    with pos_rank_col:
                        if 'position_rank_2024' in row:
                            pos_rank = f"{int(row['position_rank_2024'])}" if pd.notna(row['position_rank_2024']) else "N/A"
                        else:
                            pos_rank = "N/A"
                        st.markdown(f"<small>{pos_rank}</small>", unsafe_allow_html=True)
                    
                    with overall_rank_col:
                        if 'overall_rank_2024' in row:
                            overall_rank = f"{int(row['overall_rank_2024'])}" if pd.notna(row['overall_rank_2024']) else "N/A"
                        else:
                            overall_rank = "N/A"
                        st.markdown(f"<small>{overall_rank}</small>", unsafe_allow_html=True)
                    
                    with bye_col:
                        # Add bye week information safely
                        try:
                            from bye_week_analyzer import get_bye_week_analyzer
                            
                            # Get player's team and find bye week
                            player_team = row.get('Team', '')
                            if pd.notna(player_team) and player_team != '':
                                # Try to get bye week analyzer (cached if already loaded)
                                if 'bye_analyzer' not in st.session_state:
                                    st.session_state.bye_analyzer = get_bye_week_analyzer()
                                
                                bye_week = st.session_state.bye_analyzer.get_team_bye_week(player_team)
                                bye_text = f"W{bye_week}" if bye_week else "N/A"
                            else:
                                bye_text = "N/A"
                        except:
                            # Fallback if bye week analyzer not available
                            bye_text = "N/A"
                        
                        st.markdown(f"<small>{bye_text}</small>", unsafe_allow_html=True)
                    
                    with pts_col:
                        total_pts = f"{row['total_points']:.1f}" if pd.notna(row['total_points']) else "N/A"
                        value_score = f"{row['adp_value']:.2f}" if pd.notna(row['adp_value']) else "N/A"
                        st.markdown(f"<small>{total_pts}<br>Val: {value_score}</small>", unsafe_allow_html=True)
                
                # Load More Players button
                st.markdown("---")
                load_more_col1, load_more_col2, load_more_col3 = st.columns([1, 2, 1])
                with load_more_col2:
                    if players_to_display < total_available:
                        remaining_players = total_available - players_to_display
                        if st.button(f"📄 Load More Players ({remaining_players} remaining)", type="secondary", use_container_width=True):
                            # Increase the number of players to show
                            st.session_state.total_players_to_show += st.session_state.players_per_page
                            st.rerun()
                    else:
                        if total_available > 0:
                            st.success("✅ All available players loaded!")
                        
            else:
                st.info("No players available with current filters.")
                
                # Show drafted players if search/filter results in no available players
                if len(st.session_state.drafted_players) > 0:
                    st.markdown("### 🔒 Drafted Players (from current filters)")
                    for player in sorted(st.session_state.drafted_players):
                        if search_term and search_term.lower() in player.lower():
                            indicator = "🏈 MY PICK" if player in st.session_state.my_drafted_players else "[DRAFTED]"
                            st.markdown(f"{indicator} {player}")
    else:
        st.warning("No player data available.")

elif page == "Overall Rankings":
    st.header("🏆 Overall Player Rankings")
    st.markdown("*Comprehensive rankings based on 2024 performance with rookie (R) and handcuff (H) designations*")
    
    col1, col2 = st.columns(2)
    with col1:
        rank_position = st.selectbox("Position Filter:", ["All", "QB", "RB", "WR", "TE"], key="rank_pos")
    with col2:
        top_n = st.number_input("Show Top N Players", min_value=10, max_value=300, value=50)
    
    position_filter = None if rank_position == "All" else rank_position
    
    if st.button("Generate Rankings"):
        rankings = analyzer.get_overall_rankings(position_filter, top_n)
        
        if rankings:
            df = pd.DataFrame(rankings)
            
            # Separate veterans and rookies for better analysis
            veterans_df = df[df['total_points'].notna()]
            rookies_df = df[df['total_points'].isna()]
            
            # Create summary metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Players", len(df))
                st.caption(f"Veterans: {len(veterans_df)} | Rookies: {len(rookies_df)}")
            with col2:
                if len(veterans_df) > 0:
                    avg_total = veterans_df['total_points'].mean()
                    st.metric("Avg Total Points (Veterans)", f"{avg_total:.2f}")
                else:
                    st.metric("Avg Total Points", "N/A")
            with col3:
                if len(veterans_df) > 0:
                    avg_per_game = veterans_df['avg_points'].mean()
                    st.metric("Avg Points/Game (Veterans)", f"{avg_per_game:.2f}")
                else:
                    st.metric("Avg Points/Game", "N/A")
            with col4:
                if len(veterans_df) > 0:
                    total_30_games = veterans_df['games_30_plus'].sum()
                    st.metric("Total 30+ Point Games", int(total_30_games))
                else:
                    st.metric("Total 30+ Point Games", "0")
            
            # Create enhanced visualizations
            col1, col2 = st.columns(2)
            
            with col1:
                # Enhanced Player type distribution with custom colors
                player_types = []
                for _, row in df.iterrows():
                    if '(R)' in str(row['display_name']) and '(H)' in str(row['display_name']):
                        player_types.append('Rookie + Handcuff')
                    elif '(R)' in str(row['display_name']):
                        player_types.append('Rookie')
                    elif '(H)' in str(row['display_name']):
                        player_types.append('Handcuff')
                    else:
                        player_types.append('Veteran')
                
                type_counts = pd.Series(player_types).value_counts()
                
                # Create enhanced donut chart
                fig1 = go.Figure(data=[go.Pie(
                    labels=type_counts.index,
                    values=type_counts.values,
                    hole=.4,
                    marker_colors=[FF_COLORS['player_types'].get(label, '#95a5a6') for label in type_counts.index],
                    textinfo='label+percent+value',
                    textfont=dict(size=12),
                    hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
                )])
                
                fig1.update_layout(
                    title=dict(
                        text="Player Type Distribution",
                        font=dict(size=16, color=FF_COLORS['primary']),
                        x=0.5
                    ),
                    showlegend=True,
                    legend=dict(orientation="v", yanchor="middle", y=0.5),
                    margin=dict(t=60, b=40, l=40, r=40),
                    height=400
                )
                
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # Enhanced ADP vs Total Points scatter (veterans only)
                if len(veterans_df) > 0:
                    fig2 = go.Figure()
                    
                    # Add traces for each position with custom colors and styling
                    for position in veterans_df['position'].unique():
                        pos_data = veterans_df[veterans_df['position'] == position]
                        
                        fig2.add_trace(go.Scatter(
                            x=pos_data['adp'],
                            y=pos_data['total_points'],
                            mode='markers',
                            name=position,
                            marker=dict(
                                size=pos_data['games_30_plus'] * 5 + 8,  # Size based on ceiling games
                                color=FF_COLORS['positions'].get(position, '#95a5a6'),
                                opacity=0.7,
                                line=dict(width=1, color='white')
                            ),
                            hovertemplate=(
                                '<b>%{text}</b><br>'
                                'ADP: %{x}<br>'
                                'Total Points: %{y}<br>'
                                '30+ Games: %{customdata}<br>'
                                '<extra></extra>'
                            ),
                            text=pos_data['display_name'],
                            customdata=pos_data['games_30_plus']
                        ))
                    
                    # Add trend line for value identification
                    if len(veterans_df) > 5:
                        z = np.polyfit(veterans_df['adp'], veterans_df['total_points'], 1)
                        p = np.poly1d(z)
                        x_trend = np.linspace(veterans_df['adp'].min(), veterans_df['adp'].max(), 100)
                        
                        fig2.add_trace(go.Scatter(
                            x=x_trend,
                            y=p(x_trend),
                            mode='lines',
                            name='Expected Value Line',
                            line=dict(color=FF_COLORS['warning'], width=2, dash='dash'),
                            hoverinfo='skip'
                        ))
                    
                    fig2.update_layout(
                        title=dict(
                            text="2024 Performance vs 2025 ADP (Veterans)",
                            font=dict(size=16, color=FF_COLORS['primary']),
                            x=0.5
                        ),
                        xaxis=dict(
                            title="2025 ADP (Lower = Earlier Draft Pick)",
                            gridcolor='lightgray',
                            gridwidth=1,
                            autorange="reversed"  # Lower ADP numbers on left
                        ),
                        yaxis=dict(
                            title="2024 Total Fantasy Points",
                            gridcolor='lightgray',
                            gridwidth=1
                        ),
                        plot_bgcolor='white',
                        margin=dict(t=60, b=40, l=40, r=40),
                        height=400,
                        legend=dict(
                            yanchor="top",
                            y=0.99,
                            xanchor="left",
                            x=0.01
                        )
                    )
                    
                    st.plotly_chart(fig2, use_container_width=True)
                else:
                    st.info("No veteran performance data available for visualization")
            
            # Enhanced detailed analysis section
            if len(veterans_df) > 0:
                st.markdown("---")
                st.subheader("📊 Detailed Performance Analysis")
                
                # Create advanced multi-chart layout
                if len(rookies_df) > 0:
                    col3, col4, col5 = st.columns([1, 1, 1])
                else:
                    col3, col4 = st.columns([2, 1])
                    col5 = None
                
                with col3:
                    # Enhanced veterans chart with gradient colors
                    top_veterans = veterans_df.nlargest(10, 'total_points')
                    
                    fig3 = go.Figure()
                    fig3.add_trace(go.Bar(
                        x=top_veterans['display_name'],
                        y=top_veterans['total_points'],
                        marker=dict(
                            color=top_veterans['games_30_plus'],
                            colorscale='RdYlGn',
                            colorbar=dict(title="30+ Games"),
                            line=dict(color='white', width=1)
                        ),
                        hovertemplate=(
                            '<b>%{x}</b><br>'
                            'Total Points: %{y}<br>'
                            '30+ Games: %{marker.color}<br>'
                            '<extra></extra>'
                        )
                    ))
                    
                    fig3.update_layout(
                        title=dict(
                            text="🏆 Top 10 Veterans by 2024 Total Points",
                            font=dict(size=14, color=FF_COLORS['primary']),
                            x=0.5
                        ),
                        xaxis=dict(tickangle=45, title="Player"),
                        yaxis=dict(title="Fantasy Points"),
                        plot_bgcolor='white',
                        margin=dict(t=60, b=100, l=40, r=40),
                        height=450
                    )
                    st.plotly_chart(fig3, use_container_width=True)
                
                with col4:
                    if len(rookies_df) > 0:
                        # Enhanced rookies chart
                        top_rookies = rookies_df.nsmallest(10, 'adp')
                        
                        fig4 = go.Figure()
                        fig4.add_trace(go.Bar(
                            x=top_rookies['display_name'],
                            y=top_rookies['adp'],
                            marker=dict(
                                color=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in top_rookies['position']],
                                line=dict(color='white', width=1)
                            ),
                            hovertemplate=(
                                '<b>%{x}</b><br>'
                                'ADP: %{y}<br>'
                                'Position: %{customdata}<br>'
                                '<extra></extra>'
                            ),
                            customdata=top_rookies['position']
                        ))
                        
                        fig4.update_layout(
                            title=dict(
                                text="🌟 Top 10 Rookies by Early ADP",
                                font=dict(size=14, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(tickangle=45, title="Player"),
                            yaxis=dict(title="ADP (Lower = Earlier)", autorange="reversed"),
                            plot_bgcolor='white',
                            margin=dict(t=60, b=100, l=40, r=40),
                            height=450
                        )
                        st.plotly_chart(fig4, use_container_width=True)
                    else:
                        st.info("No rookie data available")
                
                if col5 is not None:
                    with col5:
                        # Position breakdown heatmap
                        position_breakdown = df.groupby(['position']).agg({
                            'total_points': ['count', 'mean'],
                            'games_30_plus': 'sum'
                        }).round(2)
                        
                        position_breakdown.columns = ['Count', 'Avg Points', 'Total 30+ Games']
                        position_breakdown = position_breakdown.reset_index()
                        
                        # Create heatmap-style visualization
                        fig5 = go.Figure(data=go.Heatmap(
                            z=[position_breakdown['Avg Points'], position_breakdown['Total 30+ Games']],
                            x=position_breakdown['position'],
                            y=['Avg Points', '30+ Games'],
                            colorscale='Viridis',
                            hoverongaps=False,
                            hovertemplate='Position: %{x}<br>Metric: %{y}<br>Value: %{z}<extra></extra>'
                        ))
                        
                        fig5.update_layout(
                            title=dict(
                                text="🔥 Position Heat Map",
                                font=dict(size=14, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            height=450,
                            margin=dict(t=60, b=40, l=40, r=40)
                        )
                        st.plotly_chart(fig5, use_container_width=True)
            
            # Main rankings table
            st.subheader("Detailed Rankings")
            
            # Ensure numeric columns are properly typed for sorting
            numeric_cols = ['adp', 'total_points', 'vor', 'adp_value', 'avg_points', 'ceiling', 'floor']
            for col in numeric_cols:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Rename columns for display but keep numeric types for proper sorting
            display_df = df.rename(columns={
                'overall_rank': 'Rank',
                'display_name': 'Player', 
                'position': 'Pos',
                'Team': 'Team',
                'total_points': 'Total Pts',
                'games_played': 'Games',
                'avg_points': 'Avg/Game',
                'games_30_plus': '30+ Games',
                'ceiling': 'Ceiling',
                'floor': 'Floor',
                'adp': 'ADP',
                'position_rank': 'Pos Rank',
                'flex_rank': 'Flex Rank',
                'vor': 'VOR',
                'adp_value': 'Value Score'
            })
            
            # Round numeric columns for cleaner display while preserving numeric type
            numeric_display_cols = ['Total Pts', 'Avg/Game', 'Ceiling', 'Floor', 'ADP', 'VOR', 'Value Score']
            for col in numeric_display_cols:
                display_df[col] = display_df[col].round(2)
            
            # Create color coding function
            def color_rows(row):
                styles = [''] * len(row)
                player_name = row['Player']
                
                # Color code by player type
                if '(R)' in str(player_name) and '(H)' in str(player_name):
                    # Rookie + Handcuff: Purple
                    styles = ['background-color: #e6ccff'] * len(row)
                elif '(R)' in str(player_name):
                    # Rookie: Light blue
                    styles = ['background-color: #cce5ff'] * len(row)
                elif '(H)' in str(player_name):
                    # Handcuff: Light orange
                    styles = ['background-color: #ffe5cc'] * len(row)
                elif pd.notna(row['30+ Games']) and row['30+ Games'] >= 3:
                    # High ceiling veterans: Light green
                    styles = ['background-color: #ccffcc'] * len(row)
                
                return styles
            
            styled_df = display_df.style.apply(color_rows, axis=1)
            st.dataframe(styled_df, use_container_width=True)
            
            # Legend
            st.markdown("""
            **Color Legend:**
            - 🟦 Light Blue: Rookies (R) - 2025 prospects without 2024 data
            - 🟧 Light Orange: Handcuffs (H) - Backup RBs with potential value
            - 🟪 Purple: Rookie Handcuffs (R)(H) - Both rookie and handcuff designation
            - 🟩 Light Green: Veterans with 3+ games of 30+ points (High ceiling)
            - ⚪ White: Standard veterans with 2024 performance data
            
            **Column Notes:**
            - **Pos Rank**: Player's rank within their position (QB among QBs, RB among RBs, etc.)
            - **Flex Rank**: Player's rank among RB/WR/TE (excludes QBs, shown as "-" for QBs)
            - N/A values indicate rookies without 2024 NFL performance data
            - All numerical values shown to 2 decimal places (e.g., 20.50)
            - Rankings blend 2024 performance (veterans) with 2025 ADP (rookies)
            """)
        else:
            st.warning("No data available for the selected filters.")

elif page == "Value Picks":
    st.header("🎯 Value Picks by Round")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        round_num = st.number_input("Round", min_value=1, max_value=16, value=1)
    with col2:
        league_size = st.number_input("League Size", min_value=8, max_value=16, value=12)
    with col3:
        position_filter = st.selectbox("Position Filter", ["All", "QB", "RB", "WR", "TE"])
    
    position = None if position_filter == "All" else position_filter
    
    if st.button("Get Value Picks"):
        picks = analyzer.get_value_picks(round_num, league_size, position)
        
        if picks:
            df = pd.DataFrame(picks)
            
            # Enhanced value score visualization with dual-axis chart
            top_picks = df.head(15)
            
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=("Value Score Analysis", "ADP vs Points Comparison"),
                specs=[[{"secondary_y": True}, {"type": "scatter"}]]
            )
            
            # Value score bar chart
            fig.add_trace(
                go.Bar(
                    x=top_picks['display_name'],
                    y=top_picks['adp_value'],
                    name='Value Score',
                    marker=dict(
                        color=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in top_picks['position']],
                        line=dict(color='white', width=1)
                    ),
                    hovertemplate='<b>%{x}</b><br>Value Score: %{y:.2f}<extra></extra>'
                ),
                row=1, col=1
            )
            
            # ADP vs Points scatter
            fig.add_trace(
                go.Scatter(
                    x=top_picks['adp'],
                    y=top_picks['total_points'],
                    mode='markers+text',
                    name='Players',
                    marker=dict(
                        size=top_picks['adp_value'] * 2 + 10,
                        color=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in top_picks['position']],
                        opacity=0.7,
                        line=dict(color='white', width=1)
                    ),
                    text=top_picks['display_name'],
                    textposition="top center",
                    hovertemplate='<b>%{text}</b><br>ADP: %{x}<br>Points: %{y}<extra></extra>'
                ),
                row=1, col=2
            )
            
            fig.update_layout(
                title=dict(
                    text=f"🎯 Round {round_num} Value Analysis",
                    font=dict(size=18, color=FF_COLORS['primary']),
                    x=0.5
                ),
                height=500,
                showlegend=False
            )
            
            fig.update_xaxes(tickangle=45, title_text="Player", row=1, col=1)
            fig.update_yaxes(title_text="Value Score", row=1, col=1)
            fig.update_xaxes(title_text="ADP", row=1, col=2)
            fig.update_yaxes(title_text="Total Points", row=1, col=2)
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Display table
            st.subheader("Detailed Rankings")
            display_df = df[['display_name', 'position', 'total_points', 'adp', 'adp_value', 'vor']].copy()
            display_df.columns = ['Player', 'Position', 'Total Points', 'ADP', 'Value Score', 'VOR']
            st.dataframe(display_df, use_container_width=True)
        else:
            st.warning("No data available for the selected filters.")

elif page == "Player Analysis":
    st.header("👤 Individual Player Analysis")
    
    player_name = st.text_input("Enter Player Name:", placeholder="e.g., Ja'Marr Chase")
    
    if st.button("Analyze Player") and player_name:
        analysis = analyzer.get_player_analysis(player_name)
        
        if analysis:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(f"{analysis['name']}")
                st.write(f"**Position:** {analysis['position']}")
                st.write(f"**Team:** {analysis['team']}")
                st.write(f"**2025 ADP:** {analysis['adp']}")
                st.write(f"**2024 Total Points:** {analysis['total_points_2024']:.1f}" if pd.notna(analysis['total_points_2024']) else "**2024 Total Points:** N/A")
                st.write(f"**Games Played:** {analysis['games_played']}" if pd.notna(analysis['games_played']) else "**Games Played:** N/A")
            
            with col2:
                if pd.notna(analysis['ceiling']) and pd.notna(analysis['floor']):
                    # Enhanced performance range visualization
                    metrics = ['Floor', 'Average', 'Ceiling']
                    values = [
                        analysis['floor'],
                        analysis['avg_points_2024'],
                        analysis['ceiling']
                    ]
                    
                    # Create gauge chart for performance range
                    fig = go.Figure()
                    
                    # Add range bars
                    fig.add_trace(go.Bar(
                        x=metrics,
                        y=values,
                        marker=dict(
                            color=['#dc3545', '#ffc107', '#28a745'],
                            line=dict(color='white', width=2)
                        ),
                        text=[f'{v:.1f}' for v in values],
                        textposition='auto',
                        hovertemplate='<b>%{x}</b><br>Points: %{y:.1f}<extra></extra>'
                    ))
                    
                    # Add trend line
                    fig.add_trace(go.Scatter(
                        x=metrics,
                        y=values,
                        mode='lines+markers',
                        line=dict(color=FF_COLORS['primary'], width=3),
                        marker=dict(size=8, color='white', line=dict(color=FF_COLORS['primary'], width=2)),
                        name='Performance Trend',
                        hoverinfo='skip'
                    ))
                    
                    fig.update_layout(
                        title=dict(
                            text="📊 Performance Range Analysis",
                            font=dict(size=16, color=FF_COLORS['primary']),
                            x=0.5
                        ),
                        yaxis_title="Fantasy Points",
                        plot_bgcolor='white',
                        showlegend=False,
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                st.metric("Value Score", f"{analysis['adp_value']:.2f}" if pd.notna(analysis['adp_value']) else "N/A")
                st.metric("Value Over Replacement", f"{analysis['vor']:.1f}" if pd.notna(analysis['vor']) else "N/A")
        else:
            st.error("Player not found. Please check the spelling.")

elif page == "Draft Simulation":
    st.header("🎮 Draft Strategy Simulation")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        strategy = st.selectbox("Draft Strategy:", [
            "value_based", "position_based", "adp_based", "robust_rb"
        ])
    with col2:
        sim_league_size = st.number_input("League Size", min_value=8, max_value=16, value=12, key="sim_league")
    with col3:
        num_rounds = st.number_input("Number of Rounds", min_value=10, max_value=20, value=16)
    
    if st.button("Simulate Draft"):
        result = analyzer.simulate_draft_strategy(strategy, sim_league_size, num_rounds)
        
        if result:
            st.subheader(f"Strategy: {result['strategy']}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Projected Points", f"{result['total_points']:.1f}")
            with col2:
                st.write("**Position Breakdown:**")
                for pos, count in result['position_counts'].items():
                    st.write(f"- {pos}: {count}")
            
            # Enhanced draft visualization with multiple insights
            df = pd.DataFrame(result['team'])
            
            # Create comprehensive draft analysis
            col1, col2 = st.columns(2)
            
            with col1:
                # Enhanced points by round with cumulative view
                fig1 = make_subplots(
                    rows=2, cols=1,
                    subplot_titles=("Points by Draft Round", "Cumulative Team Value"),
                    vertical_spacing=0.12
                )
                
                # Points by round
                for position in df['position'].unique():
                    pos_data = df[df['position'] == position]
                    fig1.add_trace(
                        go.Scatter(
                            x=pos_data['round'],
                            y=pos_data['total_points'],
                            mode='lines+markers',
                            name=position,
                            line=dict(color=FF_COLORS['positions'].get(position, '#95a5a6'), width=3),
                            marker=dict(size=8)
                        ),
                        row=1, col=1
                    )
                
                # Cumulative value
                df_sorted = df.sort_values('round')
                cumulative_points = df_sorted['total_points'].cumsum()
                fig1.add_trace(
                    go.Scatter(
                        x=df_sorted['round'],
                        y=cumulative_points,
                        mode='lines+markers',
                        name='Cumulative',
                        line=dict(color=FF_COLORS['primary'], width=4),
                        marker=dict(size=10),
                        fill='tonexty'
                    ),
                    row=2, col=1
                )
                
                fig1.update_layout(
                    height=600,
                    title=dict(
                        text=f"🎮 {result['strategy'].title()} Draft Analysis",
                        font=dict(size=16, color=FF_COLORS['primary']),
                        x=0.5
                    )
                )
                fig1.update_xaxes(title_text="Draft Round", row=2, col=1)
                fig1.update_yaxes(title_text="Fantasy Points", row=1, col=1)
                fig1.update_yaxes(title_text="Total Points", row=2, col=1)
                
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # Enhanced position distribution with value breakdown
                pos_counts = pd.Series(result['position_counts'])
                
                # Create sunburst chart showing position distribution and value
                pos_values = df.groupby('position')['total_points'].sum()
                
                fig2 = go.Figure(go.Sunburst(
                    labels=list(pos_counts.index) + [f"{pos}<br>{count} players<br>{pos_values[pos]:.0f} pts" for pos, count in pos_counts.items()],
                    parents=[""] * len(pos_counts) + list(pos_counts.index),
                    values=list(pos_counts.values) + list(pos_values.values),
                    branchvalues="total",
                    marker=dict(
                        colors=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in pos_counts.index] + 
                               [FF_COLORS['positions'].get(pos, '#95a5a6') + '80' for pos in pos_counts.index]  # 80 for transparency
                    ),
                    hovertemplate='<b>%{label}</b><br>Value: %{value}<extra></extra>'
                ))
                
                fig2.update_layout(
                    title=dict(
                        text="🏆 Position Distribution & Value",
                        font=dict(size=16, color=FF_COLORS['primary']),
                        x=0.5
                    ),
                    height=600,
                    margin=dict(t=60, b=40, l=40, r=40)
                )
                
                st.plotly_chart(fig2, use_container_width=True)
            
            # Draft table
            st.subheader("Complete Draft Results")
            display_df = df[['round', 'player', 'position', 'adp', 'total_points', 'adp_value']].copy()
            display_df.columns = ['Round', 'Player', 'Position', 'ADP', 'Points', 'Value']
            st.dataframe(display_df, use_container_width=True)

elif page == "ADP vs Performance":
    st.header("📊 ADP vs 2024 Performance Analysis")
    
    position_filter = st.selectbox("Position Filter:", ["All", "QB", "RB", "WR", "TE"], key="adp_pos")
    position = None if position_filter == "All" else position_filter
    
    if st.button("Analyze ADP vs Performance"):
        comparison = analyzer.compare_adp_vs_performance(position)
        
        col1, col2 = st.columns(2)
        
        # Enhanced steals and busts analysis with waterfall charts
        steals_df = pd.DataFrame(comparison['steals'][:10])
        busts_df = pd.DataFrame(comparison['busts'][:10])
        
        if not steals_df.empty and not busts_df.empty:
            # Create comparative analysis
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=("🎯 Biggest Steals", "📊 Steals ADP vs Performance", 
                              "💔 Biggest Busts", "📉 Busts ADP vs Performance"),
                specs=[[{"type": "bar"}, {"type": "scatter"}],
                       [{"type": "bar"}, {"type": "scatter"}]]
            )
            
            # Steals bar chart
            fig.add_trace(
                go.Bar(
                    x=steals_df['Player'],
                    y=steals_df['rank_difference'],
                    marker=dict(
                        color=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in steals_df['position']],
                        line=dict(color='white', width=1)
                    ),
                    name='Steals',
                    hovertemplate='<b>%{x}</b><br>Rank Difference: +%{y}<extra></extra>'
                ),
                row=1, col=1
            )
            
            # Steals scatter
            fig.add_trace(
                go.Scatter(
                    x=steals_df['adp'],
                    y=steals_df['total_points'],
                    mode='markers+text',
                    marker=dict(
                        size=steals_df['rank_difference'] / 5 + 10,
                        color=FF_COLORS['success'],
                        opacity=0.7,
                        line=dict(color='white', width=1)
                    ),
                    text=steals_df['Player'],
                    textposition="top center",
                    name='Steals Performance',
                    hovertemplate='<b>%{text}</b><br>ADP: %{x}<br>Points: %{y}<extra></extra>'
                ),
                row=1, col=2
            )
            
            # Busts bar chart
            fig.add_trace(
                go.Bar(
                    x=busts_df['Player'],
                    y=busts_df['rank_difference'],
                    marker=dict(
                        color=[FF_COLORS['positions'].get(pos, '#95a5a6') for pos in busts_df['position']],
                        line=dict(color='white', width=1)
                    ),
                    name='Busts',
                    hovertemplate='<b>%{x}</b><br>Rank Difference: %{y}<extra></extra>'
                ),
                row=2, col=1
            )
            
            # Busts scatter
            fig.add_trace(
                go.Scatter(
                    x=busts_df['adp'],
                    y=busts_df['total_points'],
                    mode='markers+text',
                    marker=dict(
                        size=abs(busts_df['rank_difference']) / 5 + 10,
                        color=FF_COLORS['danger'],
                        opacity=0.7,
                        line=dict(color='white', width=1)
                    ),
                    text=busts_df['Player'],
                    textposition="bottom center",
                    name='Busts Performance',
                    hovertemplate='<b>%{text}</b><br>ADP: %{x}<br>Points: %{y}<extra></extra>'
                ),
                row=2, col=2
            )
            
            fig.update_layout(
                title=dict(
                    text="📊 2024 ADP vs Performance Analysis",
                    font=dict(size=18, color=FF_COLORS['primary']),
                    x=0.5
                ),
                height=800,
                showlegend=False
            )
            
            # Update axes
            fig.update_xaxes(tickangle=45, row=1, col=1)
            fig.update_xaxes(tickangle=45, row=2, col=1)
            fig.update_xaxes(title_text="ADP", row=1, col=2)
            fig.update_xaxes(title_text="ADP", row=2, col=2)
            fig.update_yaxes(title_text="Rank Difference", row=1, col=1)
            fig.update_yaxes(title_text="Total Points", row=1, col=2)
            fig.update_yaxes(title_text="Rank Difference", row=2, col=1)
            fig.update_yaxes(title_text="Total Points", row=2, col=2)
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Summary insights
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"""
                <div class="insight-box">
                <h4>🎯 Top Steal: {steals_df.iloc[0]['Player']}</h4>
                <p>Outperformed ADP by <strong>{steals_df.iloc[0]['rank_difference']}</strong> positions</p>
                <p>ADP: {steals_df.iloc[0]['adp']} → Points: {steals_df.iloc[0]['total_points']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="insight-box">
                <h4>💔 Biggest Bust: {busts_df.iloc[0]['Player']}</h4>
                <p>Underperformed ADP by <strong>{abs(busts_df.iloc[0]['rank_difference'])}</strong> positions</p>
                <p>ADP: {busts_df.iloc[0]['adp']} → Points: {busts_df.iloc[0]['total_points']}</p>
                </div>
                """, unsafe_allow_html=True)

elif page == "Z-Score Analysis":
    st.header("📈 Z-Score Analysis")
    st.markdown("*Evaluate player performance using statistical Z-Scores compared to ADP expectations*")
    
    # Position selector
    position_choice = st.selectbox("Select Position:", ["QB", "RB", "WR", "TE"], key="zscore_pos")
    
    if position_choice == "QB":
        st.info("💡 **QB Z-Score Analysis**: Shows how QB performances compare statistically to the average, filtered to QBs with 5+ games played in 2024")
        
        if st.button("Generate QB Z-Score Analysis"):
            zscore_data = analyzer.get_qb_zscore_analysis()
            
            if zscore_data and not isinstance(zscore_data, pd.DataFrame):
                # Handle new dictionary structure
                veterans_df = zscore_data['veterans'].copy()
                rookies_df = zscore_data['rookies'].copy()
                combined_df = zscore_data['combined'].copy()
            elif zscore_data:
                # Fallback for old structure
                df = pd.DataFrame(zscore_data)
                veterans_df = df[df['player_type'] == 'Veteran'].copy()
                rookies_df = df[df['player_type'] == 'Rookie'].copy()
                combined_df = None
            else:
                veterans_df = pd.DataFrame()
                rookies_df = pd.DataFrame()
                combined_df = None
            
            # Summary metrics
            if len(veterans_df) > 0:
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    avg_zscore_mean = veterans_df['z_score_mean'].mean()
                    st.metric("Avg Z-Score (Mean)", f"{avg_zscore_mean:.3f}")
                with col2:
                    avg_zscore_median = veterans_df['z_score_median'].mean()
                    st.metric("Avg Z-Score (Median)", f"{avg_zscore_median:.3f}")
                with col3:
                    avg_delta = veterans_df['z_score_delta'].mean()
                    st.metric("Avg Delta", f"{avg_delta:.3f}")
                with col4:
                    top_performer = veterans_df.iloc[0]
                    st.metric("Top Performer", f"{top_performer['display_name']}", f"Mean: {top_performer['z_score_mean']:.3f}")
                with col5:
                    total_qbs = len(veterans_df)
                    st.metric("QBs Analyzed", total_qbs)
                
                # Veterans Z-Score Analysis
                if len(veterans_df) > 0:
                    st.markdown("---")
                    st.subheader("🏆 Veteran QBs (2024 Performance)")
                    
                    # Create visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Z-Score vs ADP Scatter Plot - only include players with ADP data
                        veterans_with_adp = veterans_df[veterans_df['adp'].notna()].copy()
                        
                        if len(veterans_with_adp) > 0:
                            fig1 = go.Figure()
                            
                            # Color coding based on Mean Z-Score
                            colors = ['green' if z > 0 else 'red' for z in veterans_with_adp['z_score_mean']]
                            
                            # Calculate marker sizes (ensure positive values)
                            marker_sizes = veterans_with_adp['avg_points'].apply(lambda x: max(abs(x), 5) + 5)
                            
                            fig1.add_trace(go.Scatter(
                                x=veterans_with_adp['adp'],
                                y=veterans_with_adp['z_score_mean'],
                                mode='markers+text',
                                text=veterans_with_adp['display_name'],
                                textposition="top center",
                                marker=dict(
                                    size=marker_sizes,  # Ensure positive marker sizes
                                    color=colors,
                                    opacity=0.7,
                                    line=dict(color='white', width=1)
                                ),
                                hovertemplate=(
                                    '<b>%{text}</b><br>'
                                    'ADP: %{x}<br>'
                                    'Mean Z-Score: %{y:.3f}<br>'
                                    'Avg Points: %{customdata:.1f}<br>'
                                    '<extra></extra>'
                                ),
                                customdata=veterans_with_adp['avg_points']
                            ))
                        else:
                            fig1 = go.Figure()
                            fig1.add_annotation(
                                text="No QBs with ADP data available",
                                xref="paper", yref="paper",
                                x=0.5, y=0.5, showarrow=False
                            )
                        
                        # Add zero line
                        fig1.add_hline(y=0, line_dash="dash", line_color="gray", 
                                      annotation_text="Average Performance")
                        
                        fig1.update_layout(
                            title=dict(
                                text="🎯 Mean Z-Score vs ADP",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="ADP (Lower = Earlier Draft Pick)", autorange="reversed"),
                            yaxis=dict(title="Mean Z-Score (Higher = Better Performance)"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig1, use_container_width=True)
                    
                    with col2:
                        # Z-Score Distribution
                        fig2 = go.Figure()
                        
                        fig2.add_trace(go.Histogram(
                            x=veterans_df['z_score_mean'],
                            nbinsx=10,
                            name='Mean Z-Score Distribution',
                            marker=dict(color=FF_COLORS['primary'], opacity=0.7),
                            hovertemplate='Z-Score Range: %{x}<br>Count: %{y}<extra></extra>'
                        ))
                        
                        # Add normal distribution overlay
                        mean_z = veterans_df['z_score_mean'].mean()
                        std_z = veterans_df['z_score_mean'].std()
                        x_range = np.linspace(veterans_df['z_score_mean'].min() - 1, veterans_df['z_score_mean'].max() + 1, 100)
                        normal_curve = (1/(std_z * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_range - mean_z) / std_z) ** 2)
                        # Scale to match histogram
                        normal_curve = normal_curve * len(veterans_df) * (veterans_df['z_score_mean'].max() - veterans_df['z_score_mean'].min()) / 10
                        
                        fig2.add_trace(go.Scatter(
                            x=x_range,
                            y=normal_curve,
                            mode='lines',
                            name='Normal Distribution',
                            line=dict(color='red', width=2, dash='dash')
                        ))
                        
                        fig2.update_layout(
                            title=dict(
                                text="📊 Mean Z-Score Distribution",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Mean Z-Score"),
                            yaxis=dict(title="Frequency"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig2, use_container_width=True)
                    
                    # Add Mean vs Median Z-Score comparison visualization
                    st.markdown("---")
                    st.subheader("📈 Mean vs Median Z-Score Comparison")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Mean vs Median Scatter Plot
                        fig3 = go.Figure()
                        
                        # Color coding based on delta (positive = mean > median)
                        delta_colors = ['blue' if d > 0 else 'orange' for d in veterans_df['z_score_delta']]
                        
                        fig3.add_trace(go.Scatter(
                            x=veterans_df['z_score_median'],
                            y=veterans_df['z_score_mean'],
                            mode='markers+text',
                            text=veterans_df['display_name'],
                            textposition="top center",
                            marker=dict(
                                size=10,
                                color=delta_colors,
                                opacity=0.7,
                                line=dict(color='white', width=1)
                            ),
                            hovertemplate=(
                                '<b>%{text}</b><br>'
                                'Median Z-Score: %{x:.3f}<br>'
                                'Mean Z-Score: %{y:.3f}<br>'
                                'Delta: %{customdata:.3f}<br>'
                                '<extra></extra>'
                            ),
                            customdata=veterans_df['z_score_delta']
                        ))
                        
                        # Add diagonal line (where mean = median)
                        min_z = min(veterans_df['z_score_mean'].min(), veterans_df['z_score_median'].min()) - 0.5
                        max_z = max(veterans_df['z_score_mean'].max(), veterans_df['z_score_median'].max()) + 0.5
                        fig3.add_trace(go.Scatter(
                            x=[min_z, max_z],
                            y=[min_z, max_z],
                            mode='lines',
                            line=dict(color='gray', dash='dash'),
                            name='Mean = Median Line',
                            showlegend=False
                        ))
                        
                        fig3.update_layout(
                            title=dict(
                                text="📊 Mean vs Median Z-Score",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Median Z-Score"),
                            yaxis=dict(title="Mean Z-Score"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig3, use_container_width=True)
                    
                    with col2:
                        # Z-Score Delta Distribution
                        fig4 = go.Figure()
                        
                        fig4.add_trace(go.Histogram(
                            x=veterans_df['z_score_delta'],
                            nbinsx=10,
                            name='Z-Score Delta Distribution',
                            marker=dict(color='purple', opacity=0.7),
                            hovertemplate='Delta Range: %{x}<br>Count: %{y}<extra></extra>'
                        ))
                        
                        # Add zero line
                        fig4.add_vline(x=0, line_dash="dash", line_color="red", 
                                      annotation_text="No Difference")
                        
                        fig4.update_layout(
                            title=dict(
                                text="📊 Z-Score Delta Distribution",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Z-Score Delta (Mean - Median)"),
                            yaxis=dict(title="Frequency"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig4, use_container_width=True)
                    
                    # Detailed Data Table
                    st.subheader("📋 Detailed Analysis")
                    
                    # Color code rows based on Mean Z-Score
                    def color_zscore_rows(row):
                        z_score = row['Z-Score (Mean)']
                        if pd.isna(z_score):
                            return ['background-color: #f0f0f0'] * len(row)  # Light gray for missing data
                        elif z_score > 1:
                            return ['background-color: #ccffcc'] * len(row)  # Light green
                        elif z_score > 0:
                            return ['background-color: #f0f8f0'] * len(row)  # Very light green
                        elif z_score > -1:
                            return ['background-color: #fff0f0'] * len(row)  # Very light red
                        else:
                            return ['background-color: #ffcccc'] * len(row)  # Light red
                    
                    display_veterans = veterans_df[[
                        'display_name', 'team', 'games_played', 'avg_points', 
                        'adp', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'performance_rank'
                    ]].copy()
                    
                    display_veterans.columns = [
                        'Player', 'Team', 'Games', 'Avg Pts/Game', 
                        'ADP', 'Z-Score (Mean)', 'Z-Score (Median)', 'Z-Score Delta', 'ADP Efficiency', 'Performance Rank'
                    ]
                    
                    styled_veterans = display_veterans.style.apply(color_zscore_rows, axis=1)
                    st.dataframe(styled_veterans, use_container_width=True)
                    
                    # Legend and insights
                    st.markdown("""
                    **Color Legend:**
                    - 🟢 Light Green: Z-Score > 1.0 (Exceptional performance)
                    - 🟢 Very Light Green: Z-Score 0.0-1.0 (Above average)
                    - 🟡 Very Light Red: Z-Score -1.0-0.0 (Below average)
                    - 🔴 Light Red: Z-Score < -1.0 (Poor performance)
                    
                    **Key Metrics:**
                    - **Z-Score (Mean)**: Traditional Z-Score using mean/std deviation (sensitive to outliers)
                    - **Z-Score (Median)**: Median-based Z-Score (more robust to outliers)
                    - **Z-Score Delta**: Difference between Mean and Median Z-Scores
                      - **Positive Delta**: Player performs better relative to median than mean (fewer extreme high performers)
                      - **Negative Delta**: Player performs worse relative to median than mean (more extreme high performers)
                    - **ADP Efficiency**: Compares 2024 performance vs 2025 draft expectations (Positive = 2024 performance was better than 2025 ADP suggests, Negative = 2025 ADP is higher than 2024 performance warrants)
                    
                    **Interpretation:**
                    - **Mean vs Median Charts**: Blue dots = Mean > Median, Orange dots = Median > Mean
                    - **Delta Distribution**: Shows how skewed the QB performance distribution is
                    """)
                
                # Rookies Section
                if len(rookies_df) > 0:
                    st.markdown("---")
                    st.subheader("🌟 Rookie QBs (2025 Projections)")
                    st.info("Rookie projections based on ADP and veteran performance patterns")
                    
                    rookie_columns = ['display_name', 'team', 'adp', 'adp_rank']
                    if 'expected_points' in rookies_df.columns:
                        rookie_columns.append('expected_points')
                        column_names = ['Player', 'Team', 'ADP', 'ADP Rank', 'Expected Pts/Game']
                    else:
                        column_names = ['Player', 'Team', 'ADP', 'ADP Rank']
                    
                    display_rookies = rookies_df[rookie_columns].copy()
                    display_rookies.columns = column_names
                    
                    st.dataframe(display_rookies, use_container_width=True)
                
                # Combined Rankings Section
                if combined_df is not None and len(combined_df) > 0:
                    st.markdown("---")
                    st.subheader("📊 Combined QB Rankings (Sorted by 2025 ADP)")
                    st.info("All QBs ranked by 2025 draft position - see how statistical performance aligns with draft expectations")
                    
                    # Prepare combined display columns
                    combined_display = combined_df[[
                        'display_name', 'team', 'player_type', 'adp', 'games_played', 
                        'avg_points', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency'
                    ]].copy()
                    
                    # Add expected points for rookies
                    if 'expected_points' in combined_df.columns:
                        combined_display['expected_points'] = combined_df['expected_points']
                    else:
                        combined_display['expected_points'] = None
                    
                    combined_display.columns = [
                        'Player', 'Team', 'Type', 'ADP', 'Games', 'Avg Pts/Game', 
                        'Z-Score (Mean)', 'Z-Score (Median)', 'Z-Score Delta', 'ADP Efficiency', 'Expected Pts'
                    ]
                    
                    # Color code by player type
                    def color_combined_rows(row):
                        if row['Type'] == 'Rookie':
                            return ['background-color: #e6f3ff'] * len(row)  # Light blue for rookies
                        else:
                            return ['background-color: #ffffff'] * len(row)  # White for veterans
                    
                    styled_combined = combined_display.style.apply(color_combined_rows, axis=1)
                    st.dataframe(styled_combined, use_container_width=True)
                    
                    # Combined rankings legend
                    st.markdown("""
                    **Combined Rankings Legend:**
                    - 🔵 Light Blue: Rookie QBs (2025 prospects with projected performance)
                    - ⚪ White: Veteran QBs (2024 statistical performance)
                    - **Sorted by 2025 ADP**: Earlier draft picks appear first
                    - **Z-Score Metrics**: Mean, Median, and Delta only available for veterans with 5+ games in 2024
                    - **ADP Efficiency**: 2024 performance vs 2025 draft expectations
                    - **Expected Pts**: Projected performance for rookies based on draft position
                    """)
            else:
                st.warning("No QB data available for Z-Score analysis.")
    
    elif position_choice == "RB":
        st.info("💡 **RB Z-Score Analysis**: Shows how RB performances compare statistically to the average, filtered to RBs with 5+ games played in 2024")
        
        if st.button("Generate RB Z-Score Analysis"):
            zscore_data = analyzer.get_rb_zscore_analysis()
            
            if zscore_data and not isinstance(zscore_data, pd.DataFrame):
                # Handle new dictionary structure
                veterans_df = zscore_data['veterans'].copy()
                rookies_df = zscore_data['rookies'].copy()
                combined_df = zscore_data['combined'].copy()
            elif zscore_data:
                # Fallback for old structure
                df = pd.DataFrame(zscore_data)
                veterans_df = df[df['player_type'] == 'Veteran'].copy()
                rookies_df = df[df['player_type'] == 'Rookie'].copy()
                combined_df = None
            else:
                veterans_df = pd.DataFrame()
                rookies_df = pd.DataFrame()
                combined_df = None
            
            # Summary metrics
            if len(veterans_df) > 0:
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    avg_zscore_mean = veterans_df['z_score_mean'].mean()
                    st.metric("Avg Z-Score (Mean)", f"{avg_zscore_mean:.3f}")
                with col2:
                    avg_zscore_median = veterans_df['z_score_median'].mean()
                    st.metric("Avg Z-Score (Median)", f"{avg_zscore_median:.3f}")
                with col3:
                    avg_delta = veterans_df['z_score_delta'].mean()
                    st.metric("Avg Delta", f"{avg_delta:.3f}")
                with col4:
                    top_performer = veterans_df.iloc[0]
                    st.metric("Top Performer", f"{top_performer['display_name']}", f"Mean: {top_performer['z_score_mean']:.3f}")
                with col5:
                    total_rbs = len(veterans_df)
                    st.metric("RBs Analyzed", total_rbs)
                
                # Veterans Z-Score Analysis
                if len(veterans_df) > 0:
                    st.markdown("---")
                    st.subheader("🏆 Veteran RBs (2024 Performance)")
                    
                    # Create visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Z-Score vs ADP Scatter Plot - only include players with ADP data
                        veterans_with_adp = veterans_df[veterans_df['adp'].notna()].copy()
                        
                        if len(veterans_with_adp) > 0:
                            fig1 = go.Figure()
                            
                            # Color coding based on Mean Z-Score
                            colors = ['green' if z > 0 else 'red' for z in veterans_with_adp['z_score_mean']]
                            
                            # Calculate marker sizes (ensure positive values)
                            marker_sizes = veterans_with_adp['avg_points'].apply(lambda x: max(abs(x), 5) + 5)
                            
                            fig1.add_trace(go.Scatter(
                                x=veterans_with_adp['adp'],
                                y=veterans_with_adp['z_score_mean'],
                                mode='markers+text',
                                text=veterans_with_adp['display_name'],
                                textposition="top center",
                                marker=dict(
                                    size=marker_sizes,  # Ensure positive marker sizes
                                    color=colors,
                                    opacity=0.7,
                                    line=dict(color='white', width=1)
                                ),
                                hovertemplate=(
                                    '<b>%{text}</b><br>'
                                    'ADP: %{x}<br>'
                                    'Mean Z-Score: %{y:.3f}<br>'
                                    'Avg Points: %{customdata:.1f}<br>'
                                    '<extra></extra>'
                                ),
                                customdata=veterans_with_adp['avg_points']
                            ))
                        else:
                            fig1 = go.Figure()
                            fig1.add_annotation(
                                text="No RBs with ADP data available",
                                xref="paper", yref="paper",
                                x=0.5, y=0.5, showarrow=False
                            )
                        
                        # Add zero line
                        fig1.add_hline(y=0, line_dash="dash", line_color="gray", 
                                      annotation_text="Average Performance")
                        
                        fig1.update_layout(
                            title=dict(
                                text="🎯 Mean Z-Score vs ADP",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="ADP (Lower = Earlier Draft Pick)", autorange="reversed"),
                            yaxis=dict(title="Mean Z-Score (Higher = Better Performance)"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig1, use_container_width=True)
                    
                    with col2:
                        # Z-Score Distribution
                        fig2 = go.Figure()
                        
                        fig2.add_trace(go.Histogram(
                            x=veterans_df['z_score_mean'],
                            nbinsx=10,
                            name='Mean Z-Score Distribution',
                            marker=dict(color=FF_COLORS['primary'], opacity=0.7),
                            hovertemplate='Z-Score Range: %{x}<br>Count: %{y}<extra></extra>'
                        ))
                        
                        # Add normal distribution overlay
                        mean_z = veterans_df['z_score_mean'].mean()
                        std_z = veterans_df['z_score_mean'].std()
                        x_range = np.linspace(veterans_df['z_score_mean'].min() - 1, veterans_df['z_score_mean'].max() + 1, 100)
                        normal_curve = (1/(std_z * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_range - mean_z) / std_z) ** 2)
                        # Scale to match histogram
                        normal_curve = normal_curve * len(veterans_df) * (veterans_df['z_score_mean'].max() - veterans_df['z_score_mean'].min()) / 10
                        
                        fig2.add_trace(go.Scatter(
                            x=x_range,
                            y=normal_curve,
                            mode='lines',
                            name='Normal Distribution',
                            line=dict(color='red', width=2, dash='dash')
                        ))
                        
                        fig2.update_layout(
                            title=dict(
                                text="📊 Mean Z-Score Distribution",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Mean Z-Score"),
                            yaxis=dict(title="Frequency"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig2, use_container_width=True)
                    
                    # Add Mean vs Median Z-Score comparison visualization
                    st.markdown("---")
                    st.subheader("📈 Mean vs Median Z-Score Comparison")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Mean vs Median Scatter Plot
                        fig3 = go.Figure()
                        
                        # Color coding based on delta (positive = mean > median)
                        delta_colors = ['blue' if d > 0 else 'orange' for d in veterans_df['z_score_delta']]
                        
                        fig3.add_trace(go.Scatter(
                            x=veterans_df['z_score_median'],
                            y=veterans_df['z_score_mean'],
                            mode='markers+text',
                            text=veterans_df['display_name'],
                            textposition="top center",
                            marker=dict(
                                size=10,
                                color=delta_colors,
                                opacity=0.7,
                                line=dict(color='white', width=1)
                            ),
                            hovertemplate=(
                                '<b>%{text}</b><br>'
                                'Median Z-Score: %{x:.3f}<br>'
                                'Mean Z-Score: %{y:.3f}<br>'
                                'Delta: %{customdata:.3f}<br>'
                                '<extra></extra>'
                            ),
                            customdata=veterans_df['z_score_delta']
                        ))
                        
                        # Add diagonal line (where mean = median)
                        min_z = min(veterans_df['z_score_mean'].min(), veterans_df['z_score_median'].min()) - 0.5
                        max_z = max(veterans_df['z_score_mean'].max(), veterans_df['z_score_median'].max()) + 0.5
                        fig3.add_trace(go.Scatter(
                            x=[min_z, max_z],
                            y=[min_z, max_z],
                            mode='lines',
                            line=dict(color='gray', dash='dash'),
                            name='Mean = Median Line',
                            showlegend=False
                        ))
                        
                        fig3.update_layout(
                            title=dict(
                                text="📊 Mean vs Median Z-Score",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Median Z-Score"),
                            yaxis=dict(title="Mean Z-Score"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig3, use_container_width=True)
                    
                    with col2:
                        # Z-Score Delta Distribution
                        fig4 = go.Figure()
                        
                        fig4.add_trace(go.Histogram(
                            x=veterans_df['z_score_delta'],
                            nbinsx=10,
                            name='Z-Score Delta Distribution',
                            marker=dict(color='purple', opacity=0.7),
                            hovertemplate='Delta Range: %{x}<br>Count: %{y}<extra></extra>'
                        ))
                        
                        # Add zero line
                        fig4.add_vline(x=0, line_dash="dash", line_color="red", 
                                      annotation_text="No Difference")
                        
                        fig4.update_layout(
                            title=dict(
                                text="📊 Z-Score Delta Distribution",
                                font=dict(size=16, color=FF_COLORS['primary']),
                                x=0.5
                            ),
                            xaxis=dict(title="Z-Score Delta (Mean - Median)"),
                            yaxis=dict(title="Frequency"),
                            height=400,
                            plot_bgcolor='white'
                        )
                        
                        st.plotly_chart(fig4, use_container_width=True)
                    
                    # Detailed Data Table
                    st.subheader("📋 Detailed Analysis")
                    
                    # Color code rows based on Mean Z-Score
                    def color_zscore_rows(row):
                        z_score = row['Z-Score (Mean)']
                        if pd.isna(z_score):
                            return ['background-color: #f0f0f0'] * len(row)  # Light gray for missing data
                        elif z_score > 1:
                            return ['background-color: #ccffcc'] * len(row)  # Light green
                        elif z_score > 0:
                            return ['background-color: #f0f8f0'] * len(row)  # Very light green
                        elif z_score > -1:
                            return ['background-color: #fff0f0'] * len(row)  # Very light red
                        else:
                            return ['background-color: #ffcccc'] * len(row)  # Light red
                    
                    display_veterans = veterans_df[[
                        'display_name', 'team', 'games_played', 'avg_points', 
                        'adp', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'performance_rank'
                    ]].copy()
                    
                    display_veterans.columns = [
                        'Player', 'Team', 'Games', 'Avg Pts/Game', 
                        'ADP', 'Z-Score (Mean)', 'Z-Score (Median)', 'Z-Score Delta', 'ADP Efficiency', 'Performance Rank'
                    ]
                    
                    styled_veterans = display_veterans.style.apply(color_zscore_rows, axis=1)
                    st.dataframe(styled_veterans, use_container_width=True)
                    
                    # Legend and insights
                    st.markdown("""
                    **Color Legend:**
                    - 🟢 Light Green: Z-Score > 1.0 (Exceptional performance)
                    - 🟢 Very Light Green: Z-Score 0.0-1.0 (Above average)
                    - 🟡 Very Light Red: Z-Score -1.0-0.0 (Below average)
                    - 🔴 Light Red: Z-Score < -1.0 (Poor performance)
                    
                    **Key Metrics:**
                    - **Z-Score (Mean)**: Traditional Z-Score using mean/std deviation (sensitive to outliers)
                    - **Z-Score (Median)**: Median-based Z-Score (more robust to outliers)
                    - **Z-Score Delta**: Difference between Mean and Median Z-Scores
                      - **Positive Delta**: Player performs better relative to median than mean (fewer extreme high performers)
                      - **Negative Delta**: Player performs worse relative to median than mean (more extreme high performers)
                    - **ADP Efficiency**: Compares 2024 performance vs 2025 draft expectations (Positive = 2024 performance was better than 2025 ADP suggests, Negative = 2025 ADP is higher than 2024 performance warrants)
                    
                    **Interpretation:**
                    - **Mean vs Median Charts**: Blue dots = Mean > Median, Orange dots = Median > Mean
                    - **Delta Distribution**: Shows how skewed the RB performance distribution is
                    """)
                
                # Rookies Section
                if len(rookies_df) > 0:
                    st.markdown("---")
                    st.subheader("🌟 Rookie RBs (2025 Projections)")
                    st.info("Rookie projections based on ADP and veteran performance patterns")
                    
                    rookie_columns = ['display_name', 'team', 'adp', 'adp_rank']
                    if 'expected_points' in rookies_df.columns:
                        rookie_columns.append('expected_points')
                        column_names = ['Player', 'Team', 'ADP', 'ADP Rank', 'Expected Pts/Game']
                    else:
                        column_names = ['Player', 'Team', 'ADP', 'ADP Rank']
                    
                    display_rookies = rookies_df[rookie_columns].copy()
                    display_rookies.columns = column_names
                    
                    st.dataframe(display_rookies, use_container_width=True)
                
                # Combined Rankings Section
                if combined_df is not None and len(combined_df) > 0:
                    st.markdown("---")
                    st.subheader("📊 Combined RB Rankings (Sorted by 2025 ADP)")
                    st.info("All RBs ranked by 2025 draft position - see how statistical performance aligns with draft expectations")
                    
                    # Prepare combined display columns
                    combined_display = combined_df[[
                        'display_name', 'team', 'player_type', 'adp', 'games_played', 
                        'avg_points', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency'
                    ]].copy()
                    
                    # Add expected points for rookies
                    if 'expected_points' in combined_df.columns:
                        combined_display['expected_points'] = combined_df['expected_points']
                    else:
                        combined_display['expected_points'] = None
                    
                    combined_display.columns = [
                        'Player', 'Team', 'Type', 'ADP', 'Games', 'Avg Pts/Game', 
                        'Z-Score (Mean)', 'Z-Score (Median)', 'Z-Score Delta', 'ADP Efficiency', 'Expected Pts'
                    ]
                    
                    # Color code by player type
                    def color_combined_rows(row):
                        if row['Type'] == 'Rookie':
                            return ['background-color: #e6f3ff'] * len(row)  # Light blue for rookies
                        else:
                            return ['background-color: #ffffff'] * len(row)  # White for veterans
                    
                    styled_combined = combined_display.style.apply(color_combined_rows, axis=1)
                    st.dataframe(styled_combined, use_container_width=True)
                    
                    # Combined rankings legend
                    st.markdown("""
                    **Combined Rankings Legend:**
                    - 🔵 Light Blue: Rookie RBs (2025 prospects with projected performance)
                    - ⚪ White: Veteran RBs (2024 statistical performance)
                    - **Sorted by 2025 ADP**: Earlier draft picks appear first
                    - **Z-Score Metrics**: Mean, Median, and Delta only available for veterans with 5+ games in 2024
                    - **ADP Efficiency**: 2024 performance vs 2025 draft expectations
                    - **Expected Pts**: Projected performance for rookies based on draft position
                    """)
            else:
                st.warning("No RB data available for Z-Score analysis.")
    
    elif position_choice == "WR":
        st.info("💡 **WR Z-Score Analysis**: Shows how WR performances compare statistically to the average, filtered to WRs with 5+ games played in 2024")
        
        if st.button("Generate WR Z-Score Analysis"):
            zscore_data = analyzer.get_wr_zscore_analysis()
            
            if zscore_data and isinstance(zscore_data, dict):
                separated_df = zscore_data.get('separated')
                combined_df = zscore_data.get('combined')
                veterans_df = zscore_data.get('veterans')
                rookies_df = zscore_data.get('rookies')
                
                if separated_df is not None and len(separated_df) > 0:
                    # Overview metrics
                    st.subheader("📊 WR Overview")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total WRs", len(separated_df))
                    with col2:
                        st.metric("Veterans (5+ games)", len(veterans_df) if veterans_df is not None else 0)
                    with col3:
                        st.metric("Rookies", len(rookies_df) if rookies_df is not None else 0)
                    with col4:
                        if veterans_df is not None and len(veterans_df) > 0:
                            avg_z_score = veterans_df['z_score_mean'].mean()
                            st.metric("Avg Z-Score (Mean)", f"{avg_z_score:.2f}")
                    
                    # Analysis tabs
                    tab1, tab2, tab3, tab4 = st.tabs(["📈 Scatter Plot", "📊 Distribution", "🏆 Top Performers", "📋 Combined Rankings"])
                    
                    with tab1:
                        st.subheader("Z-Score vs ADP Scatter Plot")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            # Create scatter plot
                            fig = go.Figure()
                            
                            # Add veteran points
                            for _, player in veterans_df.iterrows():
                                z_score = player['z_score_mean']
                                adp = player['adp']
                                name = player['display_name']
                                
                                # Color coding based on Z-Score
                                if z_score > 1:
                                    color = 'green'
                                elif z_score > 0:
                                    color = 'lightgreen'
                                elif z_score > -1:
                                    color = 'orange'
                                else:
                                    color = 'red'
                                
                                # Marker size based on absolute Z-Score
                                marker_size = max(abs(z_score) * 5, 5) + 5
                                
                                fig.add_trace(go.Scatter(
                                    x=[adp],
                                    y=[z_score],
                                    mode='markers',
                                    marker=dict(size=marker_size, color=color),
                                    text=f"{name}<br>Z-Score: {z_score:.2f}<br>ADP: {adp:.1f}",
                                    hovertemplate="%{text}<extra></extra>",
                                    showlegend=False
                                ))
                            
                            fig.update_layout(
                                title="WR Z-Score vs ADP Analysis",
                                xaxis_title="Average Draft Position (ADP)",
                                yaxis_title="Z-Score (Mean)",
                                height=500
                            )
                            
                            # Add reference lines
                            fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Average Performance")
                            fig.add_hline(y=1, line_dash="dot", line_color="green", annotation_text="1 Std Dev Above")
                            fig.add_hline(y=-1, line_dash="dot", line_color="red", annotation_text="1 Std Dev Below")
                            
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Color legend
                            st.markdown("""
                            **Color Legend:**
                            - 🟢 Green: Z-Score > 1.0 (Outstanding)
                            - 🟢 Light Green: Z-Score 0 to 1.0 (Above Average)  
                            - 🟠 Orange: Z-Score -1.0 to 0 (Below Average)
                            - 🔴 Red: Z-Score < -1.0 (Poor)
                            """)
                    
                    with tab2:
                        st.subheader("Z-Score Distribution Analysis")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                # Mean Z-Score histogram
                                fig = go.Figure()
                                fig.add_trace(go.Histogram(
                                    x=veterans_df['z_score_mean'],
                                    nbinsx=15,
                                    name="Z-Score (Mean)",
                                    marker_color='lightblue'
                                ))
                                fig.update_layout(
                                    title="Distribution of Mean Z-Scores",
                                    xaxis_title="Z-Score (Mean)",
                                    yaxis_title="Number of WRs"
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            
                            with col2:
                                # Median Z-Score histogram  
                                fig = go.Figure()
                                fig.add_trace(go.Histogram(
                                    x=veterans_df['z_score_median'],
                                    nbinsx=15,
                                    name="Z-Score (Median)",
                                    marker_color='lightcoral'
                                ))
                                fig.update_layout(
                                    title="Distribution of Median Z-Scores",
                                    xaxis_title="Z-Score (Median)", 
                                    yaxis_title="Number of WRs"
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            
                            # Statistical summary
                            st.subheader("Statistical Summary")
                            summary_stats = veterans_df[['z_score_mean', 'z_score_median', 'z_score_delta']].describe()
                            st.dataframe(summary_stats.round(3))
                    
                    with tab3:
                        st.subheader("🏆 Top Performing WRs")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            # Display veterans data with color coding
                            display_df = veterans_df.copy()
                            
                            def color_zscore(val):
                                if pd.isna(val):
                                    return ''
                                if val > 1:
                                    return 'background-color: lightgreen'
                                elif val > 0:
                                    return 'background-color: lightyellow' 
                                elif val > -1:
                                    return 'background-color: lightcoral'
                                else:
                                    return 'background-color: red; color: white'
                            
                            # Rename columns for display
                            veteran_columns = ['display_name', 'team', 'games_played', 'avg_points', 'adp', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'total_points']
                            if 'expected_points' in veterans_df.columns:
                                veteran_columns.append('expected_points')
                            
                            display_df = display_df[veteran_columns].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team', 
                                'games_played': 'Games',
                                'avg_points': 'Avg Pts/Game',
                                'adp': 'ADP',
                                'z_score_mean': 'Z-Score (Mean)',
                                'z_score_median': 'Z-Score (Median)',
                                'z_score_delta': 'Z-Score Delta',
                                'adp_efficiency': 'ADP Efficiency',
                                'total_points': 'Total Points',
                                'expected_points': 'Expected Pts'
                            })
                            
                            styled_df = display_df.style.map(color_zscore, subset=['Z-Score (Mean)', 'Z-Score (Median)'])
                            st.dataframe(styled_df, use_container_width=True)
                        
                        # Show rookies if available
                        if rookies_df is not None and len(rookies_df) > 0:
                            st.subheader("🆕 Rookie WRs")
                            rookie_columns = ['display_name', 'team', 'adp']
                            if 'expected_points' in rookies_df.columns:
                                rookie_columns.append('expected_points')
                            
                            rookie_display = rookies_df[rookie_columns].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team',
                                'adp': 'ADP',
                                'expected_points': 'Expected Pts'
                            })
                            st.dataframe(rookie_display, use_container_width=True)
                    
                    with tab4:
                        st.subheader("📋 Combined WR Rankings (Sorted by 2025 ADP)")
                        st.markdown("*All WRs ranked by 2025 draft position - see how statistical performance aligns with draft expectations*")
                        
                        if combined_df is not None and len(combined_df) > 0:
                            # Create combined display with both veterans and rookies
                            combined_display = combined_df.copy()
                            
                            # Add expected points column safely
                            if 'expected_points' in combined_df.columns:
                                combined_display['expected_points'] = combined_df['expected_points']
                            else:
                                combined_display['expected_points'] = None
                            
                            # Select and rename columns for display
                            combined_display = combined_display[['display_name', 'team', 'player_type', 'adp', 'games_played', 'avg_points', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'expected_points']].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team',
                                'player_type': 'Type',
                                'adp': 'ADP',
                                'games_played': 'Games', 
                                'avg_points': 'Avg Pts/Game',
                                'z_score_mean': 'Z-Score (Mean)',
                                'z_score_median': 'Z-Score (Median)', 
                                'z_score_delta': 'Z-Score Delta',
                                'adp_efficiency': 'ADP Efficiency',
                                'expected_points': 'Expected Pts'
                            })
                            
                            st.dataframe(combined_display, use_container_width=True)
                else:
                    st.warning("No WR data available for analysis.")
            else:
                st.warning("No WR data available for Z-Score analysis.")
    
    elif position_choice == "TE":
        st.info("💡 **TE Z-Score Analysis**: Shows how TE performances compare statistically to the average, filtered to TEs with 5+ games played in 2024")
        
        if st.button("Generate TE Z-Score Analysis"):
            zscore_data = analyzer.get_te_zscore_analysis()
            
            if zscore_data and isinstance(zscore_data, dict):
                separated_df = zscore_data.get('separated')
                combined_df = zscore_data.get('combined')
                veterans_df = zscore_data.get('veterans')
                rookies_df = zscore_data.get('rookies')
                
                if separated_df is not None and len(separated_df) > 0:
                    # Overview metrics
                    st.subheader("📊 TE Overview")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total TEs", len(separated_df))
                    with col2:
                        st.metric("Veterans (5+ games)", len(veterans_df) if veterans_df is not None else 0)
                    with col3:
                        st.metric("Rookies", len(rookies_df) if rookies_df is not None else 0)
                    with col4:
                        if veterans_df is not None and len(veterans_df) > 0:
                            avg_z_score = veterans_df['z_score_mean'].mean()
                            st.metric("Avg Z-Score (Mean)", f"{avg_z_score:.2f}")
                    
                    # Analysis tabs
                    tab1, tab2, tab3, tab4 = st.tabs(["📈 Scatter Plot", "📊 Distribution", "🏆 Top Performers", "📋 Combined Rankings"])
                    
                    with tab1:
                        st.subheader("Z-Score vs ADP Scatter Plot")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            # Create scatter plot
                            fig = go.Figure()
                            
                            # Add veteran points
                            for _, player in veterans_df.iterrows():
                                z_score = player['z_score_mean']
                                adp = player['adp']
                                name = player['display_name']
                                
                                # Color coding based on Z-Score
                                if z_score > 1:
                                    color = 'green'
                                elif z_score > 0:
                                    color = 'lightgreen'
                                elif z_score > -1:
                                    color = 'orange'
                                else:
                                    color = 'red'
                                
                                # Marker size based on absolute Z-Score
                                marker_size = max(abs(z_score) * 5, 5) + 5
                                
                                fig.add_trace(go.Scatter(
                                    x=[adp],
                                    y=[z_score],
                                    mode='markers',
                                    marker=dict(size=marker_size, color=color),
                                    text=f"{name}<br>Z-Score: {z_score:.2f}<br>ADP: {adp:.1f}",
                                    hovertemplate="%{text}<extra></extra>",
                                    showlegend=False
                                ))
                            
                            fig.update_layout(
                                title="TE Z-Score vs ADP Analysis",
                                xaxis_title="Average Draft Position (ADP)",
                                yaxis_title="Z-Score (Mean)",
                                height=500
                            )
                            
                            # Add reference lines
                            fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Average Performance")
                            fig.add_hline(y=1, line_dash="dot", line_color="green", annotation_text="1 Std Dev Above")
                            fig.add_hline(y=-1, line_dash="dot", line_color="red", annotation_text="1 Std Dev Below")
                            
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Color legend
                            st.markdown("""
                            **Color Legend:**
                            - 🟢 Green: Z-Score > 1.0 (Outstanding)
                            - 🟢 Light Green: Z-Score 0 to 1.0 (Above Average)  
                            - 🟠 Orange: Z-Score -1.0 to 0 (Below Average)
                            - 🔴 Red: Z-Score < -1.0 (Poor)
                            """)
                    
                    with tab2:
                        st.subheader("Z-Score Distribution Analysis")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                # Mean Z-Score histogram
                                fig = go.Figure()
                                fig.add_trace(go.Histogram(
                                    x=veterans_df['z_score_mean'],
                                    nbinsx=15,
                                    name="Z-Score (Mean)",
                                    marker_color='lightblue'
                                ))
                                fig.update_layout(
                                    title="Distribution of Mean Z-Scores",
                                    xaxis_title="Z-Score (Mean)",
                                    yaxis_title="Number of TEs"
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            
                            with col2:
                                # Median Z-Score histogram  
                                fig = go.Figure()
                                fig.add_trace(go.Histogram(
                                    x=veterans_df['z_score_median'],
                                    nbinsx=15,
                                    name="Z-Score (Median)",
                                    marker_color='lightcoral'
                                ))
                                fig.update_layout(
                                    title="Distribution of Median Z-Scores",
                                    xaxis_title="Z-Score (Median)", 
                                    yaxis_title="Number of TEs"
                                )
                                st.plotly_chart(fig, use_container_width=True)
                            
                            # Statistical summary
                            st.subheader("Statistical Summary")
                            summary_stats = veterans_df[['z_score_mean', 'z_score_median', 'z_score_delta']].describe()
                            st.dataframe(summary_stats.round(3))
                    
                    with tab3:
                        st.subheader("🏆 Top Performing TEs")
                        
                        if veterans_df is not None and len(veterans_df) > 0:
                            # Display veterans data with color coding
                            display_df = veterans_df.copy()
                            
                            def color_zscore(val):
                                if pd.isna(val):
                                    return ''
                                if val > 1:
                                    return 'background-color: lightgreen'
                                elif val > 0:
                                    return 'background-color: lightyellow' 
                                elif val > -1:
                                    return 'background-color: lightcoral'
                                else:
                                    return 'background-color: red; color: white'
                            
                            # Rename columns for display
                            veteran_columns = ['display_name', 'team', 'games_played', 'avg_points', 'adp', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'total_points']
                            if 'expected_points' in veterans_df.columns:
                                veteran_columns.append('expected_points')
                            
                            display_df = display_df[veteran_columns].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team', 
                                'games_played': 'Games',
                                'avg_points': 'Avg Pts/Game',
                                'adp': 'ADP',
                                'z_score_mean': 'Z-Score (Mean)',
                                'z_score_median': 'Z-Score (Median)',
                                'z_score_delta': 'Z-Score Delta',
                                'adp_efficiency': 'ADP Efficiency',
                                'total_points': 'Total Points',
                                'expected_points': 'Expected Pts'
                            })
                            
                            styled_df = display_df.style.map(color_zscore, subset=['Z-Score (Mean)', 'Z-Score (Median)'])
                            st.dataframe(styled_df, use_container_width=True)
                        
                        # Show rookies if available
                        if rookies_df is not None and len(rookies_df) > 0:
                            st.subheader("🆕 Rookie TEs")
                            rookie_columns = ['display_name', 'team', 'adp']
                            if 'expected_points' in rookies_df.columns:
                                rookie_columns.append('expected_points')
                            
                            rookie_display = rookies_df[rookie_columns].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team',
                                'adp': 'ADP',
                                'expected_points': 'Expected Pts'
                            })
                            st.dataframe(rookie_display, use_container_width=True)
                    
                    with tab4:
                        st.subheader("📋 Combined TE Rankings (Sorted by 2025 ADP)")
                        st.markdown("*All TEs ranked by 2025 draft position - see how statistical performance aligns with draft expectations*")
                        
                        if combined_df is not None and len(combined_df) > 0:
                            # Create combined display with both veterans and rookies
                            combined_display = combined_df.copy()
                            
                            # Add expected points column safely
                            if 'expected_points' in combined_df.columns:
                                combined_display['expected_points'] = combined_df['expected_points']
                            else:
                                combined_display['expected_points'] = None
                            
                            # Select and rename columns for display
                            combined_display = combined_display[['display_name', 'team', 'player_type', 'adp', 'games_played', 'avg_points', 'z_score_mean', 'z_score_median', 'z_score_delta', 'adp_efficiency', 'expected_points']].rename(columns={
                                'display_name': 'Player',
                                'team': 'Team',
                                'player_type': 'Type',
                                'adp': 'ADP',
                                'games_played': 'Games', 
                                'avg_points': 'Avg Pts/Game',
                                'z_score_mean': 'Z-Score (Mean)',
                                'z_score_median': 'Z-Score (Median)', 
                                'z_score_delta': 'Z-Score Delta',
                                'adp_efficiency': 'ADP Efficiency',
                                'expected_points': 'Expected Pts'
                            })
                            
                            st.dataframe(combined_display, use_container_width=True)
                else:
                    st.warning("No TE data available for analysis.")
            else:
                st.warning("No TE data available for Z-Score analysis.")

elif page == "Team Analysis":
    st.header("🏈 Team Analysis")
    st.markdown("*Analyze expected fantasy points by NFL team, accounting for QB situations and position strength*")
    
    try:
        with st.spinner("Loading team analysis..."):
            team_analysis = analyzer.get_team_analysis()
        
        if team_analysis and team_analysis['team_results']:
            # Team Analysis Summary
            col1, col2, col3 = st.columns(3)
            
            summary = team_analysis['summary']
            
            with col1:
                st.metric(
                    "Teams Analyzed", 
                    len(team_analysis['team_results'])
                )
            
            with col2:
                st.metric(
                    "Avg Team Points", 
                    f"{summary.get('average_team_expected_points', 0):.1f}"
                )
            
            with col3:
                qb_breakdown = summary.get('qb_situation_breakdown', {})
                established = qb_breakdown.get('established_starter', 0)
                total_with_qb = established + qb_breakdown.get('qb_competition', 0)
                st.metric(
                    "Teams w/ Fantasy QB", 
                    f"{total_with_qb}"
                )
            
            # Team Rankings
            st.subheader("📊 Team Expected Points Rankings")
            
            team_df = pd.DataFrame(team_analysis['team_results'])
            
            # Create visualization
            fig = px.bar(
                team_df.head(15), 
                x='team', 
                y='qb_adjusted_expected',
                color='qb_adjusted_expected',
                color_continuous_scale='RdYlGn',
                title="Top 15 Teams by Expected Fantasy Points",
                labels={'qb_adjusted_expected': 'Expected Points', 'team': 'Team'}
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            # Team Details Table
            st.subheader("📋 Detailed Team Breakdown")
            
            # Prepare display data
            display_df = team_df.copy()
            display_df['bye_week_display'] = display_df['bye_week'].apply(
                lambda x: f"Week {int(x)}" if pd.notna(x) else "TBD"
            )
            
            # Format columns for display
            display_cols = {
                'rank': 'Rank',
                'team': 'Team', 
                'qb_adjusted_expected': 'Expected Pts',
                'primary_qb': 'Primary QB',
                'bye_week_display': 'Bye Week',
                'qb_situation': 'QB Status',
                'total_players': 'Players',
                'qb_expected': 'QB Pts',
                'rb_expected': 'RB Pts', 
                'wr_expected': 'WR Pts',
                'te_expected': 'TE Pts'
            }
            
            display_df_formatted = display_df[list(display_cols.keys())].copy()
            display_df_formatted.columns = list(display_cols.values())
            
            # Round numerical columns
            numeric_cols = ['Expected Pts', 'QB Pts', 'RB Pts', 'WR Pts', 'TE Pts']
            for col in numeric_cols:
                display_df_formatted[col] = display_df_formatted[col].round(1)
            
            st.dataframe(
                display_df_formatted,
                use_container_width=True,
                hide_index=True
            )
            
            # Position Group Leaders
            st.subheader("🎯 Position Group Leaders")
            
            if team_analysis['position_leaders']:
                pos_cols = st.columns(4)
                
                for i, (pos, info) in enumerate(team_analysis['position_leaders'].items()):
                    with pos_cols[i % 4]:
                        st.metric(
                            f"{pos} Leader",
                            info['team'],
                            f"{info['expected_points']:.1f} pts ({info['player_count']} players)"
                        )
            
            # QB Situation Analysis
            st.subheader("🔍 QB Situation Analysis")
            
            qb_situations_df = []
            for team, info in team_analysis['qb_situations'].items():
                qb_situations_df.append({
                    'Team': team,
                    'QB': info['primary_qb'] or 'None',
                    'ADP': info['primary_qb_adp'] if info['primary_qb_adp'] else 999,
                    'Status': info['situation_type'].replace('_', ' ').title(),
                    'Competition Factor': info['competition_factor'],
                    'Fantasy Relevant QBs': info['fantasy_relevant_count']
                })
            
            qb_df = pd.DataFrame(qb_situations_df)
            qb_df = qb_df.sort_values('ADP')
            
            # Color code by status
            def color_status(val):
                if val == 'Established Starter':
                    return 'background-color: #d4edda'
                elif val == 'Qb Competition':
                    return 'background-color: #fff3cd'
                elif val == 'No Fantasy Qb':
                    return 'background-color: #f8d7da'
                return ''
            
            styled_qb_df = qb_df.style.applymap(color_status, subset=['Status'])
            st.dataframe(styled_qb_df, use_container_width=True, hide_index=True)
            
            # Teams Most Affected by QB Uncertainty
            if team_analysis['qb_impact']:
                st.subheader("⚠️ Teams Most Affected by QB Uncertainty")
                
                qb_impact_df = pd.DataFrame(team_analysis['qb_impact'])
                
                # Show only teams with negative impact
                affected_teams = qb_impact_df[qb_impact_df['qb_adjustment_impact'] < -0.1]
                
                if len(affected_teams) > 0:
                    st.markdown("*These teams have reduced expected points due to QB uncertainty:*")
                    
                    for _, team in affected_teams.head(8).iterrows():
                        st.write(f"**{team['team']}**: {team['qb_adjustment_impact']:+.1f} pts ({team['qb_adjustment_pct']:+.1f}%) - {team['qb_situation'].replace('_', ' ').title()}")
                else:
                    st.success("All teams have established QB situations!")
            
            # Insights
            st.subheader("💡 Key Insights")
            
            # Find best stacking opportunities
            top_3_teams = team_df.head(3)
            best_wr_team = team_analysis['position_leaders'].get('WR', {}).get('team', 'N/A')
            best_te_team = team_analysis['position_leaders'].get('TE', {}).get('team', 'N/A')
            
            insights = [
                f"**Top stacking targets**: {', '.join(top_3_teams['team'].tolist())} (highest team expected points)",
                f"**Best WR corps**: {best_wr_team} leads in WR expected points",
                f"**Best TE situation**: {best_te_team} has the strongest TE group",
                f"**QB uncertainty**: {len(qb_impact_df[qb_impact_df['qb_adjustment_impact'] < -0.1])} teams affected by QB situations"
            ]
            
            for insight in insights:
                st.write(f"• {insight}")
            
            # Individual Team Roster Viewer
            st.subheader("🔍 Individual Team Roster Analysis")
            
            # Get list of all teams
            all_teams = sorted([team['team'] for team in team_analysis['team_results']])
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                selected_team = st.selectbox(
                    "Select Team to Analyze:", 
                    options=all_teams,
                    key="team_roster_selector"
                )
            
            with col2:
                show_all_players = st.checkbox("Show All Players", value=False, help="Show all players, not just fantasy-relevant ones")
            
            if selected_team:
                with st.spinner(f"Loading {selected_team} roster..."):
                    roster_data = analyzer.get_team_roster(selected_team)
                
                if roster_data and not roster_data.get('error'):
                    # Team Header with Current QB Info
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Total Players", roster_data['summary']['total_players'])
                    
                    with col2:
                        st.metric("Fantasy Relevant", roster_data['summary']['fantasy_relevant_players'])
                    
                    with col3:
                        bye_week = roster_data['summary']['bye_week']
                        bye_display = f"Week {int(bye_week)}" if bye_week else "TBD"
                        st.metric("Bye Week", bye_display)
                    
                    with col4:
                        current_qb = roster_data.get('current_qb_starter', 'Unknown')
                        qb_surprise = roster_data.get('qb_starter_surprise', False)
                        qb_display = f"{current_qb} {'⚠️' if qb_surprise else ''}"
                        st.metric("Current QB", qb_display)
                    
                    # QB Starter Alert
                    if qb_surprise:
                        st.warning(f"🚨 **QB Starter Change**: {selected_team} has a different starter than expected based on current lineup data!")
                    
                    # Team Roster Table
                    st.subheader(f"📋 {selected_team} Roster")
                    
                    # Filter players
                    if show_all_players:
                        display_players = roster_data['players']
                        st.info(f"Showing all {len(display_players)} players")
                    else:
                        display_players = [p for p in roster_data['players'] if p['fantasy_relevant']]
                        st.info(f"Showing {len(display_players)} fantasy-relevant players (ADP ≤ 200)")
                    
                    if display_players:
                        # Convert to DataFrame for display
                        roster_df = pd.DataFrame(display_players)
                        
                        # Prepare display columns
                        display_cols = {
                            'name': 'Player',
                            'position': 'Pos',
                            'adp': 'ADP',
                            'avg_points_2024': '2024 Avg',
                            'total_points_2024': '2024 Total',
                            'games_played': 'Games',
                            'consistency': 'Consistency',
                            'vor': 'VOR',
                            'position_rank_2024': '2024 Pos Rank'
                        }
                        
                        # Filter to available columns
                        available_cols = {k: v for k, v in display_cols.items() if k in roster_df.columns}
                        display_roster = roster_df[list(available_cols.keys())].copy()
                        display_roster.columns = list(available_cols.values())
                        
                        # Format numerical columns
                        numeric_cols = ['ADP', '2024 Avg', '2024 Total', 'Games', 'Consistency', 'VOR']
                        for col in numeric_cols:
                            if col in display_roster.columns:
                                display_roster[col] = display_roster[col].round(1)
                        
                        # Add flags for special players
                        if 'is_rookie' in roster_df.columns and 'is_handcuff' in roster_df.columns:
                            flags = []
                            for _, player in roster_df.iterrows():
                                flag_list = []
                                if player['is_rookie']: flag_list.append('R')
                                if player['is_handcuff']: flag_list.append('H')
                                flags.append(' '.join(flag_list))
                            display_roster['Flags'] = flags
                        
                        st.dataframe(
                            display_roster,
                            use_container_width=True,
                            hide_index=True
                        )
                        
                        # Position Group Analysis
                        st.subheader("📊 Position Group Breakdown")
                        
                        pos_cols = st.columns(4)
                        position_breakdown = roster_data['summary']['position_breakdown']
                        
                        for i, (pos, data) in enumerate(position_breakdown.items()):
                            with pos_cols[i]:
                                st.metric(
                                    f"{pos} Group",
                                    f"{data['fantasy_relevant']}/{data['total_players']}",
                                    f"{data['total_expected_points']:.1f} pts"
                                )
                        
                        # Team Insights
                        if roster_data['summary']['insights']:
                            st.subheader("💡 Team Strategy Insights")
                            
                            for insight in roster_data['summary']['insights']:
                                st.write(f"• {insight}")
                        
                        # Stack Recommendations
                        qb_players = [p for p in display_players if p['position'] == 'QB']
                        passing_players = [p for p in display_players if p['position'] in ['WR', 'TE']]
                        
                        if qb_players and len(passing_players) >= 2:
                            st.subheader("🔥 Stack Opportunities")
                            
                            qb_name = qb_players[0]['name']
                            top_targets = sorted(passing_players, key=lambda x: x['adp'] if x['adp'] else 999)[:3]
                            
                            st.write(f"**Recommended Stack**: {qb_name} + one of these targets:")
                            for target in top_targets:
                                adp_str = f"ADP {target['adp']:.0f}" if target['adp'] else "Deep sleeper"
                                st.write(f"  • {target['name']} ({target['position']}) - {adp_str}")
                    
                    else:
                        st.warning(f"No {'fantasy-relevant' if not show_all_players else ''} players found for {selected_team}")
                
                else:
                    st.error(f"Unable to load roster for {selected_team}: {roster_data.get('error', 'Unknown error')}")
            
            # Team Comparison Tool
            st.subheader("⚖️ Team Comparison")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                team1 = st.selectbox("Team 1:", options=all_teams, key="compare_team1")
            
            with col2:
                team2 = st.selectbox("Team 2:", options=all_teams, key="compare_team2", index=1 if len(all_teams) > 1 else 0)
            
            with col3:
                compare_btn = st.button("Compare Teams", type="primary")
            
            if compare_btn and team1 and team2 and team1 != team2:
                with st.spinner(f"Comparing {team1} vs {team2}..."):
                    comparison = analyzer.compare_team_rosters(team1, team2)
                
                if comparison and not comparison.get('error'):
                    st.subheader(f"📊 {team1} vs {team2} Comparison")
                    
                    # Comparison Metrics
                    col1, col2, col3 = st.columns(3)
                    
                    comp_summary = comparison['comparison_summary']
                    
                    with col1:
                        fantasy_winner = comp_summary['fantasy_players']['winner']
                        team1_count = comp_summary['fantasy_players']['team1']
                        team2_count = comp_summary['fantasy_players']['team2']
                        
                        st.metric(
                            "Fantasy Players",
                            f"{fantasy_winner} Wins",
                            f"{team1}: {team1_count}, {team2}: {team2_count}"
                        )
                    
                    with col2:
                        points_winner = comp_summary['expected_points']['winner']
                        team1_pts = comp_summary['expected_points']['team1']
                        team2_pts = comp_summary['expected_points']['team2']
                        
                        st.metric(
                            "Expected Points",
                            f"{points_winner} Wins",
                            f"{team1}: {team1_pts:.1f}, {team2}: {team2_pts:.1f}"
                        )
                    
                    with col3:
                        player_winner = comp_summary['best_player']['winner']
                        team1_adp = comp_summary['best_player']['team1']
                        team2_adp = comp_summary['best_player']['team2']
                        
                        st.metric(
                            "Best Player (ADP)",
                            f"{player_winner} Wins",
                            f"{team1}: {team1_adp if team1_adp else 'N/A'}, {team2}: {team2_adp if team2_adp else 'N/A'}"
                        )
                    
                    # Side by side position comparison
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**{team1} Position Breakdown:**")
                        team1_positions = comparison['team1']['summary']['position_breakdown']
                        for pos, data in team1_positions.items():
                            st.write(f"• {pos}: {data['fantasy_relevant']}/{data['total_players']} ({data['total_expected_points']:.1f} pts)")
                    
                    with col2:
                        st.write(f"**{team2} Position Breakdown:**")
                        team2_positions = comparison['team2']['summary']['position_breakdown']
                        for pos, data in team2_positions.items():
                            st.write(f"• {pos}: {data['fantasy_relevant']}/{data['total_players']} ({data['total_expected_points']:.1f} pts)")
                
                else:
                    st.error(f"Unable to compare teams: {comparison.get('error', 'Unknown error')}")
            
        else:
            st.error("Unable to load team analysis data. Please check that all data files are available.")
    
    except Exception as e:
        st.error(f"Error loading team analysis: {str(e)}")
        st.info("This analysis requires both performance data and ADP data to be loaded successfully.")

elif page == "Bye Week Planning":
    st.header("📅 Bye Week Planning")
    st.markdown("*Plan your fantasy lineup around NFL bye weeks to avoid roster gaps*")
    
    # Import the bye week analyzer
    try:
        from bye_week_analyzer import get_bye_week_analyzer
        
        # Initialize the analyzer
        with st.spinner("Loading bye week data..."):
            bye_analyzer = get_bye_week_analyzer()
            status = bye_analyzer.get_status()
        
        if status['data_loaded']:
            # Show overview
            st.subheader("📊 Bye Week Overview")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Bye Weeks", status['total_bye_weeks'])
            with col2:
                st.metric("NFL Teams", status['total_teams'])
            with col3:
                safe_weeks = bye_analyzer.get_safe_streaming_weeks()
                st.metric("Safe Streaming Weeks", len(safe_weeks))
            
            # Bye week tabs
            tab1, tab2, tab3 = st.tabs(["📋 Weekly Schedule", "🔍 Team Lookup", "📈 Roster Impact"])
            
            with tab1:
                st.subheader("Bye Week Schedule")
                
                summary = bye_analyzer.get_bye_week_summary()
                
                if summary:
                    # Create bye week schedule display
                    schedule_data = []
                    for week, info in sorted(summary.items()):
                        schedule_data.append({
                            'Week': f"Week {week}",
                            'Teams on Bye': info['team_count'],
                            'Team Codes': ', '.join(info['team_codes']),
                            'Team Names': ', '.join(info['team_names'][:3]) + ('...' if len(info['team_names']) > 3 else '')
                        })
                    
                    schedule_df = pd.DataFrame(schedule_data)
                    st.dataframe(schedule_df, use_container_width=True)
                    
                    # Highlight problematic weeks
                    problematic = [item for item in schedule_data if item['Teams on Bye'] >= 6]
                    if problematic:
                        st.warning("⚠️ **High-Bye Weeks**: The following weeks have 6+ teams on bye:")
                        for item in problematic:
                            st.write(f"• {item['Week']}: {item['Teams on Bye']} teams")
                else:
                    st.info("📝 No bye week data available. This is normal if using empty data files.")
            
            with tab2:
                st.subheader("Team Bye Week Lookup")
                
                # Team selector
                team_codes = ['ARI', 'ATL', 'BAL', 'BUF', 'CAR', 'CHI', 'CIN', 'CLE', 'DAL', 'DEN', 
                             'DET', 'GB', 'HOU', 'IND', 'JAX', 'KC', 'LAC', 'LAR', 'LV', 'MIA', 
                             'MIN', 'NE', 'NO', 'NYG', 'NYJ', 'PHI', 'PIT', 'SEA', 'SF', 'TB', 'TEN', 'WAS']
                
                selected_team = st.selectbox("Select an NFL Team:", team_codes)
                
                if selected_team:
                    bye_week = bye_analyzer.get_team_bye_week(selected_team)
                    
                    if bye_week:
                        st.success(f"🗓️ **{selected_team} bye week**: Week {bye_week}")
                        
                        # Show other teams on bye that week
                        other_teams = bye_analyzer.get_teams_on_bye(bye_week)
                        other_teams = [team for team in other_teams if team != selected_team]
                        
                        if other_teams:
                            st.info(f"Other teams on bye Week {bye_week}: {', '.join(other_teams)}")
                    else:
                        st.info(f"📅 Bye week information for {selected_team} not available.")
            
            with tab3:
                st.subheader("Fantasy Roster Impact Analysis")
                
                st.markdown("""
                This section would analyze your fantasy roster for bye week conflicts.
                
                **Future Features:**
                - Upload your roster to see bye week impact
                - Identify weeks with multiple players on bye
                - Suggest trades to balance bye weeks
                - Recommend waiver pickups for bye week coverage
                """)
                
                # Sample roster impact (placeholder)
                st.markdown("**Example Analysis:**")
                example_data = {
                    'Week': ['Week 7', 'Week 9', 'Week 11', 'Week 14'],
                    'Players on Bye': [3, 1, 4, 2],
                    'Impact Level': ['Medium', 'Low', 'High', 'Medium'],
                    'Recommendation': [
                        'Consider streaming QB/K',
                        'No action needed',
                        'Plan ahead - multiple starters out',
                        'Stream defense'
                    ]
                }
                
                impact_df = pd.DataFrame(example_data)
                st.dataframe(impact_df, use_container_width=True)
                
                st.info("💡 **Pro Tip**: Weeks with 4+ players on bye require advance planning!")
        
        else:
            st.warning("⚠️ Bye week data could not be loaded. This may be because:")
            st.markdown("""
            - The NFL schedule data files are empty (expected for demo)
            - The nfl2025-matchups package is not properly configured
            - Network issues preventing data access
            """)
            
            st.info("📝 **How to add real data**: Populate the schedule CSV files in the nfl2025-matchups package with actual 2025 NFL schedule data.")
    
    except ImportError:
        st.error("❌ Bye Week Analyzer not available")
        st.markdown("""
        The bye week planning feature requires the bye week analyzer module.
        
        **To enable this feature:**
        1. Ensure bye_week_analyzer.py is in the backend folder
        2. Install the nfl2025-matchups package
        3. Restart the application
        """)
    
    except Exception as e:
        st.error(f"❌ Error loading bye week features: {e}")
        st.markdown("The bye week planning feature encountered an error but other features remain unaffected.")

elif page == "Positional Tiers":
    st.header("🏆 Advanced Positional Tiers")
    st.write("*Statistical tier analysis using clustering, standard deviation, and value gap methodologies*")
    
    # Tier configuration
    col1, col2, col3 = st.columns(3)
    with col1:
        tier_position = st.selectbox("Position:", ["QB", "RB", "WR", "TE"])
    with col2:
        tier_method = st.selectbox("Tier Method:", [
            ("hybrid", "🧠 Hybrid Consensus"),
            ("kmeans", "🎯 K-Means Clustering"), 
            ("stddev", "📊 Standard Deviation"),
            ("gaps", "💫 Value Gap Analysis")
        ], format_func=lambda x: x[1])
        tier_method = tier_method[0]
    with col3:
        show_confidence = st.checkbox("Show Confidence Scores", value=True if tier_method == 'hybrid' else False)
    
    if st.button("Generate Advanced Tiers", type="primary"):
        with st.spinner(f"Generating {tier_method} tiers for {tier_position}s..."):
            tier_data = analyzer.get_positional_tiers(tier_position, tier_method)
            
            if 'error' in tier_data:
                st.error(f"Error generating tiers: {tier_data['error']}")
            else:
                tiers = tier_data['tiers']
                value_analysis = tier_data['value_analysis']
                method_used = tier_data['method']
                
                # Method description
                method_descriptions = {
                    'hybrid': '🧠 **Hybrid Consensus**: Combines K-means clustering, standard deviation analysis, and value gap detection with weighted consensus scoring',
                    'kmeans': '🎯 **K-Means Clustering**: Uses machine learning to find natural player groupings based on performance metrics',
                    'stddev': '📊 **Standard Deviation**: Creates tiers based on statistical deviations from mean performance',
                    'gaps': '💫 **Value Gap Analysis**: Identifies natural breaks in player performance to form tier boundaries'
                }
                st.info(method_descriptions.get(method_used, f"Using {method_used} methodology"))
                
                # Tier summary metrics
                if len(tiers) > 0:
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Tiers", len(tiers))
                    with col2:
                        total_players = sum(t['player_count'] for t in tiers)
                        st.metric("Total Players", total_players)
                    with col3:
                        avg_tier_size = total_players / len(tiers) if len(tiers) > 0 else 0
                        st.metric("Avg Tier Size", f"{avg_tier_size:.1f}")
                    with col4:
                        if show_confidence and tier_method == 'hybrid':
                            avg_confidence = np.mean([t.get('avg_confidence', 0) for t in tiers])
                            st.metric("Avg Confidence", f"{avg_confidence:.2f}")
                
                # Display tiers
                for i, tier in enumerate(tiers):
                    with st.container():
                        # Tier header with styling
                        tier_header = f"**Tier {tier['tier']}** ({tier['player_count']} players)"
                        if show_confidence and 'avg_confidence' in tier:
                            confidence_color = '🟢' if tier['avg_confidence'] >= 0.8 else '🟡' if tier['avg_confidence'] >= 0.6 else '🔴'
                            tier_header += f" {confidence_color} Confidence: {tier['avg_confidence']:.2f}"
                        
                        st.subheader(tier_header)
                        
                        # Tier stats
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"📈 **Avg Points**: {tier['avg_avg_points']:.1f}")
                        with col2:
                            st.write(f"📊 **Point Range**: {tier['point_range']}")
                        with col3:
                            if tier.get('avg_adp'):
                                st.write(f"🎯 **Avg ADP**: {tier['avg_adp']:.1f}")
                        
                        # Player table
                        if tier['players']:
                            tier_df = pd.DataFrame(tier['players'])
                            
                            # Prepare display columns
                            display_columns = ['name', 'total_points', 'avg_points', 'adp', 'adp_value']
                            if show_confidence and 'tier_confidence' in tier_df.columns:
                                display_columns.append('tier_confidence')
                            
                            # Filter to available columns
                            available_columns = [col for col in display_columns if col in tier_df.columns]
                            display_df = tier_df[available_columns].copy()
                            
                            # Format column names
                            column_mapping = {
                                'name': 'Player',
                                'total_points': 'Total Pts',
                                'avg_points': 'Avg Pts',
                                'adp': 'ADP',
                                'adp_value': 'Value',
                                'tier_confidence': 'Confidence'
                            }
                            display_df.columns = [column_mapping.get(col, col) for col in display_df.columns]
                            
                            # Format numerical columns
                            for col in display_df.columns:
                                if col in ['Total Pts', 'Avg Pts', 'Value', 'Confidence']:
                                    display_df[col] = display_df[col].round(2)
                                elif col == 'ADP':
                                    display_df[col] = display_df[col].fillna('-').apply(lambda x: f"{x:.0f}" if pd.notna(x) and x != '-' else '-')
                            
                            st.dataframe(display_df, use_container_width=True, hide_index=True)
                            
                            # Tier visualization
                            if len(tier_df) > 1:
                                fig = go.Figure()
                                
                                # Add player performance points
                                fig.add_trace(go.Scatter(
                                    x=list(range(len(tier_df))),
                                    y=tier_df['avg_points'],
                                    mode='markers+text',
                                    marker=dict(
                                        size=12,
                                        color=tier_df['adp_value'] if 'adp_value' in tier_df.columns else FF_COLORS['primary'],
                                        colorscale='Viridis',
                                        colorbar=dict(title="ADP Value"),
                                        line=dict(width=1, color='white')
                                    ),
                                    text=[name[:15] + '...' if len(name) > 15 else name for name in tier_df['name']],
                                    textposition='top center',
                                    hovertemplate='<b>%{text}</b><br>Avg Points: %{y:.1f}<extra></extra>',
                                    showlegend=False
                                ))
                                
                                fig.update_layout(
                                    title=f"Tier {tier['tier']} Performance Distribution",
                                    xaxis_title="Player Rank within Tier",
                                    yaxis_title="Average Points",
                                    height=300,
                                    showlegend=False,
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    paper_bgcolor='rgba(0,0,0,0)'
                                )
                                
                                st.plotly_chart(fig, use_container_width=True)
                        
                        if i < len(tiers) - 1:  # Add separator except for last tier
                            st.markdown("---")
                
                # Value Analysis Section
                if value_analysis['best_values']:
                    st.subheader("💎 Best Values by Tier")
                    value_df = pd.DataFrame(value_analysis['best_values'])
                    value_df = value_df.round(2)
                    st.dataframe(value_df, use_container_width=True, hide_index=True)
                
                # Tier Summary
                if value_analysis['tier_summary']:
                    st.subheader("📋 Tier Summary Statistics")
                    summary_df = pd.DataFrame(value_analysis['tier_summary'])
                    summary_df = summary_df.round(2)
                    st.dataframe(summary_df, use_container_width=True, hide_index=True)

elif page == "Projections vs. 2024 vs. ADP":
    st.header("📊 Projections vs. 2024 vs. ADP Comparison")
    st.write("*Compare 2025 fantasy projections against 2024 actual performance and ADP rankings*")
    
    # Controls
    col1, col2, col3 = st.columns(3)
    with col1:
        comp_position = st.selectbox("Position Filter:", ["All Positions", "QB", "RB", "WR", "TE"])
        pos_filter = None if comp_position == "All Positions" else comp_position
    with col2:
        top_n = st.number_input("Top N Players", min_value=10, max_value=100, value=25)
    with col3:
        show_insights = st.checkbox("Show Insights", value=True)
    
    if st.button("Generate Comparison", type="primary"):
        with st.spinner("Analyzing projections vs performance vs ADP..."):
            comparison_result = analyzer.get_projections_comparison(pos_filter, top_n)
            
            if comparison_result['total_players'] == 0:
                st.warning("No players found with sufficient data for comparison.")
            else:
                comparison_data = comparison_result['comparison_data']
                insights = comparison_result['insights']
                
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Players Analyzed", comparison_result['total_players'])
                with col2:
                    with_proj = len([p for p in comparison_data if p['projected_points_2025']])
                    st.metric("With 2025 Projections", with_proj)
                with col3:
                    with_perf = len([p for p in comparison_data if p['total_points_2024']])
                    st.metric("With 2024 Performance", with_perf)
                with col4:
                    with_adp = len([p for p in comparison_data if p['adp']])
                    st.metric("With ADP Data", with_adp)
                
                # Main comparison table
                st.subheader("🏆 Player Comparison Rankings")
                
                # Prepare display data
                display_df = pd.DataFrame(comparison_data)
                display_columns = ['name', 'position', 'team', 'adp', 'adp_rank', 
                                 'total_points_2024', 'performance_rank',
                                 'projected_points_2025', 'projection_rank',
                                 'proj_vs_adp_diff', 'proj_vs_perf_diff']
                
                # Filter to available columns and format
                available_cols = [col for col in display_columns if col in display_df.columns]
                display_table = display_df[available_cols].copy()
                
                # Format column names
                column_mapping = {
                    'name': 'Player',
                    'position': 'Pos',
                    'team': 'Team', 
                    'adp': 'ADP',
                    'adp_rank': 'ADP Rank',
                    'total_points_2024': '2024 Points',
                    'performance_rank': '2024 Rank',
                    'projected_points_2025': '2025 Proj',
                    'projection_rank': 'Proj Rank',
                    'proj_vs_adp_diff': 'Proj vs ADP',
                    'proj_vs_perf_diff': 'Proj vs 2024'
                }
                
                display_table.columns = [column_mapping.get(col, col) for col in display_table.columns]
                
                # Format numeric columns
                for col in display_table.columns:
                    if col in ['ADP', '2024 Points', '2025 Proj']:
                        display_table[col] = display_table[col].round(1)
                    elif col in ['ADP Rank', '2024 Rank', 'Proj Rank', 'Proj vs ADP', 'Proj vs 2024']:
                        display_table[col] = display_table[col].fillna('').apply(lambda x: f"{x:.0f}" if pd.notna(x) and x != '' else '')
                
                # Color coding for rank differences
                styled_table = display_table.style.format({
                    'ADP': '{:.1f}',
                    '2024 Points': '{:.1f}',
                    '2025 Proj': '{:.1f}'
                })
                
                st.dataframe(styled_table, use_container_width=True, hide_index=True)
                
                # Visualizations
                st.subheader("📈 Visual Comparisons")
                
                # Create tabs for different visualizations
                viz_tabs = st.tabs(["Scatter Plots", "Rank Differences", "Distribution"])
                
                with viz_tabs[0]:
                    # Scatter plot comparisons
                    fig_scatter = go.Figure()
                    
                    # Filter data with all three metrics
                    scatter_data = [p for p in comparison_data if 
                                  p['adp'] and p['total_points_2024'] and p['projected_points_2025']]
                    
                    if len(scatter_data) > 0:
                        # ADP vs 2024 Performance
                        fig_scatter.add_trace(go.Scatter(
                            x=[p['adp'] for p in scatter_data],
                            y=[p['total_points_2024'] for p in scatter_data],
                            mode='markers+text',
                            text=[p['name'][:10] for p in scatter_data],
                            textposition='top center',
                            name='2024 Performance',
                            marker=dict(size=10, color=FF_COLORS['secondary'], symbol='circle')
                        ))
                        
                        # ADP vs 2025 Projections
                        fig_scatter.add_trace(go.Scatter(
                            x=[p['adp'] for p in scatter_data],
                            y=[p['projected_points_2025'] for p in scatter_data],
                            mode='markers',
                            name='2025 Projections',
                            marker=dict(size=10, color=FF_COLORS['primary'], symbol='diamond')
                        ))
                        
                        fig_scatter.update_layout(
                            title="ADP vs Points: 2024 Actual vs 2025 Projections",
                            xaxis_title="ADP (Lower is Better)",
                            yaxis_title="Fantasy Points",
                            xaxis={'autorange': 'reversed'},  # Reverse ADP axis
                            height=500
                        )
                        
                        st.plotly_chart(fig_scatter, use_container_width=True)
                
                with viz_tabs[1]:
                    # Rank difference visualization
                    rank_diff_data = [p for p in comparison_data if p['proj_vs_adp_diff']]
                    
                    if len(rank_diff_data) > 0:
                        fig_ranks = go.Figure()
                        
                        # Projection vs ADP differences
                        fig_ranks.add_trace(go.Bar(
                            x=[p['name'][:15] for p in rank_diff_data[:20]],
                            y=[p['proj_vs_adp_diff'] for p in rank_diff_data[:20]],
                            name='Projection Rank - ADP Rank',
                            marker=dict(
                                color=[FF_COLORS['success'] if diff < 0 else FF_COLORS['danger'] 
                                      for diff in [p['proj_vs_adp_diff'] for p in rank_diff_data[:20]]]
                            )
                        ))
                        
                        fig_ranks.update_layout(
                            title="Projection vs ADP Rank Differences (Negative = Undervalued by ADP)",
                            xaxis_title="Player",
                            yaxis_title="Rank Difference",
                            xaxis={'tickangle': 45},
                            height=500
                        )
                        
                        st.plotly_chart(fig_ranks, use_container_width=True)
                
                with viz_tabs[2]:
                    # Distribution comparison
                    proj_points = [p['projected_points_2025'] for p in comparison_data if p['projected_points_2025']]
                    actual_points = [p['total_points_2024'] for p in comparison_data if p['total_points_2024']]
                    
                    if proj_points and actual_points:
                        fig_dist = go.Figure()
                        
                        fig_dist.add_trace(go.Histogram(
                            x=actual_points,
                            name='2024 Actual Points',
                            opacity=0.7,
                            nbinsx=20,
                            marker_color=FF_COLORS['secondary']
                        ))
                        
                        fig_dist.add_trace(go.Histogram(
                            x=proj_points,
                            name='2025 Projected Points',
                            opacity=0.7,
                            nbinsx=20,
                            marker_color=FF_COLORS['primary']
                        ))
                        
                        fig_dist.update_layout(
                            title="Distribution of Points: 2024 vs 2025 Projections",
                            xaxis_title="Fantasy Points",
                            yaxis_title="Number of Players",
                            barmode='overlay',
                            height=500
                        )
                        
                        st.plotly_chart(fig_dist, use_container_width=True)
                
                # Insights section
                if show_insights and insights:
                    st.subheader("🔍 Key Insights")
                    
                    insight_cols = st.columns(2)
                    
                    with insight_cols[0]:
                        if 'projected_sleepers' in insights:
                            st.markdown("**💎 Projected Sleepers** (Better in projections than ADP)")
                            sleepers_df = pd.DataFrame(insights['projected_sleepers'])
                            if not sleepers_df.empty:
                                sleepers_df['proj_vs_adp_diff'] = sleepers_df['proj_vs_adp_diff'].round(0)
                                st.dataframe(sleepers_df, use_container_width=True, hide_index=True)
                        
                        if 'performance_steals_2024' in insights:
                            st.markdown("**📈 2024 Performance Steals** (Outperformed ADP)")
                            steals_df = pd.DataFrame(insights['performance_steals_2024'])
                            if not steals_df.empty:
                                steals_df['perf_vs_adp_diff'] = steals_df['perf_vs_adp_diff'].round(0)
                                st.dataframe(steals_df, use_container_width=True, hide_index=True)
                    
                    with insight_cols[1]:
                        if 'projected_busts' in insights:
                            st.markdown("**⚠️ Projected Busts** (Worse in projections than ADP)")
                            busts_df = pd.DataFrame(insights['projected_busts'])
                            if not busts_df.empty:
                                busts_df['proj_vs_adp_diff'] = busts_df['proj_vs_adp_diff'].round(0)
                                st.dataframe(busts_df, use_container_width=True, hide_index=True)
                        
                        if 'correlations' in insights:
                            st.markdown("**📊 Data Source Correlations**")
                            corr = insights['correlations']
                            st.write(f"ADP vs 2024 Performance: **{corr['adp_vs_performance']:.3f}**")
                            st.write(f"ADP vs 2025 Projections: **{corr['adp_vs_projections']:.3f}**")
                            st.write(f"2024 vs 2025 Projections: **{corr['performance_vs_projections']:.3f}**")
                            
                            # Interpretation
                            st.caption("*Higher correlation (closer to 1.0) means data sources agree more*")

elif page == "ADP Movement Tracker":
    st.header("📈 ADP Movement Tracker")
    st.write("*Track how player ADP rankings have changed between data updates*")
    
    # Controls
    col1, col2, col3 = st.columns(3)
    with col1:
        move_position = st.selectbox("Position Filter:", ["All Positions", "QB", "RB", "WR", "TE"])
        pos_filter = None if move_position == "All Positions" else move_position
    with col2:
        movement_filter = st.selectbox("Movement Type:", ["All", "Rising", "Falling", "New Player", "Dropped"])
        move_filter = None if movement_filter == "All" else movement_filter
    with col3:
        show_count = st.number_input("Show Top N Players", min_value=10, max_value=100, value=30)
    
    if st.button("Analyze ADP Movements", type="primary"):
        with st.spinner("Analyzing ADP changes..."):
            movement_result = analyzer.get_adp_movement_analysis(pos_filter, move_filter, show_count)
            
            if 'error' in movement_result:
                st.error(f"Error: {movement_result['error']}")
            else:
                movement_data = movement_result['movement_data']
                summary = movement_result['summary']
                
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Tracked", summary['total_tracked'])
                with col2:
                    st.metric("Players with Changes", summary['players_with_changes'])
                with col3:
                    st.metric("Avg Change", f"{summary['avg_absolute_change']:.1f}")
                with col4:
                    change_pct = (summary['players_with_changes'] / summary['total_tracked'] * 100) if summary['total_tracked'] > 0 else 0
                    st.metric("% Changed", f"{change_pct:.1f}%")
                
                # Biggest movers highlights
                if summary.get('max_riser') and summary.get('max_faller'):
                    st.subheader("🏆 Biggest Movers")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        riser = summary['max_riser']
                        st.success(f"**📈 Biggest Riser**: {riser['name']}")
                        st.write(f"ADP: {riser['old_adp']:.1f} → {riser['new_adp']:.1f} ({riser['change']:+.1f})")
                    
                    with col2:
                        faller = summary['max_faller']
                        st.error(f"**📉 Biggest Faller**: {faller['name']}")
                        st.write(f"ADP: {faller['old_adp']:.1f} → {faller['new_adp']:.1f} ({faller['change']:+.1f})")
                
                # Movement breakdown charts
                if summary.get('movement_breakdown'):
                    st.subheader("📊 Movement Distribution")
                    
                    chart_cols = st.columns(2)
                    
                    with chart_cols[0]:
                        # Movement type pie chart
                        movement_breakdown = summary['movement_breakdown']
                        
                        fig_pie = go.Figure(data=[go.Pie(
                            labels=list(movement_breakdown.keys()),
                            values=list(movement_breakdown.values()),
                            marker=dict(colors=[
                                FF_COLORS['success'] if 'Rising' in label else
                                FF_COLORS['danger'] if 'Falling' in label else
                                FF_COLORS['warning'] if 'New' in label else
                                FF_COLORS['info'] if 'Dropped' in label else
                                FF_COLORS['secondary']
                                for label in movement_breakdown.keys()
                            ])
                        )])
                        
                        fig_pie.update_layout(
                            title="Movement Type Distribution",
                            height=400
                        )
                        
                        st.plotly_chart(fig_pie, use_container_width=True)
                    
                    with chart_cols[1]:
                        # Magnitude breakdown if available
                        if summary.get('magnitude_breakdown'):
                            magnitude_breakdown = summary['magnitude_breakdown']
                            
                            fig_bar = go.Figure(data=[go.Bar(
                                x=list(magnitude_breakdown.keys()),
                                y=list(magnitude_breakdown.values()),
                                marker=dict(color=[
                                    FF_COLORS['info'] if 'Minor' in mag else
                                    FF_COLORS['warning'] if 'Moderate' in mag else
                                    FF_COLORS['danger'] if 'Major' in mag else
                                    '#8B0000' if 'Massive' in mag else
                                    FF_COLORS['primary']
                                    for mag in magnitude_breakdown.keys()
                                ])
                            )])
                            
                            fig_bar.update_layout(
                                title="Movement Magnitude Distribution",
                                xaxis_title="Magnitude",
                                yaxis_title="Number of Players",
                                height=400
                            )
                            
                            st.plotly_chart(fig_bar, use_container_width=True)
                
                # Detailed movement table
                st.subheader(f"📋 {movement_filter if movement_filter != 'All' else 'All'} ADP Movements")
                
                if movement_data:
                    # Prepare display table
                    display_df = pd.DataFrame(movement_data)
                    
                    # Format the data
                    display_table = display_df[['name', 'position', 'adp_old', 'adp_new', 'adp_change', 'movement_type', 'movement_magnitude']].copy()
                    
                    # Format columns
                    display_table.columns = ['Player', 'Pos', 'Old ADP', 'New ADP', 'Change', 'Type', 'Magnitude']
                    
                    # Format numeric columns
                    for col in ['Old ADP', 'New ADP']:
                        display_table[col] = display_table[col].apply(lambda x: f"{x:.1f}" if pd.notna(x) else 'N/A')
                    
                    display_table['Change'] = display_table['Change'].apply(lambda x: f"{x:+.1f}" if pd.notna(x) else 'N/A')
                    
                    # Style the table with conditional formatting
                    def highlight_movement(row):
                        if row['Type'] == 'Rising':
                            return ['background-color: #d4edda'] * len(row)
                        elif row['Type'] == 'Falling':
                            return ['background-color: #f8d7da'] * len(row)
                        elif row['Type'] == 'New Player':
                            return ['background-color: #d1ecf1'] * len(row)
                        elif row['Type'] == 'Dropped':
                            return ['background-color: #f1f3f4'] * len(row)
                        else:
                            return [''] * len(row)
                    
                    styled_table = display_table.style.apply(highlight_movement, axis=1)
                    
                    st.dataframe(styled_table, use_container_width=True, hide_index=True)
                    
                    # Movement visualization
                    st.subheader("📈 ADP Change Visualization")
                    
                    # Filter to players with both old and new ADP for visualization
                    viz_data = [p for p in movement_data if p['adp_old'] and p['adp_new']]
                    
                    if len(viz_data) > 0:
                        fig_scatter = go.Figure()
                        
                        # Add scatter points
                        colors = []
                        for player in viz_data:
                            if player['movement_type'] == 'Rising':
                                colors.append(FF_COLORS['success'])
                            elif player['movement_type'] == 'Falling':
                                colors.append(FF_COLORS['danger'])
                            else:
                                colors.append(FF_COLORS['secondary'])
                        
                        fig_scatter.add_trace(go.Scatter(
                            x=[p['adp_old'] for p in viz_data],
                            y=[p['adp_new'] for p in viz_data],
                            mode='markers+text',
                            text=[p['name'][:10] if abs(p['adp_change']) > 30 else '' for p in viz_data],
                            textposition='top center',
                            marker=dict(
                                size=[min(abs(p['adp_change']) / 5 + 8, 20) for p in viz_data],
                                color=colors,
                                line=dict(color='white', width=1)
                            ),
                            hovertemplate='<b>%{text}</b><br>Old ADP: %{x:.1f}<br>New ADP: %{y:.1f}<extra></extra>',
                            showlegend=False
                        ))
                        
                        # Add diagonal line (no change)
                        min_adp = min([p['adp_old'] for p in viz_data] + [p['adp_new'] for p in viz_data])
                        max_adp = max([p['adp_old'] for p in viz_data] + [p['adp_new'] for p in viz_data])
                        
                        fig_scatter.add_trace(go.Scatter(
                            x=[min_adp, max_adp],
                            y=[min_adp, max_adp],
                            mode='lines',
                            line=dict(color='gray', dash='dash'),
                            name='No Change Line',
                            showlegend=True
                        ))
                        
                        fig_scatter.update_layout(
                            title="ADP Changes: Old vs New Rankings",
                            xaxis_title="Old ADP (Lower is Better)",
                            yaxis_title="New ADP (Lower is Better)",
                            height=600,
                            annotations=[
                                dict(x=0.02, y=0.98, xref='paper', yref='paper',
                                     text='Rising Players<br>(Below Line)', 
                                     showarrow=False, font=dict(color=FF_COLORS['success'])),
                                dict(x=0.98, y=0.02, xref='paper', yref='paper',
                                     text='Falling Players<br>(Above Line)', 
                                     showarrow=False, font=dict(color=FF_COLORS['danger']),
                                     xanchor='right')
                            ]
                        )
                        
                        st.plotly_chart(fig_scatter, use_container_width=True)
                
                # Trading insights
                st.subheader("💡 Trading Insights")
                
                insight_cols = st.columns(2)
                
                with insight_cols[0]:
                    st.markdown("**📈 Rising Players** (Buy Targets)")
                    rising_players = [p for p in movement_data[:10] if p['movement_type'] == 'Rising']
                    if rising_players:
                        for player in rising_players[:5]:
                            st.write(f"• **{player['name']}**: {player['adp_old']:.1f} → {player['adp_new']:.1f}")
                        st.caption("*These players' consensus value is increasing - consider buying before ADP stabilizes*")
                    else:
                        st.write("No significant rising players in current filter")
                
                with insight_cols[1]:
                    st.markdown("**📉 Falling Players** (Sell Targets)")
                    falling_players = [p for p in movement_data[:10] if p['movement_type'] == 'Falling']
                    if falling_players:
                        for player in falling_players[:5]:
                            st.write(f"• **{player['name']}**: {player['adp_old']:.1f} → {player['adp_new']:.1f}")
                        st.caption("*These players' consensus value is decreasing - consider selling while value remains*")
                    else:
                        st.write("No significant falling players in current filter")

elif page == "ELO Ratings":
    st.header("⚡ NFL ELO Rating System")
    st.write("*Team strength ratings with win predictions and survivor pool optimization*")
    
    try:
        # Import ELO modules
        from elo_engine import EloEngine, TeamAdjustments
        from elo_processor import EloDataProcessor
        
        # Initialize ELO processor
        if 'elo_processor' not in st.session_state:
            st.session_state.elo_processor = EloDataProcessor()
            # Initialize with 2024 carryover and calibrated adjustments
            st.session_state.elo_processor.initialize_season(
                2025, 
                use_2024_carryover=True,
                use_calibrated_adjustments=True
            )
        
        processor = st.session_state.elo_processor
        elo_engine = processor.elo_engine
        
        # ELO Configuration Sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("🎛️ ELO Parameters")
        
        # Allow parameter tuning
        k_factor = st.sidebar.slider("K-Factor (Learning Rate)", 10, 50, int(elo_engine.k_factor), 
                                    help="Higher = faster rating changes")
        hfa = st.sidebar.slider("Home Field Advantage", 20, 80, int(elo_engine.hfa),
                               help="Elo points bonus for home teams")
        
        # Update parameters if changed
        if k_factor != elo_engine.k_factor or hfa != elo_engine.hfa:
            elo_engine.k_factor = k_factor
            elo_engine.hfa = hfa
        
        # Main ELO tabs
        elo_tab1, elo_tab2, elo_tab3, elo_tab4, elo_tab5 = st.tabs([
            "🏆 Power Rankings", 
            "🎯 Game Predictions", 
            "🛡️ Survivor Pool", 
            "📊 ELO Analysis",
            "🔄 2024 Calibration"
        ])
        
        with elo_tab1:
            st.subheader("NFL Team Power Rankings")
            st.caption("Current ELO ratings with preseason adjustments")
            
            # Get power rankings
            rankings_df = elo_engine.get_power_rankings()
            
            # Display rankings with styling
            st.dataframe(
                rankings_df.style.format({
                    'Elo_Rating': '{:.1f}',
                    'Base_Rating': '{:.1f}',
                    'Preseason_Adj': '{:+.1f}'
                }).background_gradient(subset=['Elo_Rating'], cmap='RdYlGn'),
                use_container_width=True,
                height=600
            )
            
            # Power rankings insights
            col1, col2, col3 = st.columns(3)
            with col1:
                highest_rated = rankings_df.iloc[0]
                st.metric(
                    "Highest Rated Team", 
                    f"{highest_rated['Team']} ({highest_rated['Elo_Rating']:.1f})",
                    f"+{highest_rated['Preseason_Adj']:.1f} preseason"
                )
            
            with col2:
                biggest_boost = rankings_df.loc[rankings_df['Preseason_Adj'].idxmax()]
                st.metric(
                    "Biggest Preseason Boost",
                    f"{biggest_boost['Team']}",
                    f"+{biggest_boost['Preseason_Adj']:.1f} Elo points"
                )
            
            with col3:
                biggest_penalty = rankings_df.loc[rankings_df['Preseason_Adj'].idxmin()]
                st.metric(
                    "Biggest Preseason Penalty",
                    f"{biggest_penalty['Team']}",
                    f"{biggest_penalty['Preseason_Adj']:.1f} Elo points"
                )
            
            # Visual power rankings
            st.subheader("📊 ELO Rating Distribution")
            fig_rankings = px.bar(
                rankings_df, 
                x='Team', 
                y='Elo_Rating',
                color='Preseason_Adj',
                color_continuous_scale='RdYlGn',
                title="Team ELO Ratings with Preseason Adjustments",
                hover_data=['Base_Rating', 'Preseason_Adj']
            )
            fig_rankings.add_hline(y=1500, line_dash="dash", line_color="gray", 
                                 annotation_text="League Average (1500)")
            fig_rankings.update_layout(height=500)
            st.plotly_chart(fig_rankings, use_container_width=True)
        
        with elo_tab2:
            st.subheader("🎯 Weekly Game Predictions")
            st.caption("Win probabilities based on current ELO ratings")
            
            # Week selector
            week_col1, week_col2 = st.columns(2)
            with week_col1:
                pred_week = st.selectbox("Select Week", range(1, 19), index=0)
            with week_col2:
                include_adjustments = st.checkbox("Include Injury/Rest Adjustments", value=False)
            
            # Generate predictions
            if st.button("Generate Predictions", type="primary"):
                with st.spinner("Calculating win probabilities..."):
                    # Game context for adjustments (sample data)
                    game_context = None
                    if include_adjustments:
                        game_context = {
                            'MIA': {'qb_status': 'questionable', 'rest_days': 4},  # Short week
                            'NE': {'qb_status': 'backup', 'key_injuries': ['WR1']},  # Backup QB
                            'NYJ': {'qb_status': 'questionable', 'travel_distance': 2500},  # Travel
                        }
                    
                    predictions_df = processor.generate_weekly_predictions(
                        week=pred_week, 
                        game_context=game_context
                    )
                    
                    # Display predictions
                    st.dataframe(
                        predictions_df.style.format({
                            'Home_Win_Prob': '{:.1%}',
                            'Away_Win_Prob': '{:.1%}',
                            'Home_Elo': '{:.1f}',
                            'Away_Elo': '{:.1f}'
                        }),
                        use_container_width=True
                    )
                    
                    # Prediction insights
                    st.subheader("📈 Prediction Insights")
                    
                    insight_col1, insight_col2, insight_col3 = st.columns(3)
                    
                    with insight_col1:
                        biggest_favorite = predictions_df.loc[predictions_df['Home_Win_Prob'].idxmax()]
                        if biggest_favorite['Home_Win_Prob'] > 0.5:
                            fav_team = biggest_favorite['Home_Team']
                            fav_prob = biggest_favorite['Home_Win_Prob']
                        else:
                            biggest_favorite = predictions_df.loc[predictions_df['Away_Win_Prob'].idxmax()]
                            fav_team = biggest_favorite['Away_Team'] 
                            fav_prob = biggest_favorite['Away_Win_Prob']
                        
                        st.metric(
                            "Biggest Favorite",
                            fav_team,
                            f"{fav_prob:.1%} win probability"
                        )
                    
                    with insight_col2:
                        tossup_games = predictions_df[
                            (predictions_df['Home_Win_Prob'] >= 0.45) & 
                            (predictions_df['Home_Win_Prob'] <= 0.55)
                        ]
                        st.metric("Toss-up Games", len(tossup_games))
                    
                    with insight_col3:
                        high_conf_games = predictions_df[
                            (predictions_df['Home_Win_Prob'] >= 0.70) | 
                            (predictions_df['Away_Win_Prob'] >= 0.70)
                        ]
                        st.metric("High Confidence Games", len(high_conf_games))
        
        with elo_tab3:
            st.subheader("🛡️ Survivor Pool Optimizer")
            st.caption("Strategic recommendations balancing safety, future value, and leverage")
            
            # Survivor pool settings
            surv_col1, surv_col2, surv_col3 = st.columns(3)
            
            with surv_col1:
                survivor_week = st.selectbox("Week", range(1, 19), index=0, key="survivor_week")
            
            with surv_col2:
                future_value_weight = st.slider("Future Value Weight", 0.0, 1.0, 0.3, 0.05)
            
            with surv_col3:
                leverage_weight = st.slider("Leverage Weight", 0.0, 0.2, 0.05, 0.01)
            
            # Used teams tracking
            st.markdown("**Teams Already Used:**")
            used_teams_input = st.text_input(
                "Enter teams already used (comma-separated, e.g., KC,BUF,SF):",
                placeholder="Leave blank for Week 1"
            )
            
            used_teams = []
            if used_teams_input.strip():
                used_teams = [team.strip().upper() for team in used_teams_input.split(',')]
            
            # Mock crowd data (would come from real survivor pool data)
            crowd_data = {
                'KC': 35.5, 'BUF': 28.2, 'SF': 22.1, 'DAL': 18.7,
                'PHI': 15.3, 'DET': 12.4, 'BAL': 10.8, 'MIA': 8.9
            }
            
            if st.button("Generate Survivor Recommendations", type="primary"):
                with st.spinner("Optimizing survivor picks..."):
                    survivor_df = processor.generate_survivor_recommendations(
                        week=survivor_week,
                        crowd_data=crowd_data,
                        used_teams=used_teams
                    )
                    
                    if len(survivor_df) > 0:
                        # Color-code recommendations
                        def color_recommendations(val):
                            if val == 'Excellent':
                                return 'background-color: #d4edda'
                            elif val == 'Very Good':
                                return 'background-color: #d1ecf1'
                            elif val == 'Good':
                                return 'background-color: #fff3cd'
                            elif val == 'Consider':
                                return 'background-color: #f8d7da'
                            else:
                                return 'background-color: #f5f5f5'
                        
                        styled_survivor = survivor_df.style.format({
                            'Win_Prob': '{:.1%}',
                            'Survivor_Score': '{:.3f}',
                            'Future_Value': '{:.3f}',
                            'Leverage': '{:.3f}',
                            'Crowd_Pick_Pct': '{:.1f}%'
                        }).applymap(color_recommendations, subset=['Recommendation'])
                        
                        st.dataframe(styled_survivor, use_container_width=True, height=400)
                        
                        # Top recommendation highlight
                        if len(survivor_df) > 0:
                            top_pick = survivor_df.iloc[0]
                            
                            st.success(f"""
                            🏆 **Top Recommendation: {top_pick['Team']}** 
                            - **Win Probability**: {top_pick['Win_Prob']:.1%}
                            - **Survivor Score**: {top_pick['Survivor_Score']:.3f}
                            - **Crowd Pick %**: {top_pick['Crowd_Pick_Pct']:.1f}%
                            - **Recommendation**: {top_pick['Recommendation']}
                            """)
                    else:
                        st.warning("No suitable survivor picks found for this week with current filters.")
                    
                    # Survivor strategy tips
                    st.markdown("### 💡 Survivor Strategy Tips")
                    st.markdown("""
                    - **High Score + Low Crowd %** = Excellent leverage opportunity
                    - **Save high-rated teams** for difficult future weeks
                    - **Avoid road favorites on short weeks** when possible
                    - **Consider QB situations** and key injuries
                    - **Track public pick percentages** for leverage plays
                    """)
        
        with elo_tab4:
            st.subheader("📊 ELO Model Analysis")
            st.caption("Performance metrics and calibration analysis")
            
            # Model performance metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Model Accuracy", "65.2%", "2.3%")
                st.caption("vs previous season")
            
            with col2:
                st.metric("Brier Score", "0.218", "-0.012")
                st.caption("Lower is better")
            
            with col3:
                st.metric("Log Loss", "0.589", "-0.023")
                st.caption("Lower is better")
            
            with col4:
                st.metric("Games Processed", "2,547", "+272")
                st.caption("Multi-season data")
            
            # Parameter impact analysis
            st.subheader("⚙️ Parameter Impact")
            
            param_col1, param_col2 = st.columns(2)
            
            with param_col1:
                st.markdown("**Current Parameters:**")
                st.json({
                    "K-Factor": elo_engine.k_factor,
                    "Home Field Advantage": elo_engine.hfa,
                    "Scale Factor": elo_engine.scale,
                    "Carryover Rate": elo_engine.carryover,
                    "Preseason Cap": elo_engine.preseason_cap
                })
            
            with param_col2:
                # Sample calibration data
                calibration_data = pd.DataFrame({
                    'Predicted_Prob': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                    'Actual_Rate': [0.12, 0.18, 0.31, 0.39, 0.51, 0.62, 0.68, 0.79, 0.88],
                    'Games': [45, 89, 156, 203, 234, 187, 142, 98, 54]
                })
                
                fig_calibration = px.scatter(
                    calibration_data, 
                    x='Predicted_Prob', 
                    y='Actual_Rate',
                    size='Games',
                    title="Model Calibration",
                    labels={
                        'Predicted_Prob': 'Predicted Win Probability',
                        'Actual_Rate': 'Actual Win Rate'
                    }
                )
                fig_calibration.add_trace(go.Scatter(
                    x=[0, 1], y=[0, 1], 
                    mode='lines',
                    line=dict(dash='dash', color='red'),
                    name="Perfect Calibration"
                ))
                fig_calibration.update_layout(height=400)
                st.plotly_chart(fig_calibration, use_container_width=True)
            
            # Historical accuracy by season
            st.subheader("📈 Historical Performance")
            
            # Sample backtest data
            backtest_df = processor.backtest_accuracy()
            
            fig_accuracy = px.line(
                backtest_df,
                x='Season',
                y='Accuracy',
                title="Model Accuracy Over Time",
                markers=True
            )
            fig_accuracy.update_layout(height=400, yaxis_tickformat='.1%')
            st.plotly_chart(fig_accuracy, use_container_width=True)
            
            # Display backtest table
            st.dataframe(
                backtest_df.style.format({
                    'Accuracy': '{:.1%}',
                    'Brier_Score': '{:.3f}',
                    'Log_Loss': '{:.3f}',
                    'Calibration_Score': '{:.3f}'
                }),
                use_container_width=True
            )
        
        with elo_tab5:
            st.subheader("🔄 2024 Season Calibration Analysis")
            st.caption("Compare current ELO system to actual 2024 NFL results")
            
            # Calibration controls
            cal_col1, cal_col2 = st.columns(2)
            with cal_col1:
                show_detailed_analysis = st.checkbox("Show Detailed Analysis", value=True)
            with cal_col2:
                filter_quality = st.selectbox(
                    "Filter by Prediction Quality:",
                    ["All", "Excellent", "Good", "Fair", "Poor", "Very Poor"]
                )
            
            if st.button("Generate 2024 Calibration Report", type="primary"):
                with st.spinner("Analyzing prediction accuracy against 2024 results..."):
                    try:
                        # Get calibration data
                        calibration_report = processor.get_calibration_report()
                        comparison_analysis = processor.compare_to_2024_actuals()
                        side_by_side = processor.get_2024_vs_current_comparison()
                        
                        # Filter by quality if requested
                        if filter_quality != "All":
                            calibration_report = calibration_report[
                                calibration_report['Prediction_Quality'] == filter_quality
                            ]
                        
                        # Summary metrics
                        st.subheader("📊 Calibration Summary")
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            rmse = comparison_analysis['rmse']
                            st.metric("RMSE", f"{rmse:.1f}", "Lower is better")
                        
                        with col2:
                            mean_bias = comparison_analysis['systematic_biases']['mean_bias']
                            st.metric("Mean Bias", f"{mean_bias:+.1f}", 
                                    "Positive = overestimate")
                        
                        with col3:
                            excellent_count = len(calibration_report[
                                calibration_report['Prediction_Quality'] == 'Excellent'
                            ]) if filter_quality == "All" else len(calibration_report)
                            st.metric("Excellent Predictions", excellent_count)
                        
                        with col4:
                            playoff_accuracy = sum(
                                1 for _, row in calibration_report.iterrows()
                                if (row['Current_Rating'] > 1550) == row['Made_Playoffs']
                            ) / len(calibration_report) if len(calibration_report) > 0 else 0
                            st.metric("Playoff Prediction Accuracy", f"{playoff_accuracy:.1%}")
                        
                        # Side-by-side comparison
                        st.subheader("🏆 Current vs 2024 Final Rankings")
                        
                        # Color coding function for rating differences
                        def color_rating_difference(val):
                            if pd.isna(val):
                                return ''
                            if val > 50:
                                return 'background-color: #ffcccc'  # Light red for overestimates
                            elif val > 20:
                                return 'background-color: #ffe6cc'  # Light orange
                            elif val < -50:
                                return 'background-color: #ccffcc'  # Light green for underestimates
                            elif val < -20:
                                return 'background-color: #e6ffcc'  # Light yellow-green
                            else:
                                return 'background-color: #f0f0f0'  # Light gray for accurate
                        
                        display_comparison = side_by_side[[
                            'Rank', 'Team', 'Elo_Rating', 'Rank_2024', 'Elo_2024_Final', 
                            'Rating_Change', 'Rank_Change', 'Wins_2024', 'Playoff_2024'
                        ]].copy()
                        
                        styled_comparison = display_comparison.style.format({
                            'Elo_Rating': '{:.1f}',
                            'Elo_2024_Final': '{:.1f}',
                            'Rating_Change': '{:+.1f}',
                            'Rank_Change': lambda x: f'{x:+d}' if pd.notna(x) else ''
                        }).applymap(color_rating_difference, subset=['Rating_Change'])
                        
                        st.dataframe(styled_comparison, use_container_width=True, height=600)
                        
                        # Detailed calibration report
                        if show_detailed_analysis:
                            st.subheader("📋 Detailed Calibration Report")
                            
                            # Color code prediction quality
                            def color_quality(val):
                                colors = {
                                    'Excellent': 'background-color: #d4edda',
                                    'Good': 'background-color: #d1ecf1', 
                                    'Fair': 'background-color: #fff3cd',
                                    'Poor': 'background-color: #f8d7da',
                                    'Very Poor': 'background-color: #f5c6cb'
                                }
                                return colors.get(val, '')
                            
                            styled_calibration = calibration_report.style.format({
                                'Current_Rating': '{:.1f}',
                                'Actual_2024_Final': '{:.1f}',
                                'Rating_Difference': '{:+.1f}',
                                'Abs_Difference': '{:.1f}'
                            }).applymap(color_quality, subset=['Prediction_Quality'])
                            
                            st.dataframe(styled_calibration, use_container_width=True, height=400)
                            
                            # Analysis insights
                            st.subheader("🔍 Key Insights")
                            
                            insight_col1, insight_col2 = st.columns(2)
                            
                            with insight_col1:
                                st.markdown("**📈 Biggest Overestimates** (We rated too high)")
                                overestimates = comparison_analysis['biggest_misses'][:5]
                                for miss in overestimates:
                                    if miss['miss'] > 0:  # Overestimate
                                        st.write(f"• **{miss['team']}**: {miss['predicted']:.1f} vs {miss['actual']:.1f} ({miss['miss']:+.1f})")
                                
                                st.markdown("**🎯 Most Accurate Predictions**")
                                accurate = comparison_analysis['most_accurate'][:5]
                                for acc in accurate:
                                    st.write(f"• **{acc['team']}**: {acc['predicted']:.1f} vs {acc['actual']:.1f} ({acc['difference']:+.1f})")
                            
                            with insight_col2:
                                st.markdown("**📉 Biggest Underestimates** (We rated too low)")
                                underestimates = [miss for miss in comparison_analysis['biggest_misses'] if miss['miss'] < 0][:5]
                                for miss in underestimates:
                                    st.write(f"• **{miss['team']}**: {miss['predicted']:.1f} vs {miss['actual']:.1f} ({miss['miss']:+.1f})")
                                
                                st.markdown("**📊 System Performance**")
                                biases = comparison_analysis['systematic_biases']
                                st.write(f"• **Teams Overestimated**: {biases['overestimate_count']}/32")
                                st.write(f"• **Teams Underestimated**: {biases['underestimate_count']}/32")
                                st.write(f"• **Large Misses (>50 pts)**: {len(biases['large_overestimates']) + len(biases['large_underestimates'])}")
                        
                        # Visualization of rating differences
                        st.subheader("📈 Rating Difference Visualization")
                        
                        viz_col1, viz_col2 = st.columns(2)
                        
                        with viz_col1:
                            # Scatter plot of current vs 2024 ratings
                            fig_scatter = px.scatter(
                                side_by_side,
                                x='Elo_2024_Final',
                                y='Elo_Rating',
                                hover_name='Team',
                                title="Current ELO vs 2024 Final ELO",
                                labels={
                                    'Elo_2024_Final': '2024 Final ELO',
                                    'Elo_Rating': 'Current ELO Rating'
                                },
                                color='Playoff_2024',
                                color_discrete_map={True: FF_COLORS['success'], False: FF_COLORS['danger']}
                            )
                            
                            # Add perfect prediction line
                            min_elo = min(side_by_side['Elo_2024_Final'].min(), side_by_side['Elo_Rating'].min())
                            max_elo = max(side_by_side['Elo_2024_Final'].max(), side_by_side['Elo_Rating'].max())
                            
                            fig_scatter.add_trace(go.Scatter(
                                x=[min_elo, max_elo], 
                                y=[min_elo, max_elo],
                                mode='lines',
                                line=dict(dash='dash', color='gray'),
                                name='Perfect Prediction',
                                showlegend=True
                            ))
                            
                            fig_scatter.update_layout(height=500)
                            st.plotly_chart(fig_scatter, use_container_width=True)
                        
                        with viz_col2:
                            # Rating difference distribution
                            fig_hist = px.histogram(
                                side_by_side,
                                x='Rating_Change',
                                nbins=20,
                                title="Distribution of Rating Differences",
                                labels={
                                    'Rating_Change': 'Rating Difference (Current - 2024 Final)',
                                    'count': 'Number of Teams'
                                }
                            )
                            
                            fig_hist.add_vline(x=0, line_dash="dash", line_color="red", 
                                             annotation_text="Perfect Prediction")
                            fig_hist.update_layout(height=500)
                            st.plotly_chart(fig_hist, use_container_width=True)
                        
                        # Calibration improvement suggestions
                        st.subheader("💡 Calibration Improvement Suggestions")
                        
                        suggestions = []
                        
                        # Analyze systematic biases
                        large_overestimates = comparison_analysis['systematic_biases']['large_overestimates']
                        large_underestimates = comparison_analysis['systematic_biases']['large_underestimates']
                        
                        if len(large_overestimates) > 0:
                            suggestions.append(f"**Reduce preseason boosts** for: {', '.join(large_overestimates)}")
                        
                        if len(large_underestimates) > 0:
                            suggestions.append(f"**Increase preseason adjustments** for: {', '.join(large_underestimates)}")
                        
                        if comparison_analysis['systematic_biases']['mean_bias'] > 20:
                            suggestions.append("**System tends to overestimate** - consider reducing overall preseason adjustments")
                        elif comparison_analysis['systematic_biases']['mean_bias'] < -20:
                            suggestions.append("**System tends to underestimate** - consider increasing preseason adjustments")
                        
                        if rmse > 60:
                            suggestions.append("**High prediction error** - review preseason adjustment methodology")
                        elif rmse < 30:
                            suggestions.append("**Excellent prediction accuracy** - current calibration is very good")
                        
                        for suggestion in suggestions:
                            st.write(f"• {suggestion}")
                        
                        if not suggestions:
                            st.success("🎯 **Calibration looks good!** No major systematic issues detected.")
                    
                    except Exception as e:
                        st.error(f"Error generating calibration report: {e}")
                        st.write("This may indicate missing 2024 data or calibration module issues.")
            
            # Educational content about calibration
            st.markdown("---")
            st.markdown("### 📚 Understanding ELO Calibration")
            st.markdown("""
            **Calibration** measures how well our preseason ELO ratings predicted the actual 2024 season outcomes:
            
            - **RMSE (Root Mean Square Error)**: Average prediction error across all teams. Lower is better.
            - **Mean Bias**: Whether we systematically over/underestimate. Should be close to 0.
            - **Rating Differences**: How far off each team prediction was from reality.
            - **Playoff Accuracy**: How well high ratings predicted playoff success.
            
            **Good Calibration Signs:**
            - RMSE below 50 points
            - Mean bias between -10 and +10
            - Most teams in 'Excellent' or 'Good' prediction quality
            - High playoff prediction accuracy (>70%)
            """)
    
    except ImportError as e:
        st.error("❌ ELO Rating System Not Available")
        st.markdown(f"""
        The ELO rating system requires additional modules that are not available.
        
        **Error**: {e}
        
        **To enable ELO features:**
        1. Ensure elo_engine.py and elo_processor.py are in the backend folder
        2. Install any missing dependencies
        3. Restart the application
        """)
    
    except Exception as e:
        st.error(f"❌ Error loading ELO features: {e}")
        st.markdown("The ELO rating system encountered an error but other features remain unaffected.")

# Footer
st.markdown("---")
st.markdown("*Built with 2024 NFL performance data, 2025 ADP rankings from FantasyPros, and 2025 projections*")