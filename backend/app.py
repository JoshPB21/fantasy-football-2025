from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import json
from draft_analyzer import DraftAnalyzer

app = Flask(__name__)
CORS(app)

# Initialize the draft analyzer
analyzer = DraftAnalyzer()
analyzer.load_data()

@app.route('/')
def home():
    """Serve the main dashboard"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/value-picks')
def get_value_picks():
    """Get value picks for a specific round"""
    round_num = request.args.get('round', 1, type=int)
    league_size = request.args.get('league_size', 12, type=int)
    position = request.args.get('position', None)
    
    picks = analyzer.get_value_picks(round_num, league_size, position)
    return jsonify(picks)

@app.route('/api/player/<player_name>')
def get_player_analysis(player_name):
    """Get detailed analysis for a specific player"""
    analysis = analyzer.get_player_analysis(player_name)
    if analysis:
        return jsonify(analysis)
    else:
        return jsonify({'error': 'Player not found'}), 404

@app.route('/api/adp-comparison')
def get_adp_comparison():
    """Compare ADP vs performance"""
    position = request.args.get('position', None)
    comparison = analyzer.compare_adp_vs_performance(position)
    return jsonify(comparison)

@app.route('/api/tiers/<position>')
def get_positional_tiers(position):
    """Get positional tiers"""
    tier_size = request.args.get('tier_size', 12, type=int)
    tiers = analyzer.get_positional_tiers(position.upper(), tier_size)
    return jsonify(tiers)

@app.route('/api/simulate-draft')
def simulate_draft():
    """Simulate different draft strategies"""
    strategy = request.args.get('strategy', 'value_based')
    league_size = request.args.get('league_size', 12, type=int)
    num_rounds = request.args.get('num_rounds', 16, type=int)
    
    result = analyzer.simulate_draft_strategy(strategy, league_size, num_rounds)
    if result:
        return jsonify(result)
    else:
        return jsonify({'error': 'Invalid strategy'}), 400

@app.route('/api/strategies')
def get_available_strategies():
    """Get list of available draft strategies"""
    strategies = ['value_based', 'position_based', 'adp_based', 'robust_rb']
    return jsonify(strategies)

@app.route('/api/positions')
def get_positions():
    """Get list of available positions"""
    positions = ['QB', 'RB', 'WR', 'TE']
    return jsonify(positions)

# HTML Template for the dashboard
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fantasy Football Draft Analyzer</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1, h2 {
            color: #333;
        }
        .section {
            margin: 30px 0;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
        .controls {
            margin: 10px 0;
        }
        select, input, button {
            margin: 5px;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        button {
            background-color: #007bff;
            color: white;
            cursor: pointer;
        }
        button:hover {
            background-color: #0056b3;
        }
        .results {
            margin-top: 20px;
        }
        .player-card {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            padding: 10px;
            margin: 5px 0;
        }
        .value-high { border-left: 4px solid #28a745; }
        .value-medium { border-left: 4px solid #ffc107; }
        .value-low { border-left: 4px solid #dc3545; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #f2f2f2;
        }
        .loading {
            text-align: center;
            color: #666;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏈 Fantasy Football Draft Analyzer</h1>
        
        <div class="section">
            <h2>Value Picks by Round</h2>
            <div class="controls">
                <label>Round: <input type="number" id="roundInput" value="1" min="1" max="16"></label>
                <label>League Size: <input type="number" id="leagueSizeInput" value="12" min="8" max="16"></label>
                <label>Position: 
                    <select id="positionFilter">
                        <option value="">All Positions</option>
                        <option value="QB">QB</option>
                        <option value="RB">RB</option>
                        <option value="WR">WR</option>
                        <option value="TE">TE</option>
                    </select>
                </label>
                <button onclick="loadValuePicks()">Get Value Picks</button>
            </div>
            <div id="valuePicks" class="results">
                <div class="loading">Click "Get Value Picks" to load data...</div>
            </div>
        </div>

        <div class="section">
            <h2>Player Analysis</h2>
            <div class="controls">
                <label>Player Name: <input type="text" id="playerNameInput" placeholder="e.g., Ja'Marr Chase"></label>
                <button onclick="loadPlayerAnalysis()">Analyze Player</button>
            </div>
            <div id="playerAnalysis" class="results">
                <div class="loading">Enter a player name and click "Analyze Player"...</div>
            </div>
        </div>

        <div class="section">
            <h2>Draft Strategy Simulation</h2>
            <div class="controls">
                <label>Strategy: 
                    <select id="strategySelect">
                        <option value="value_based">Value Based (VOR/ADP)</option>
                        <option value="position_based">Position Based</option>
                        <option value="adp_based">ADP Based</option>
                        <option value="robust_rb">Robust RB</option>
                    </select>
                </label>
                <button onclick="simulateDraft()">Simulate Draft</button>
            </div>
            <div id="draftSimulation" class="results">
                <div class="loading">Select a strategy and click "Simulate Draft"...</div>
            </div>
        </div>

        <div class="section">
            <h2>ADP vs Performance Analysis</h2>
            <div class="controls">
                <label>Position: 
                    <select id="adpPositionFilter">
                        <option value="">All Positions</option>
                        <option value="QB">QB</option>
                        <option value="RB">RB</option>
                        <option value="WR">WR</option>
                        <option value="TE">TE</option>
                    </select>
                </label>
                <button onclick="loadADPComparison()">Analyze ADP vs Performance</button>
            </div>
            <div id="adpComparison" class="results">
                <div class="loading">Click "Analyze ADP vs Performance" to load data...</div>
            </div>
        </div>
    </div>

    <script>
        async function loadValuePicks() {
            const round = document.getElementById('roundInput').value;
            const leagueSize = document.getElementById('leagueSizeInput').value;
            const position = document.getElementById('positionFilter').value;
            
            document.getElementById('valuePicks').innerHTML = '<div class="loading">Loading...</div>';
            
            try {
                const params = new URLSearchParams({
                    round: round,
                    league_size: leagueSize
                });
                if (position) params.append('position', position);
                
                const response = await fetch(`/api/value-picks?${params}`);
                const data = await response.json();
                
                let html = '<h3>Top Value Picks</h3>';
                data.forEach((player, index) => {
                    const valueClass = player.adp_value > 10 ? 'value-high' : 
                                     player.adp_value > 5 ? 'value-medium' : 'value-low';
                    html += `
                        <div class="player-card ${valueClass}">
                            <strong>${player.Player}</strong> (${player.position}) - 
                            ADP: ${player.adp}, 
                            Points: ${player.total_points?.toFixed(1) || 'N/A'}, 
                            Value: ${player.adp_value?.toFixed(2) || 'N/A'}
                        </div>
                    `;
                });
                
                document.getElementById('valuePicks').innerHTML = html;
            } catch (error) {
                document.getElementById('valuePicks').innerHTML = '<div class="error">Error loading data</div>';
            }
        }

        async function loadPlayerAnalysis() {
            const playerName = document.getElementById('playerNameInput').value;
            if (!playerName) return;
            
            document.getElementById('playerAnalysis').innerHTML = '<div class="loading">Loading...</div>';
            
            try {
                const response = await fetch(`/api/player/${encodeURIComponent(playerName)}`);
                const data = await response.json();
                
                if (data.error) {
                    document.getElementById('playerAnalysis').innerHTML = '<div class="error">Player not found</div>';
                    return;
                }
                
                const html = `
                    <h3>${data.name}</h3>
                    <table>
                        <tr><td><strong>Position</strong></td><td>${data.position}</td></tr>
                        <tr><td><strong>Team</strong></td><td>${data.team}</td></tr>
                        <tr><td><strong>2025 ADP</strong></td><td>${data.adp}</td></tr>
                        <tr><td><strong>2024 Total Points</strong></td><td>${data.total_points_2024?.toFixed(1) || 'N/A'}</td></tr>
                        <tr><td><strong>2024 Avg Points</strong></td><td>${data.avg_points_2024?.toFixed(1) || 'N/A'}</td></tr>
                        <tr><td><strong>Games Played</strong></td><td>${data.games_played || 'N/A'}</td></tr>
                        <tr><td><strong>Ceiling (Best Game)</strong></td><td>${data.ceiling?.toFixed(1) || 'N/A'}</td></tr>
                        <tr><td><strong>Floor (Worst Game)</strong></td><td>${data.floor?.toFixed(1) || 'N/A'}</td></tr>
                        <tr><td><strong>Value Over Replacement</strong></td><td>${data.vor?.toFixed(1) || 'N/A'}</td></tr>
                        <tr><td><strong>ADP Value Score</strong></td><td>${data.adp_value?.toFixed(2) || 'N/A'}</td></tr>
                    </table>
                `;
                
                document.getElementById('playerAnalysis').innerHTML = html;
            } catch (error) {
                document.getElementById('playerAnalysis').innerHTML = '<div class="error">Error loading player data</div>';
            }
        }

        async function simulateDraft() {
            const strategy = document.getElementById('strategySelect').value;
            
            document.getElementById('draftSimulation').innerHTML = '<div class="loading">Simulating draft...</div>';
            
            try {
                const response = await fetch(`/api/simulate-draft?strategy=${strategy}`);
                const data = await response.json();
                
                let html = `
                    <h3>${data.strategy}</h3>
                    <p><strong>Total Projected Points:</strong> ${data.total_points?.toFixed(1)}</p>
                    <p><strong>Position Breakdown:</strong> ${JSON.stringify(data.position_counts)}</p>
                    <h4>Draft Order:</h4>
                    <table>
                        <tr><th>Round</th><th>Player</th><th>Position</th><th>ADP</th><th>Points</th><th>Value</th></tr>
                `;
                
                data.team.forEach(pick => {
                    html += `
                        <tr>
                            <td>${pick.round}</td>
                            <td>${pick.player}</td>
                            <td>${pick.position}</td>
                            <td>${pick.adp?.toFixed(1) || 'N/A'}</td>
                            <td>${pick.total_points?.toFixed(1) || 'N/A'}</td>
                            <td>${pick.adp_value?.toFixed(2) || 'N/A'}</td>
                        </tr>
                    `;
                });
                
                html += '</table>';
                document.getElementById('draftSimulation').innerHTML = html;
            } catch (error) {
                document.getElementById('draftSimulation').innerHTML = '<div class="error">Error simulating draft</div>';
            }
        }

        async function loadADPComparison() {
            const position = document.getElementById('adpPositionFilter').value;
            
            document.getElementById('adpComparison').innerHTML = '<div class="loading">Loading...</div>';
            
            try {
                const params = position ? `?position=${position}` : '';
                const response = await fetch(`/api/adp-comparison${params}`);
                const data = await response.json();
                
                let html = `
                    <div style="display: flex; gap: 20px;">
                        <div style="flex: 1;">
                            <h3>Top Steals (Outperformed ADP)</h3>
                            <table>
                                <tr><th>Player</th><th>Position</th><th>ADP</th><th>Points</th><th>Rank Diff</th></tr>
                `;
                
                data.steals.slice(0, 10).forEach(player => {
                    html += `
                        <tr>
                            <td>${player.Player}</td>
                            <td>${player.position}</td>
                            <td>${player.adp?.toFixed(1)}</td>
                            <td>${player.total_points?.toFixed(1)}</td>
                            <td style="color: green;">${player.rank_difference?.toFixed(0)}</td>
                        </tr>
                    `;
                });
                
                html += `
                            </table>
                        </div>
                        <div style="flex: 1;">
                            <h3>Top Busts (Underperformed ADP)</h3>
                            <table>
                                <tr><th>Player</th><th>Position</th><th>ADP</th><th>Points</th><th>Rank Diff</th></tr>
                `;
                
                data.busts.slice(0, 10).forEach(player => {
                    html += `
                        <tr>
                            <td>${player.Player}</td>
                            <td>${player.position}</td>
                            <td>${player.adp?.toFixed(1)}</td>
                            <td>${player.total_points?.toFixed(1)}</td>
                            <td style="color: red;">+${player.rank_difference?.toFixed(0)}</td>
                        </tr>
                    `;
                });
                
                html += `
                            </table>
                        </div>
                    </div>
                `;
                
                document.getElementById('adpComparison').innerHTML = html;
            } catch (error) {
                document.getElementById('adpComparison').innerHTML = '<div class="error">Error loading comparison data</div>';
            }
        }
        
        // Load initial data
        window.onload = function() {
            loadValuePicks();
        };
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print("Starting Fantasy Football Draft Analyzer...")
    print("Dashboard available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)