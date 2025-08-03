# 🏆 Premier League Prediction - Weekly Guide

## Quick Start (5 minutes)

### Option 1: Automated (Recommended)
Set up once and forget about it - runs automatically every Monday:

```bash
# Set up automatic Monday runs
./scripts/create_launchdaemon.sh

# Check if it's working
launchctl list | grep premierleague
```

### Option 2: Manual Run
Run manually each Monday:

```bash
# Run the complete Monday workflow
./scripts/monday_workflow.sh
```

---

## 📅 Weekly Schedule

| Day | What Happens | Files Created |
|-----|-------------|---------------|
| **Monday** | Full workflow runs | `results/gameweek_X/predictions_*.csv`<br>`results/gameweek_X/weekly_report_*.txt`<br>`results/gameweek_X/quick_reference_*.txt` |
| **Thursday** | Quick predictions | Updated prediction files |
| **Daily** | Status check | Log files in `logs/` |

---

## 🚀 One-Time Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Automation (Choose One)

**Option A: LaunchDaemon (Best for sleep handling)**
```bash
./scripts/create_launchdaemon.sh
```

**Option B: Cron Job (Alternative)**
```bash
./scripts/setup_cron_automation.sh
```

### 3. Test the System
```bash
# Test the complete workflow
./scripts/monday_workflow.sh
```

---

## 📋 Weekly Tasks

### Monday Morning (Automated)
The system automatically:
1. ✅ Collects latest Premier League data
2. ✅ Trains prediction models
3. ✅ Generates weekly predictions
4. ✅ Formats results for easy reading
5. ✅ Cleans up old files

### Check Results
```bash
# View latest predictions by gameweek
ls -la results/gameweek_*/

# Read the formatted report for specific gameweek
cat results/gameweek_1/weekly_report_*.txt

# Check quick reference for specific gameweek
cat results/gameweek_1/quick_reference_*.txt

# Find the latest gameweek with predictions
ls -la results/gameweek_*/*.csv | tail -1
```

---

## 🔧 Troubleshooting

### Check if Automation is Running
```bash
# For LaunchDaemon
launchctl list | grep premierleague

# For Cron
crontab -l
```

### Manual Run if Needed
```bash
# Run complete workflow
./scripts/monday_workflow.sh

# Run just predictions
python3 scripts/automated_workflow.py --workflow predictions

# Format existing predictions
python3 format_predictions.py
```

### View Logs
```bash
# Check recent logs
ls -la logs/

# View latest log
tail -f logs/monday_workflow_*.log
```

---

## 📁 File Locations

| File Type | Location | Description |
|-----------|----------|-------------|
| **Predictions** | `results/gameweek_X/predictions_*.csv` | Raw prediction data |
| **Formatted Report** | `results/gameweek_X/weekly_report_*.txt` | Easy-to-read report |
| **Quick Reference** | `results/gameweek_X/quick_reference_*.txt` | One-line per match |
| **Logs** | `logs/monday_workflow_*.log` | Execution logs |
| **Models** | `data/models/` | Trained prediction models |

---

## 🎯 Competition Ready

Your predictions are automatically formatted for:
- ✅ **Competition Display**: Clean, readable format
- ✅ **Quick Reference**: One-line per match summary
- ✅ **PowerPicks**: Highlighted recommendations
- ✅ **Score Predictions**: Home/Away scores
- ✅ **Confidence Levels**: High/Medium/Low confidence

---

## 📞 Support

If something goes wrong:

1. **Check logs**: `tail -f logs/monday_workflow_*.log`
2. **Manual run**: `./scripts/monday_workflow.sh`
3. **Restart automation**: 
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.premierleague.predictions.plist
   launchctl load ~/Library/LaunchAgents/com.premierleague.predictions.plist
   ```

---

## 🏆 Success Checklist

- [ ] Dependencies installed
- [ ] Automation set up
- [ ] Test run completed
- [ ] Results generated
- [ ] Files formatted correctly
- [ ] Ready for competition!

**Your Premier League predictions will now run automatically every Monday! 🎉** 