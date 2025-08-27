# Expected Points Logic and Rationale

## Overview

The Expected Points feature in our Fantasy Football Z-Score analysis provides a statistical baseline for player performance expectations based on their Average Draft Position (ADP). This document explains the methodology, rationale, and implementation details.

## What Are Expected Points?

**Expected Points** represent the average fantasy points per game a player should be expected to score based on their draft position (ADP). This creates a benchmark for evaluating whether a player is performing above, at, or below expectations relative to where they were drafted.

## Core Methodology

### Linear Regression Model

We use a linear regression model to establish the relationship between ADP and actual performance:

```
Expected Points = (Slope × ADP) + Intercept
```

**Key Variables:**
- **Independent Variable (X)**: Average Draft Position (ADP)
- **Dependent Variable (Y)**: Average Points Per Game (2024 performance data)
- **Slope**: Rate of change in expected performance per ADP position
- **Intercept**: Baseline expected performance at ADP position 0

### Expected Relationship

The model assumes a **negative correlation** between ADP and performance:
- **Lower ADP** (earlier draft picks) = **Higher expected points**
- **Higher ADP** (later draft picks) = **Lower expected points**

This reflects the fundamental fantasy football principle that players drafted earlier are expected to perform better.

## Data Filtering Strategy

### Problem with Unfiltered Data

Initially, we included all players with ADP data in our regression model. This created unrealistic expectations because:

- **Waiver Wire Players**: Players with ADP 100+ are typically undrafted/waiver pickups
- **Irrelevant Players**: Including players with ADP 200-700 skewed the model downward
- **Sample Bias**: 80+ players had ADP > 100, heavily weighting the model toward low performers

### Solution: Fantasy-Relevant Filtering

We filter the regression data to include only **fantasy-relevant players**:

**ADP Range**: 1-72 (representing 12-team league, 6 rounds of relevant picks)

**Rationale for ADP 1-72:**
- Rounds 1-3: Elite starters and high-end players
- Rounds 4-6: Solid contributors and depth pieces  
- Beyond Round 6: Speculative/situational players with less predictable expectations

## Model Improvements

### Before Filtering (All Players)
```
RB Example - Old Model:
- Sample Size: 106 players (including ADP 100-700)
- Slope: -0.0259 (weak relationship)
- Intercept: 14.31 (low baseline)
- Saquon Barkley (ADP 3.2): 14.23 expected vs 22.21 actual (+7.98 difference)
```

### After Filtering (Fantasy-Relevant Only)
```
RB Example - New Model:
- Sample Size: 22 players (ADP 1-72 only)
- Slope: -0.1053 (4x stronger relationship)
- Intercept: 20.18 (realistic baseline)
- Saquon Barkley (ADP 3.2): 19.84 expected vs 22.21 actual (+2.37 difference)
```

## Application to Player Types

### Veterans with Performance Data

**Data Used**: 2024 actual performance (avg points per game)
**Model Application**: 
1. Calculate expected points using their 2025 ADP
2. Compare expected vs actual 2024 performance
3. Determine if they over/under-performed relative to draft expectations

**Example**: Saquon Barkley
- 2025 ADP: 3.2
- Expected Points: 19.84 pts/game
- 2024 Actual: 22.21 pts/game
- **Analysis**: Outperformed expectations by +2.37 pts/game

### Rookies without Performance Data

**Data Used**: Only 2025 ADP (no historical performance)
**Model Application**:
1. Use the same regression model built from veteran data
2. Predict expected performance based solely on ADP
3. Provides baseline expectation for rookie evaluation

**Example**: Ashton Jeanty
- 2025 ADP: 10.5
- Expected Points: 19.07 pts/game
- **Analysis**: Projected as elite RB1 based on early draft position

## Statistical Validation

### Model Quality Metrics

**Running Back Model (Fantasy-Relevant):**
- **R-value**: -0.7679 (strong negative correlation)
- **P-value**: < 0.001 (statistically significant)
- **Sample Size**: 22 players (sufficient for stable regression)

**Quarterback Model (Fantasy-Relevant):**
- Similar filtering applied (ADP 1-72)
- Position-specific expectations account for QB scoring differences

### Expected Performance Ranges

**Elite RBs (ADP 1-6):**
- Expected: 19.6-20.0 pts/game
- Reflects RB1 tier expectations

**RB1s (ADP 7-18):**
- Expected: 18.4-19.5 pts/game  
- Solid weekly starters

**RB2s (ADP 19-36):**
- Expected: 17.0-18.3 pts/game
- Flex-worthy contributors

## Practical Applications

### 1. Draft Value Assessment
- Identify players performing above/below draft expectations
- Find value picks and potential busts

### 2. Trade Evaluation
- Compare expected points to assess fair trade value
- Account for draft capital invested in players

### 3. Waiver Wire Priority
- Rookies with low ADP but high expected points = potential breakouts
- Veterans exceeding expectations = consistent performers

### 4. League Analysis
- Understand if your league drafts efficiently
- Identify market inefficiencies in player valuation

## Limitations and Considerations

### Model Limitations

1. **Historical Performance**: Based on one season (2024) of data
2. **Injury Impact**: Doesn't account for injury-shortened seasons
3. **Situation Changes**: Team changes, role changes not reflected in ADP
4. **Sample Size**: Limited to players with both ADP and performance data

### Usage Guidelines

1. **Use as Baseline**: Expected points are a starting point, not definitive predictions
2. **Consider Context**: Account for team changes, injuries, role modifications
3. **Combine with Other Metrics**: Use alongside Z-Scores, consistency metrics, etc.
4. **Position Differences**: Different positions have different scoring patterns

## Technical Implementation

### Code Location
- **File**: `data_processor.py`
- **Method**: `get_position_zscore_analysis()`
- **Lines**: 482-495 (regression model creation)

### Key Implementation Details

```python
# Filter to fantasy-relevant ADP range
fantasy_relevant = veteran_adp_data[veteran_adp_data['adp'] <= 72].copy()

# Create regression model
slope, intercept, r_value, p_value, std_err = linregress(
    fantasy_relevant['adp'], 
    fantasy_relevant['avg_points']
)

# Calculate expected points
expected_points = slope * adp_rank + intercept
expected_points = max(expected_points, 0)  # No negative values
```

### Error Handling

- **Minimum Sample Size**: Requires ≥5 fantasy-relevant players for stable regression
- **Fallback**: Uses all available data if insufficient fantasy-relevant players
- **Boundary Conditions**: Prevents negative expected points

## Future Enhancements

### Potential Improvements

1. **Multi-Year Data**: Incorporate multiple seasons for more stable baselines
2. **Position-Specific Ranges**: Different ADP cutoffs by position (QB vs RB vs WR vs TE)
3. **Situation Adjustments**: Account for team changes, coaching changes, etc.
4. **Advanced Modeling**: Consider non-linear relationships, interaction effects

### Data Quality Improvements

1. **ADP Source Validation**: Cross-reference multiple ADP sources
2. **Performance Adjustments**: Account for games played, injury impact
3. **Scoring Format**: Separate models for PPR vs Standard vs Half-PPR

## Conclusion

The Expected Points feature provides a data-driven baseline for evaluating fantasy football player performance relative to draft expectations. By filtering to fantasy-relevant players and using linear regression, we create realistic expectations that help identify value, assess performance, and make informed decisions.

The model's strength lies in its simplicity and interpretability, while acknowledging that fantasy football performance involves many variables beyond draft position. Used properly as one component of a comprehensive analysis framework, Expected Points enhance decision-making and provide valuable context for player evaluation.