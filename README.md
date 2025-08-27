# 🏈 Fantasy Football Draft Strategy Analyzer

A comprehensive system for analyzing fantasy football draft strategies using 2024 player performance data and 2025 ADP rankings with rookie (R) and handcuff (H) designations.

## 🎯 Key Features

### **Core Analytics**
- **Value-Based Drafting Analysis** - VOR (Value Over Replacement) calculations
- **Overall Player Rankings** - Unified rankings with veterans, rookies, and handcuffs
- **Draft Simulation Engine** - Test 4 different draft strategies
- **Player Performance Analytics** - 30+ point games, ceiling/floor analysis
- **ADP vs Performance Analysis** - Identify steals and busts from 2024

### **Special Designations**
- **(R) Rookie Players** - 2025 NFL rookies with draft capital
- **(H) Handcuff RBs** - Backup running backs with standalone value
- **(R)(H) Dual Designation** - Players with both rookie and handcuff status

### **Interactive Dashboards**
- **Streamlit Dashboard** - Primary interactive interface with charts
- **Flask Web API** - Alternative web interface
- **Command Line Demo** - Quick terminal-based analysis

## 🚀 Quick Start

### **Method 1: Interactive Dashboard (Recommended)**
```bash
# Clone the repository
git clone https://github.com/JoshPB21/fantasy-football-2025.git
cd fantasy-football-2025

# Install required packages
pip install -r requirements.txt

# Launch the dashboard
cd backend
python -m streamlit run simple_dashboard.py
```
Your browser will open to `http://localhost:8501` with the full interactive dashboard.

### **Method 2: Quick Demo**
```bash
# Run comprehensive demo
python demo.py
```
This shows all key insights directly in your terminal.

### **Method 3: Flask Web App**
```bash
# Launch Flask app
cd backend
python app.py
```
Then open `http://localhost:5000` in your browser.

## 🔧 Development Setup

This project uses a protected development workflow. See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed development guidelines.

### Quick Development Start
```bash
# Clone and setup
git clone https://github.com/JoshPB21/fantasy-football-2025.git
cd fantasy-football-2025
pip install -r requirements.txt

# Switch to development branch
git checkout develop
python demo.py  # Test everything works
```

### Creating New Features
```bash
# Create feature branch from develop
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name

# Make changes, test, commit
python demo.py  # Always test before committing
git add .
git commit -m "Add your feature description"
git push -u origin feature/your-feature-name
```

Then create a Pull Request from your feature branch to `develop`.

## 📊 Data Sources

### **Required Files** (All Located in Project Root)
1. **`2024 FINAL PPR - QB Final .5 PPR (2024).csv`** - QB performance data
2. **`2024 FINAL PPR - RB Final PPR (2024).csv`** - RB performance data  
3. **`2024 FINAL PPR - WR Final PPR (2024).csv`** - WR performance data
4. **`2024 FINAL PPR - TE Final PPR (2024).csv`** - TE performance data
5. **`FantasyPros_2025_Overall_ADP_Rankings.csv`** - 2025 ADP rankings
6. **`FantasyPros_2025_Rookies_ALL_Rankings.csv`** - Rookie rankings
7. **`FantasyPros_Fantasy_Football_RB_Handcuffs.csv`** - Handcuff data

### **Data Processing**
- **Players Loaded**: 647 with 2024 performance data
- **ADP Rankings**: 840 skill position players (K/DST excluded)
- **Rookies**: 114 rookie players with (R) designation
- **Handcuffs**: 34 RB handcuffs with (H) designation

## 🎮 How to Use

### **1. Overall Rankings (Primary Feature)**
- Select "Overall Rankings" from the sidebar
- Choose position filter (All, QB, RB, WR, TE)
- Set number of players to display (default: 50)
- Click "Generate Rankings"

**Features:**
- **Color-coded players** by type (Veterans, Rookies, Handcuffs)
- **Smart ranking algorithm** balances proven performance vs rookie potential
- **Comprehensive stats**: Total points, games played, avg/game, 30+ games
- **N/A handling** for rookies without 2024 performance data

### **2. Value Picks by Round**
- Filter by draft round and league size
- Identify best value picks based on VOR/ADP ratio
- Shows player designations (R) and (H)

### **3. Player Analysis**
- Search for any specific player
- Get detailed 2024 performance metrics
- See ceiling/floor analysis and value scores

### **4. Draft Strategy Simulation**
- Test 4 different draft approaches:
  - **Value Based**: Pure VOR/ADP optimization
  - **Position Based**: Structured positional requirements
  - **ADP Based**: Follow consensus rankings  
  - **Robust RB**: RB-heavy early strategy
- Compare total projected points and roster construction

### **5. ADP vs Performance Analysis**
- Identify 2024 steals (outperformed ADP)
- Find 2024 busts (underperformed ADP)
- Learn from historical ADP mistakes

## 📈 Understanding the Rankings

### **Ranking Algorithm**
- **Veterans**: Ranked by 2024 total fantasy points
- **Rookies**: Ranked by 2025 ADP (scaled to appropriate level)
- **Balance**: Elite veterans rank first, followed by high-value rookies

### **Sample Top 10 Rankings**
```
1. Lamar Jackson     QB  434.40 pts (Elite veteran)
2. Ja'Marr Chase     WR  403.00 pts (Elite veteran)  
3. Josh Allen        QB  385.10 pts (Elite veteran)
...
55. Ashton Jeanty (R) RB  N/A pts, ADP 10.5 (Top rookie)
```

### **Color Coding**
- 🟦 **Light Blue**: Rookies (R)
- 🟧 **Light Orange**: Handcuffs (H)  
- 🟪 **Purple**: Rookie Handcuffs (R)(H)
- 🟩 **Light Green**: Veterans with 3+ games of 30+ points
- ⚪ **White**: Standard veterans

## 🎯 Strategic Insights

### **Draft Strategy Recommendations**
1. **Early Rounds (1-4)**: Target elite veterans with proven performance
2. **Middle Rounds (5-8)**: Consider high-ADP rookies and proven handcuffs
3. **Late Rounds (9+)**: Focus on handcuffs of your starters and lottery rookies

### **Key Metrics to Track**
- **30+ Point Games**: Identifies ceiling/boom potential
- **Value Score (VOR/ADP)**: Best bang for your draft capital
- **Rookie ADP**: Early capital indicates NFL teams' confidence
- **Handcuff Performance**: 2024 data shows standalone value

### **2025 Draft Targets**
- **Elite Value**: Ja'Marr Chase (ADP 1.0, 403 pts) 
- **Top Rookie**: Ashton Jeanty (R) (ADP 10.5, high NFL draft capital)
- **Proven Handcuff**: David Montgomery (H) (221.7 pts in 2024)
- **Ceiling Play**: Saquon Barkley (5 games with 30+ points)

## 🔧 Technical Details

### **Project Structure**
```
Fantasy Football 2025/
├── backend/
│   ├── data_processor.py      # Core data processing engine
│   ├── draft_analyzer.py      # Draft strategy analysis
│   ├── app.py                 # Flask web API
│   └── simple_dashboard.py    # Streamlit dashboard
├── [Data Files]               # CSV files with performance/ADP data
├── demo.py                    # Comprehensive demo script
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

### **Dependencies**
- **pandas** - Data manipulation and analysis
- **numpy** - Numerical computations
- **streamlit** - Interactive dashboard framework
- **plotly** - Interactive visualizations
- **flask** - Web API framework
- **flask-cors** - Cross-origin resource sharing

### **Data Processing Pipeline**
1. **Load Performance Data** - Process 2024 weekly fantasy points
2. **Load ADP Data** - Import 2025 consensus rankings (skill positions only)
3. **Load Special Designations** - Apply rookie (R) and handcuff (H) labels
4. **Merge Datasets** - Combine all data sources with smart matching
5. **Calculate Metrics** - VOR, value scores, 30+ games, rankings
6. **Generate Rankings** - Balanced algorithm for veterans vs rookies

## 🆘 Troubleshooting

### **Common Issues**

**"Module not found" errors:**
```bash
pip install streamlit plotly pandas numpy flask flask-cors
```

**Dashboard won't open:**
- Check terminal output for the correct URL (usually `localhost:8501`)
- Try a different browser or incognito mode

**Data not loading:**
- Ensure all CSV files are in the project root directory
- Check file names match exactly (case-sensitive)

**Rankings look wrong:**
- Verify you're using the latest version with K/DST filtering
- Rookies should rank appropriately below elite veterans

### **Getting Help**
- Run `python demo.py` for a quick diagnostic
- Check the terminal output for specific error messages
- Ensure you're in the correct directory before running commands

## 🏆 Success Metrics

Your analyzer provides several competitive advantages:
- **Data-Driven Decisions** - Objective value calculations vs subjective rankings
- **Historical Context** - Learn from 2024 performance patterns
- **Special Situations** - Rookie identification and handcuff strategy
- **Multiple Perspectives** - Different draft strategies and their outcomes
- **Visual Analysis** - Charts and color coding for quick insights

## 🎉 Ready to Dominate Your 2025 Draft!

With comprehensive data on 932 players, smart rookie/handcuff designations, and proven analytical methods, you're equipped to make elite draft decisions. Good luck bringing home the championship! 🏆

---
*Built with 2024 NFL performance data and 2025 ADP rankings from FantasyPros*