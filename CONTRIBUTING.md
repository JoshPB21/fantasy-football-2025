# Contributing to Fantasy Football Draft Strategy Analyzer

## 🚀 Development Workflow

This project uses a protected development workflow to ensure the `main` branch always contains stable, working code while allowing safe experimentation and feature development.

### Branch Strategy

- **`main`** - Production-ready code, always stable and deployable
- **`develop`** - Integration branch for ongoing development
- **Feature branches** - Individual features, enhancements, and bug fixes

### Getting Started

1. **Clone and Setup**
   ```bash
   git clone https://github.com/JoshPB21/fantasy-football-2025.git
   cd fantasy-football-2025
   pip install -r requirements.txt
   ```

2. **Switch to Development Branch**
   ```bash
   git checkout develop
   git pull origin develop
   ```

3. **Test Current Setup**
   ```bash
   python demo.py
   # or
   cd backend && python -m streamlit run simple_dashboard.py
   ```

## 🔄 Making Changes

### 1. Create Feature Branch
Always create a new branch from `develop` for your changes:

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

**Branch Naming Convention:**
- `feature/description` - New features (e.g., `feature/machine-learning-predictions`)
- `enhancement/description` - Improvements to existing features (e.g., `enhancement/better-rankings-algorithm`)
- `fix/description` - Bug fixes (e.g., `fix/adp-data-loading`)
- `docs/description` - Documentation updates (e.g., `docs/api-endpoints`)

### 2. Make Your Changes
- Follow existing code style and patterns
- Add comments for complex logic
- Update documentation if needed
- Test your changes thoroughly

### 3. Test Before Committing
```bash
# Test basic functionality
python demo.py

# Test dashboard loads
cd backend
python test_dashboard_loads.py

# Test data processing
python test_complete_functionality.py
```

### 4. Commit Your Changes
```bash
git add .
git commit -m "Brief description of your changes

Detailed explanation if needed:
- What was changed
- Why it was changed
- Any breaking changes or important notes"
```

### 5. Push and Create Pull Request
```bash
git push -u origin feature/your-feature-name
```

Then create a Pull Request on GitHub from your feature branch to `develop`.

## 📋 Pull Request Guidelines

### Before Creating a PR
- [ ] Code runs without errors
- [ ] Dashboard loads successfully
- [ ] Demo script completes successfully
- [ ] New features include appropriate documentation
- [ ] Follow existing code style and patterns

### PR Description Should Include
- **What**: Brief description of changes
- **Why**: Reason for the change
- **Testing**: How you tested the changes
- **Screenshots**: If UI changes are involved

### Example PR Description
```
## Add Machine Learning Player Projections

### What Changed
- Added ML model to predict 2025 player performance
- New `ml_predictor.py` module with regression analysis
- Updated dashboard with ML prediction columns

### Why
- Provides more accurate draft recommendations
- Uses historical trends beyond simple ADP rankings

### Testing
- Tested with 2024 data, predictions align with known outcomes
- Dashboard loads successfully with new columns
- All existing functionality preserved

### Screenshots
[Include any relevant dashboard screenshots]
```

## 🏷️ Release Process

### Development to Main
1. When features in `develop` are stable and tested:
   ```bash
   git checkout main
   git pull origin main
   git merge develop
   git push origin main
   ```

2. Tag new versions:
   ```bash
   git tag -a v1.1.0 -m "Version 1.1.0: Add ML predictions and enhanced rankings"
   git push origin v1.1.0
   ```

### Version Numbering
- **Major** (v2.0.0): Breaking changes, major new features
- **Minor** (v1.1.0): New features, backward compatible
- **Patch** (v1.0.1): Bug fixes, small improvements

## 🧪 Testing Guidelines

### Required Tests Before PR
```bash
# 1. Basic functionality test
python demo.py

# 2. Dashboard test
cd backend && python test_dashboard_loads.py

# 3. Data processing test
python test_complete_functionality.py

# 4. Manual verification
cd backend && python -m streamlit run simple_dashboard.py
# Verify all sections load and display data correctly
```

### Adding New Tests
When adding new features, consider adding tests:
- Create `test_your_feature.py` in the backend directory
- Follow existing test patterns
- Test both happy path and edge cases

## 🎯 Code Style Guidelines

### Python Code Style
- Follow existing patterns in the codebase
- Use descriptive variable names
- Add docstrings for new classes and methods
- Keep functions focused and readable

### Example Good Code Style
```python
def calculate_player_value_score(vor_points, adp_position):
    """
    Calculate value score based on VOR and ADP position.
    
    Args:
        vor_points (float): Value Over Replacement points
        adp_position (float): Average Draft Position
        
    Returns:
        float: Value score (higher = better value)
    """
    if adp_position <= 0:
        return 0
    return vor_points / adp_position
```

### Data Processing
- Handle missing data gracefully
- Validate inputs before processing
- Use meaningful column names
- Document data transformations

## 🐛 Bug Reports

When reporting bugs, include:
1. **Steps to reproduce**
2. **Expected behavior**
3. **Actual behavior**
4. **Error messages** (if any)
5. **System info** (Python version, OS)

## 💡 Feature Requests

For new feature ideas:
1. **Describe the feature** and its benefits
2. **Explain the use case** - how it helps fantasy football analysis
3. **Consider implementation** - is it feasible with current data?
4. **Mock up examples** - what would the output look like?

## 📞 Getting Help

- **Questions about code**: Create an issue with "Question" label
- **Bug reports**: Create an issue with "Bug" label  
- **Feature requests**: Create an issue with "Enhancement" label
- **General discussion**: Use GitHub Discussions

## 🏆 Recognition

Contributors will be recognized in:
- Release notes for significant contributions
- README.md contributors section
- Git commit history and PR acknowledgments

Thank you for contributing to making this the best fantasy football draft analyzer! 🏈