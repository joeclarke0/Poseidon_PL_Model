# 🏆 Premier League Prediction Model

A sophisticated, automated Premier League prediction system that generates weekly match forecasts with confidence scores and competition-ready reports.

## 🎯 Overview

This system provides:
- **Weekly match predictions** for all 38 Premier League game weeks
- **Confidence scores** for each prediction
- **Expected scores** for all matches
- **Competition-ready reports** with professional formatting
- **Automated workflow** that runs every Monday at 9:00 AM

## 🚀 Features

### 📊 Prediction Engine
- Dynamic fixture handling with real-time updates
- Team strength analysis and form tracking
- Confidence scoring for each prediction
- Expected score generation for all matches

### 🤖 Automation
- **Weekly automated workflow** - Runs every Monday at 9:00 AM
- **Dynamic game week detection** - Automatically determines next game week
- **Real-time data collection** - Fetches latest fixtures and team data
- **Learning model** - Improves predictions as season progresses

### 📁 Organized Output
- **Game week directories** - Each week's predictions in separate folders
- **Formatted reports** - Competition-ready with professional styling
- **Quick reference sheets** - Easy-to-read prediction summaries
- **Raw data files** - CSV exports for further analysis

## 📈 Expected Performance

- **Early Season (Weeks 1-4):** 40-50% accuracy (educated predictions)
- **Mid Season (Weeks 5-15):** 50-60% accuracy (improving with data)
- **Late Season (Weeks 16-38):** 60-70% accuracy (reliable forecasts)

## 🏗️ Architecture

```
src/
├── data_collection/     # Fixture and team data fetching
├── feature_engineering/ # Predictive feature creation
├── models/             # Machine learning models
├── training/           # Model training pipeline
├── prediction/         # Prediction generation
└── utils/             # Configuration and utilities

results/
├── gameweek_1/        # Week 1 predictions
├── gameweek_2/        # Week 2 predictions
└── ...                # All 38 game weeks
```

## 🛠️ Technology Stack

- **Python 3.8+** - Core programming language
- **Pandas & NumPy** - Data manipulation and analysis
- **Scikit-learn** - Machine learning framework
- **XGBoost & LightGBM** - Ensemble prediction models
- **Requests & BeautifulSoup** - Web scraping and API integration
- **Schedule** - Automated workflow management

## 📋 Requirements

```bash
pip install -r requirements.txt
```

## 🚀 Quick Start

### Manual Prediction Generation
```bash
python scripts/automated_workflow.py --workflow monday
```

### View Latest Predictions
```bash
ls results/gameweek_1/
cat results/gameweek_1/WEEKLY_REPORT_GAMEWEEK1.txt
```

### Check System Status
```bash
python scripts/check_service_status.sh
```

## 📅 Weekly Schedule

- **Every Monday at 9:00 AM** - Automated workflow runs
- **Dynamic fixture updates** - Checks for schedule changes
- **Fresh predictions** - Generates forecasts for next game week
- **Formatted reports** - Creates competition-ready outputs

## 📊 Sample Output

```
================================================================================
🏆 PREMIER LEAGUE 2025/2026 - GAME WEEK 1 REPORT
================================================================================

📅 Friday, August 15, 2025 at 20:00
📺 Sky Sports
🏟️  Liverpool vs AFC Bournemouth
🎯 Prediction: Home Win
⚽ Score: 3-1
📊 Confidence: 75.0%
```

## 🎯 Competition Ready

Each game week includes:
- ✅ **10 match predictions** with confidence scores
- ✅ **Expected scores** for all matches
- ✅ **TV channel information**
- ✅ **Professional formatting**
- ✅ **Quick reference sheets**

## 🔧 Configuration

- **Team strengths** - Configurable in `config/team_strengths.yaml`
- **Prediction parameters** - Adjustable confidence thresholds
- **Automation settings** - Customizable workflow timing
- **Output formatting** - Professional report styling

## 📈 Learning & Improvement

The system continuously improves through:
- **Weekly data collection** - New match results and team performance
- **Model retraining** - Updates prediction algorithms with fresh data
- **Performance tracking** - Monitors accuracy and adjusts accordingly
- **Dynamic adaptation** - Responds to changing team dynamics

## 🏆 Ready for 2025/26 Season

This system is fully operational and ready to handle all 38 game weeks of the 2025/26 Premier League season, providing professional-grade predictions for competition use.

---

**Built for accuracy, designed for competition, automated for convenience.** ⚽🏆 