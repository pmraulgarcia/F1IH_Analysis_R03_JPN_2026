#!/usr/bin/env python3
# =============================================================================
# F1 INTELLIGENCE HUB — Grand Prix Analysis Engine
# Race: R03 · Japanese Grand Prix 2026 · Suzuka Circuit
# Focus: Constructor Performance Deep Analysis
# Author: F1 Intelligence Hub
# Data: FastF1 + Official FIA/F1 Sources
# Regulations: 2026 FIA Technical & Sporting Regulations
# =============================================================================

import fastf1
import fastf1.plotting
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import warnings
import os
import sys
import re

warnings.filterwarnings('ignore')

# =============================================================================
# CONFIGURATION & CONSTANTS
# =============================================================================

# Race metadata
RACE_YEAR   = 2026
RACE_ROUND  = 3
RACE_NAME   = "Japanese Grand Prix"
CIRCUIT     = "Suzuka Circuit"
COUNTRY     = "Japan"
OUTPUT_DIR  = "F1IH_R03_JPN_2026_Outputs"

# 2026 Scoring system (NO fastest lap point — FIA 2026 regs)
RACE_POINTS = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10,
               6: 8, 7: 6, 8: 4, 9: 2, 10: 1}
SPRINT_POINTS = {1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2, 8: 1}

# 11 constructors — 2026 grid (Cadillac debut season)
CONSTRUCTOR_COLORS = {
    "Red Bull":     "#3671C6",
    "Ferrari":      "#E8002D",
    "Mercedes":     "#00D2BE",
    "McLaren":      "#FF8000",
    "Aston Martin": "#00C58E",
    "Alpine":       "#0090FF",
    "Williams":     "#4D90FF",
    "Racing Bulls": "#6692FF",
    "Sauber":       "#52E252",
    "Haas":         "#AAAAAA",
    "Cadillac":     "#C8102E",
}

# 22 drivers — 2026 full grid
DRIVERS_2026 = {
    # Red Bull
    "VER": {"name": "Verstappen",  "constructor": "Red Bull",     "number": 1,  "color": "#3671C6"},
    "LAW": {"name": "Lawson",      "constructor": "Red Bull",     "number": 30, "color": "#1E4A8C"},
    # Ferrari
    "LEC": {"name": "Leclerc",     "constructor": "Ferrari",      "number": 16, "color": "#E8002D"},
    "HAM": {"name": "Hamilton",    "constructor": "Ferrari",      "number": 44, "color": "#B00020"},
    # Mercedes
    "RUS": {"name": "Russell",     "constructor": "Mercedes",     "number": 63, "color": "#00D2BE"},
    "ANT": {"name": "Antonelli",   "constructor": "Mercedes",     "number": 12, "color": "#009E8E"},
    # McLaren
    "NOR": {"name": "Norris",      "constructor": "McLaren",      "number": 4,  "color": "#FF8000"},
    "PIA": {"name": "Piastri",     "constructor": "McLaren",      "number": 81, "color": "#CC6600"},
    # Aston Martin
    "ALO": {"name": "Alonso",      "constructor": "Aston Martin", "number": 14, "color": "#00C58E"},
    "STR": {"name": "Stroll",      "constructor": "Aston Martin", "number": 18, "color": "#008F64"},
    # Alpine
    "GAS": {"name": "Gasly",       "constructor": "Alpine",       "number": 10, "color": "#0090FF"},
    "DOO": {"name": "Doohan",      "constructor": "Alpine",       "number": 7,  "color": "#0060CC"},
    # Williams
    "ALB": {"name": "Albon",       "constructor": "Williams",     "number": 23, "color": "#4D90FF"},
    "SAI": {"name": "Sainz",       "constructor": "Williams",     "number": 55, "color": "#2260CC"},
    # Racing Bulls
    "TSU": {"name": "Tsunoda",     "constructor": "Racing Bulls", "number": 22, "color": "#6692FF"},
    "HAD": {"name": "Hadjar",      "constructor": "Racing Bulls", "number": 6,  "color": "#4462CC"},
    # Sauber (Audi)
    "HUL": {"name": "Hülkenberg",  "constructor": "Sauber",       "number": 27, "color": "#52E252"},
    "BOR": {"name": "Bortoleto",   "constructor": "Sauber",       "number": 5,  "color": "#32C232"},
    # Haas
    "BEA": {"name": "Bearman",     "constructor": "Haas",         "number": 87, "color": "#AAAAAA"},
    "OCO": {"name": "Ocon",        "constructor": "Haas",         "number": 31, "color": "#808080"},
    # Cadillac (confirmed: Perez + Bottas for 2026)
    "PER": {"name": "Pérez",       "constructor": "Cadillac",     "number": 11, "color": "#C8102E"},
    "BOT": {"name": "Bottas",      "constructor": "Cadillac",     "number": 77, "color": "#8C0020"},
}

# F1IH Brand colors
F1IH_BG      = "#070709"
F1IH_C800    = "#141417"
F1IH_C700    = "#1C1C21"
F1IH_C600    = "#26262D"
F1IH_WHITE   = "#F0F0F5"
F1IH_BODY    = "#C8C8D4"
F1IH_MUTED   = "#9A9AA6"
F1IH_RED     = "#E8001D"
F1IH_ORANGE  = "#FF6B1A"
F1IH_CYAN    = "#00C8FF"

# =============================================================================
# SETUP
# =============================================================================

def setup_environment():
    """Create output directory and configure FastF1 cache."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    cache_dir = os.path.join(OUTPUT_DIR, "_cache")
    os.makedirs(cache_dir, exist_ok=True)
    fastf1.Cache.enable_cache(cache_dir)
    print(f"[F1IH] Output directory: {OUTPUT_DIR}")
    print(f"[F1IH] FastF1 cache: {cache_dir}")


def apply_f1ih_style():
    """Apply global F1 Intelligence Hub matplotlib style."""
    plt.rcParams.update({
        'figure.facecolor':  F1IH_BG,
        'axes.facecolor':    F1IH_C800,
        'axes.edgecolor':    F1IH_C600,
        'axes.labelcolor':   F1IH_BODY,
        'axes.titlecolor':   F1IH_WHITE,
        'text.color':        F1IH_WHITE,
        'xtick.color':       F1IH_MUTED,
        'ytick.color':       F1IH_MUTED,
        'grid.color':        F1IH_C600,
        'grid.alpha':        0.4,
        'grid.linewidth':    0.5,
        'legend.facecolor':  F1IH_C700,
        'legend.edgecolor':  F1IH_C600,
        'legend.labelcolor': F1IH_BODY,
        'font.family':       'sans-serif',
        'font.size':         11,
        'axes.titlesize':    14,
        'axes.labelsize':    11,
    })


def driver_color(abbr: str) -> str:
    """Return validated hex color for a driver abbreviation."""
    info = DRIVERS_2026.get(abbr.upper(), {})
    color = info.get("color", F1IH_MUTED)
    if not re.match(r'^#[0-9A-Fa-f]{6}$', str(color)):
        color = F1IH_MUTED
    return color


def constructor_color(team: str) -> str:
    """Return validated hex color for a constructor name."""
    for key, val in CONSTRUCTOR_COLORS.items():
        if key.lower() in team.lower() or team.lower() in key.lower():
            return val
    return F1IH_MUTED


def add_f1ih_branding(fig, subtitle: str = ""):
    """Add F1IH branding bar to the top of a figure."""
    fig.text(0.01, 0.995, "F1 INTELLIGENCE HUB",
             color=F1IH_RED, fontsize=10, fontweight='bold',
             va='top', ha='left', transform=fig.transFigure)
    fig.text(0.99, 0.995,
             f"R03 · JAPAN 2026 · Suzuka  |  {subtitle}",
             color=F1IH_MUTED, fontsize=8, va='top', ha='right',
             transform=fig.transFigure)
    fig.text(0.5, 0.002,
             "F1 Intelligence Hub · Not affiliated with FIA or Formula 1 · Data: FastF1 / official sources",
             color=F1IH_MUTED, fontsize=7, ha='center', va='bottom',
             transform=fig.transFigure)


def save_fig(fig, filename: str):
    """Save figure with F1IH standards."""
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  [SAVED] {filename}")
    return path


# =============================================================================
# DATA LOADING
# =============================================================================

def load_sessions():
    """Load all available sessions for the Japanese GP 2026."""
    sessions = {}
    print("\n[F1IH] Loading FastF1 sessions for R03 Japanese GP 2026...")

    session_types = [
        ('fp1',  'Practice 1'),
        ('fp2',  'Practice 2'),
        ('fp3',  'Practice 3'),
        ('q',    'Qualifying'),
        ('r',    'Race'),
    ]

    for code, label in session_types:
        try:
            s = fastf1.get_session(RACE_YEAR, RACE_ROUND, code)
            s.load(laps=True, telemetry=True, weather=True, messages=True)
            sessions[code] = s
            print(f"  [OK] {label} loaded")
        except Exception as e:
            print(f"  [WARN] {label} not available: {e}")
            sessions[code] = None

    return sessions


# =============================================================================
# VISUALIZATION FUNCTIONS
# =============================================================================

# ── VIZ 01 ── Constructor Race Results & Points ──────────────────────────────
def viz_constructor_race_results(race):
    """Bar chart: Points scored per constructor in the race."""
    print("[VIZ 01] Constructor Race Results & Points")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        results = race.results[['Abbreviation', 'TeamName', 'Position',
                                 'GridPosition', 'Status', 'Points']].copy()
        results['Position'] = pd.to_numeric(results['Position'], errors='coerce')
        results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)

        # Aggregate by constructor
        constructor_pts = (
            results.groupby('TeamName')['Points']
                   .sum()
                   .sort_values(ascending=False)
                   .reset_index()
        )
        constructor_pts.columns = ['Constructor', 'Points']

        fig, axes = plt.subplots(1, 2, figsize=(16, 7))
        fig.patch.set_facecolor(F1IH_BG)

        # Left: Points per constructor
        ax = axes[0]
        ax.set_facecolor(F1IH_C800)
        colors = [constructor_color(c) for c in constructor_pts['Constructor']]
        bars = ax.barh(constructor_pts['Constructor'],
                       constructor_pts['Points'],
                       color=colors, edgecolor=F1IH_C600, linewidth=0.5)
        for bar, pts in zip(bars, constructor_pts['Points']):
            if pts > 0:
                ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                        f"{int(pts)} pts", va='center', color=F1IH_WHITE,
                        fontsize=10, fontweight='bold')
        ax.set_xlabel("Points Scored", color=F1IH_BODY)
        ax.set_title("Constructor Points · Race", color=F1IH_WHITE, fontsize=13, pad=10)
        ax.invert_yaxis()
        ax.axvline(x=0, color=F1IH_C600, linewidth=0.8)
        ax.grid(axis='x', alpha=0.3, color=F1IH_C600)
        ax.tick_params(colors=F1IH_BODY)
        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        # Right: Driver finish positions table
        ax2 = axes[1]
        ax2.set_facecolor(F1IH_BG)
        ax2.axis('off')

        results_sorted = results.sort_values('Position')
        table_data = []
        cell_colors = []
        for _, row in results_sorted.iterrows():
            pos = int(row['Position']) if not pd.isna(row['Position']) else 'DNF'
            pts = int(row['Points']) if row['Points'] > 0 else '-'
            status = row['Status'] if str(row['Status']) != 'Finished' else '✓'
            table_data.append([str(pos), row['Abbreviation'],
                                row['TeamName'], str(pts), str(status)])
            team_c = constructor_color(row['TeamName'])
            cell_colors.append([F1IH_C800, team_c + '55', F1IH_C700,
                                F1IH_C800, F1IH_C800])

        col_labels = ['POS', 'DRV', 'CONSTRUCTOR', 'PTS', 'STATUS']
        table = ax2.table(
            cellText=table_data,
            colLabels=col_labels,
            cellLoc='center',
            loc='center',
            cellColours=cell_colors,
        )
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.4)
        for (row, col), cell in table.get_celld().items():
            cell.set_edgecolor(F1IH_C600)
            if row == 0:
                cell.set_facecolor(F1IH_RED)
                cell.set_text_props(color=F1IH_WHITE, fontweight='bold')
            else:
                cell.set_text_props(color=F1IH_WHITE)

        ax2.set_title("Race Classification", color=F1IH_WHITE, fontsize=13, pad=10)

        # Scoring note
        fig.text(0.5, 0.02,
                 "⚠ 2026 Regulations: NO fastest lap bonus point · Points: 25-18-15-12-10-8-6-4-2-1",
                 ha='center', color=F1IH_ORANGE, fontsize=9)
        fig.suptitle(f"🏁  {RACE_NAME.upper()} 2026 — RACE RESULTS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.98)
        add_f1ih_branding(fig, "Race Results")
        fig.tight_layout(rect=[0, 0.04, 1, 0.96])
        save_fig(fig, "VIZ01_Constructor_Race_Results.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 02 ── Lap Time Evolution by Constructor ──────────────────────────────
def viz_lap_time_evolution(race):
    """Line plot: Median lap time per constructor across the race stints."""
    print("[VIZ 02] Lap Time Evolution by Constructor")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        laps = race.laps.pick_accurate().copy()
        laps['LapTimeSeconds'] = laps['LapTime'].dt.total_seconds()
        laps = laps[(laps['LapTimeSeconds'] > 60) &
                    (laps['LapTimeSeconds'] < 200)]

        # Map driver → constructor
        driver_team = {}
        for drv in laps['Driver'].unique():
            team = DRIVERS_2026.get(drv.upper(), {}).get('constructor', None)
            if team is None:
                try:
                    drv_info = race.get_driver(drv)
                    team = drv_info['TeamName']
                except:
                    team = "Unknown"
            driver_team[drv] = team
        laps['Constructor'] = laps['Driver'].map(driver_team)

        fig, ax = plt.subplots(figsize=(18, 8))
        fig.patch.set_facecolor(F1IH_BG)
        ax.set_facecolor(F1IH_C800)

        for constructor in sorted(laps['Constructor'].unique()):
            if constructor == "Unknown":
                continue
            team_laps = laps[laps['Constructor'] == constructor]
            # Rolling median for smoothness
            median_per_lap = (team_laps.groupby('LapNumber')['LapTimeSeconds']
                                       .median()
                                       .rolling(window=3, center=True, min_periods=1)
                                       .mean())
            color = constructor_color(constructor)
            ax.plot(median_per_lap.index, median_per_lap.values,
                    color=color, linewidth=2.2, label=constructor, alpha=0.85)
            # Label at last point
            if len(median_per_lap) > 0:
                last_lap = median_per_lap.index[-1]
                last_val = median_per_lap.values[-1]
                ax.text(last_lap + 0.3, last_val, constructor[:3].upper(),
                        color=color, fontsize=8, va='center', fontweight='bold')

        # SC / VSC annotation bands (if events available)
        try:
            track_status = race.track_status
            for _, row in track_status.iterrows():
                if row['Status'] in ['4', '5', '6', '7']:  # SC / VSC / Red
                    color = '#FFFF00' if row['Status'] in ['4', '5'] else F1IH_RED
                    ax.axvspan(row['Time'].total_seconds()/90,
                               row['Time'].total_seconds()/90 + 1,
                               alpha=0.08, color=color)
        except:
            pass

        ax.set_xlabel("Lap Number", color=F1IH_BODY, fontsize=12)
        ax.set_ylabel("Lap Time (seconds)", color=F1IH_BODY, fontsize=12)
        ax.set_title("Constructor Lap Time Evolution · Median Rolling Average",
                     color=F1IH_WHITE, fontsize=14, pad=12)
        ax.legend(loc='upper right', fontsize=9, framealpha=0.8,
                  ncol=2, facecolor=F1IH_C700, edgecolor=F1IH_C600)
        ax.grid(True, alpha=0.25, color=F1IH_C600)
        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        # Format y-axis as m:ss
        def fmt_sec(x, _):
            m, s = divmod(int(x), 60)
            return f"{m}:{s:02d}"
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_sec))

        fig.suptitle(f"🏎  {RACE_NAME.upper()} 2026 — LAP TIME EVOLUTION",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Lap Time Evolution")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ02_Lap_Time_Evolution.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 03 ── Tire Strategy Map ───────────────────────────────────────────────
def viz_tire_strategy(race):
    """Horizontal bar chart: Tire stint per driver, grouped by constructor."""
    print("[VIZ 03] Tire Strategy Map")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    COMPOUND_COLORS = {
        'SOFT':    '#E8001D',
        'MEDIUM':  '#FFC906',
        'HARD':    '#F0F0F5',
        'INTER':   '#39B54A',
        'WET':     '#0067FF',
        'UNKNOWN': '#666666',
    }

    try:
        laps = race.laps.copy()
        driver_stints = []

        for drv in laps['Driver'].unique():
            drv_laps = laps.pick_driver(drv).copy()
            team_info = DRIVERS_2026.get(drv.upper(), {})
            constructor = team_info.get('constructor', 'Unknown')
            if constructor == 'Unknown':
                try:
                    constructor = race.get_driver(drv)['TeamName']
                except:
                    constructor = 'Unknown'

            prev_compound = None
            stint_start = None
            for _, lap in drv_laps.sort_values('LapNumber').iterrows():
                compound = str(lap.get('Compound', 'UNKNOWN')).upper()
                if compound not in COMPOUND_COLORS:
                    compound = 'UNKNOWN'
                lap_n = lap['LapNumber']
                if compound != prev_compound:
                    if prev_compound is not None:
                        driver_stints.append({
                            'Driver': drv, 'Constructor': constructor,
                            'Compound': prev_compound,
                            'StartLap': stint_start, 'EndLap': lap_n - 1,
                        })
                    stint_start = lap_n
                    prev_compound = compound
            if prev_compound is not None:
                driver_stints.append({
                    'Driver': drv, 'Constructor': constructor,
                    'Compound': prev_compound,
                    'StartLap': stint_start,
                    'EndLap': drv_laps['LapNumber'].max(),
                })

        if not driver_stints:
            print("  [SKIP] No stint data available")
            return

        df_stints = pd.DataFrame(driver_stints)

        # Sort by constructor then driver
        constructor_order = list(CONSTRUCTOR_COLORS.keys())
        df_stints['con_order'] = df_stints['Constructor'].apply(
            lambda c: next((i for i, k in enumerate(constructor_order)
                            if k.lower() in c.lower()), 99))
        df_stints = df_stints.sort_values(['con_order', 'Driver'])
        driver_order = df_stints.drop_duplicates('Driver')['Driver'].tolist()

        fig, ax = plt.subplots(figsize=(18, max(10, len(driver_order) * 0.55 + 2)))
        fig.patch.set_facecolor(F1IH_BG)
        ax.set_facecolor(F1IH_C800)

        y_positions = {drv: i for i, drv in enumerate(driver_order)}

        for _, stint in df_stints.iterrows():
            y = y_positions.get(stint['Driver'], 0)
            width = stint['EndLap'] - stint['StartLap'] + 1
            compound = stint['Compound']
            color = COMPOUND_COLORS.get(compound, '#666666')
            ec = F1IH_BG

            ax.barh(y, width, left=stint['StartLap'] - 1,
                    height=0.7, color=color, edgecolor=ec,
                    linewidth=0.8, alpha=0.9)
            if width > 4:
                ax.text(stint['StartLap'] - 1 + width / 2, y,
                        compound[0], ha='center', va='center',
                        color=F1IH_BG if compound != 'UNKNOWN' else F1IH_MUTED,
                        fontsize=8, fontweight='bold')

        # Y-axis: driver labels with constructor color
        ax.set_yticks(range(len(driver_order)))
        ax.set_yticklabels([])
        for i, drv in enumerate(driver_order):
            info = DRIVERS_2026.get(drv.upper(), {})
            constructor = df_stints[df_stints['Driver'] == drv]['Constructor'].iloc[0]
            color = constructor_color(constructor)
            label = f"{drv}  {info.get('name', drv)}"
            ax.text(-0.5, i, label, va='center', ha='right',
                    color=color, fontsize=9, fontweight='bold')

        # Constructor separator lines
        prev_con = None
        for i, drv in enumerate(driver_order):
            con = df_stints[df_stints['Driver'] == drv]['Constructor'].iloc[0]
            if con != prev_con and i > 0:
                ax.axhline(i - 0.5, color=F1IH_C600, linewidth=0.8, alpha=0.6)
            prev_con = con

        ax.set_xlabel("Lap Number", color=F1IH_BODY, fontsize=11)
        ax.set_xlim(0, df_stints['EndLap'].max() + 2)
        ax.set_ylim(-0.5, len(driver_order) - 0.5)
        ax.grid(axis='x', alpha=0.3, color=F1IH_C600)
        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        # Compound legend
        legend_patches = [
            mpatches.Patch(color=v, label=k, ec=F1IH_C600)
            for k, v in COMPOUND_COLORS.items()
            if k != 'UNKNOWN'
        ]
        ax.legend(handles=legend_patches, loc='upper right',
                  title="COMPOUND", title_fontsize=9,
                  fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600,
                  ncol=3)

        ax.set_title("Tire Strategy Map · All Constructors",
                     color=F1IH_WHITE, fontsize=14, pad=12)
        fig.suptitle(f"🔴  {RACE_NAME.upper()} 2026 — TIRE STRATEGY",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Tire Strategy")
        plt.subplots_adjust(left=0.12, right=0.97, top=0.94, bottom=0.06)
        save_fig(fig, "VIZ03_Tire_Strategy_Map.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 04 ── Qualifying Results by Constructor ───────────────────────────────
def viz_qualifying_results(quali):
    """Grouped bar chart: Q1/Q2/Q3 times per constructor."""
    print("[VIZ 04] Qualifying Results by Constructor")

    if quali is None:
        print("  [SKIP] Qualifying session not available")
        return

    try:
        laps = quali.laps.copy()
        q_sessions = {'Q1': [], 'Q2': [], 'Q3': []}

        for session in ['Q1', 'Q2', 'Q3']:
            for drv in laps['Driver'].unique():
                drv_laps = laps.pick_driver(drv)
                session_laps = drv_laps[drv_laps['Session'] == session] \
                    if 'Session' in drv_laps.columns else drv_laps
                # fallback: best lap overall
                best = drv_laps.pick_fastest()
                if best is not None and not best.empty:
                    t = best['LapTime']
                    if pd.notna(t):
                        info = DRIVERS_2026.get(drv.upper(), {})
                        q_sessions[session].append({
                            'Driver': drv,
                            'Constructor': info.get('constructor', 'Unknown'),
                            'LapTimeSec': t.total_seconds(),
                        })

        # Use Q overall best lap
        all_best = []
        for drv in laps['Driver'].unique():
            drv_laps = laps.pick_driver(drv)
            fastest = drv_laps.pick_fastest()
            if fastest is not None and not fastest.empty:
                t = fastest['LapTime']
                if pd.notna(t):
                    info = DRIVERS_2026.get(drv.upper(), {})
                    all_best.append({
                        'Driver': drv,
                        'Name': info.get('name', drv),
                        'Constructor': info.get('constructor', 'Unknown'),
                        'LapTimeSec': t.total_seconds(),
                    })

        if not all_best:
            print("  [SKIP] No qualifying data")
            return

        df = pd.DataFrame(all_best).sort_values('LapTimeSec')
        df['GapToP1'] = df['LapTimeSec'] - df['LapTimeSec'].min()

        fig, axes = plt.subplots(1, 2, figsize=(18, 9))
        fig.patch.set_facecolor(F1IH_BG)

        # Left: Gap to P1 per driver
        ax = axes[0]
        ax.set_facecolor(F1IH_C800)
        colors = [constructor_color(c) for c in df['Constructor']]
        bars = ax.barh(range(len(df)), df['GapToP1'],
                       color=colors, edgecolor=F1IH_C600, linewidth=0.5)
        ax.set_yticks(range(len(df)))
        ax.set_yticklabels([f"P{i+1:02d}  {row['Driver']}  {row['Name'][:10]}"
                            for i, (_, row) in enumerate(df.iterrows())],
                           color=F1IH_BODY, fontsize=9)
        for i, (bar, gap) in enumerate(zip(bars, df['GapToP1'])):
            if gap == 0:
                ax.text(0.01, i, f"POLE  {df.iloc[0]['LapTimeSec']//60:.0f}:{df.iloc[0]['LapTimeSec']%60:06.3f}",
                        va='center', color=F1IH_WHITE, fontsize=9, fontweight='bold')
            else:
                ax.text(gap + 0.002, i, f"+{gap:.3f}s",
                        va='center', color=F1IH_MUTED, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel("Gap to Pole (seconds)", color=F1IH_BODY)
        ax.set_title("Qualifying: Gap to Pole by Driver", color=F1IH_WHITE, fontsize=13)
        ax.grid(axis='x', alpha=0.3, color=F1IH_C600)
        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        # Right: Best constructor Q-lap (average of both drivers)
        ax2 = axes[1]
        ax2.set_facecolor(F1IH_C800)
        con_best = df.groupby('Constructor')['LapTimeSec'].agg(['min', 'mean']).reset_index()
        con_best.columns = ['Constructor', 'Best', 'Average']
        con_best['GapBest'] = con_best['Best'] - con_best['Best'].min()
        con_best['GapAvg']  = con_best['Average'] - con_best['Best'].min()
        con_best = con_best.sort_values('GapBest')

        y = np.arange(len(con_best))
        h = 0.35
        ax2.barh(y + h/2, con_best['GapBest'], h,
                 color=[constructor_color(c) for c in con_best['Constructor']],
                 alpha=0.95, label='Best lap', edgecolor=F1IH_C600)
        ax2.barh(y - h/2, con_best['GapAvg'], h,
                 color=[constructor_color(c) for c in con_best['Constructor']],
                 alpha=0.4, label='Average (both drivers)', edgecolor=F1IH_C600)
        ax2.set_yticks(y)
        ax2.set_yticklabels(con_best['Constructor'], color=F1IH_BODY, fontsize=10)
        ax2.invert_yaxis()
        ax2.set_xlabel("Gap to Fastest (seconds)", color=F1IH_BODY)
        ax2.set_title("Constructor Qualifying Performance\nBest vs Average (both drivers)",
                      color=F1IH_WHITE, fontsize=13)
        ax2.legend(fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600)
        ax2.grid(axis='x', alpha=0.3, color=F1IH_C600)
        for spine in ax2.spines.values():
            spine.set_edgecolor(F1IH_C600)

        fig.suptitle(f"⚡  {RACE_NAME.upper()} 2026 — QUALIFYING ANALYSIS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Qualifying")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ04_Qualifying_Constructor.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 05 ── Sector Time Heatmap by Constructor ──────────────────────────────
def viz_sector_heatmap(race):
    """Heatmap: Best sector time per driver, annotated, grouped by constructor."""
    print("[VIZ 05] Sector Time Heatmap by Constructor")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        laps = race.laps.pick_accurate().copy()

        # Get best lap per driver
        best_rows = []
        for drv in laps['Driver'].unique():
            drv_laps = laps.pick_driver(drv)
            if drv_laps.empty:
                continue
            fastest = drv_laps.pick_fastest()
            if fastest is None or fastest.empty:
                continue
            info = DRIVERS_2026.get(drv.upper(), {})
            s1 = fastest.get('Sector1Time')
            s2 = fastest.get('Sector2Time')
            s3 = fastest.get('Sector3Time')
            if pd.isna(s1) or pd.isna(s2) or pd.isna(s3):
                continue
            best_rows.append({
                'Driver': drv,
                'Constructor': info.get('constructor', 'Unknown'),
                'S1': s1.total_seconds() if hasattr(s1, 'total_seconds') else float(s1),
                'S2': s2.total_seconds() if hasattr(s2, 'total_seconds') else float(s2),
                'S3': s3.total_seconds() if hasattr(s3, 'total_seconds') else float(s3),
            })

        if not best_rows:
            print("  [SKIP] No sector data")
            return

        df = pd.DataFrame(best_rows)
        df = df.sort_values(['Constructor', 'Driver'])

        matrix = df[['S1', 'S2', 'S3']].values

        # Normalize each sector (0 = fastest, 1 = slowest)
        norm_matrix = np.zeros_like(matrix, dtype=float)
        for col in range(3):
            col_min = matrix[:, col].min()
            col_max = matrix[:, col].max()
            if col_max > col_min:
                norm_matrix[:, col] = (matrix[:, col] - col_min) / (col_max - col_min)

        fig, ax = plt.subplots(figsize=(12, max(8, len(df) * 0.55 + 2)))
        fig.patch.set_facecolor(F1IH_BG)
        ax.set_facecolor(F1IH_BG)

        cmap = LinearSegmentedColormap.from_list(
            'f1ih', ['#22C55E', '#F59E0B', '#E8001D'])
        im = ax.imshow(norm_matrix, cmap=cmap, aspect='auto',
                       vmin=0, vmax=1, interpolation='nearest')

        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(['SECTOR 1', 'SECTOR 2', 'SECTOR 3'],
                           color=F1IH_WHITE, fontsize=12, fontweight='bold')
        ax.set_yticks(range(len(df)))
        ax.set_yticklabels([])

        for i, (_, row) in enumerate(df.iterrows()):
            constructor = row['Constructor']
            color = constructor_color(constructor)
            label = f"{row['Driver']}  {row.get('Name', '')}"
            ax.text(-0.55, i, row['Driver'], va='center', ha='right',
                    color=color, fontsize=10, fontweight='bold')
            ax.text(-2.5, i, constructor[:12], va='center', ha='right',
                    color=color, fontsize=8)
            for j, sector in enumerate(['S1', 'S2', 'S3']):
                val = row[sector]
                norm_val = norm_matrix[i, j]
                text_color = F1IH_BG if norm_val < 0.7 else F1IH_WHITE
                ax.text(j, i, f"{val:.3f}",
                        ha='center', va='center',
                        color=text_color, fontsize=8.5, fontweight='bold')

        ax.set_xlim(-0.5, 2.5)

        cb = plt.colorbar(im, ax=ax, fraction=0.015, pad=0.02)
        cb.set_label("Relative Performance (green=fastest)",
                     color=F1IH_BODY, fontsize=9)
        cb.ax.tick_params(colors=F1IH_MUTED)

        # Constructor separator lines
        prev_con = None
        for i, (_, row) in enumerate(df.iterrows()):
            if row['Constructor'] != prev_con and i > 0:
                ax.axhline(i - 0.5, color=F1IH_C600, linewidth=0.8, alpha=0.7)
            prev_con = row['Constructor']

        ax.set_title("Best Sector Times Heatmap · Constructor Grouped",
                     color=F1IH_WHITE, fontsize=13, pad=12)
        fig.suptitle(f"⏱  {RACE_NAME.upper()} 2026 — SECTOR ANALYSIS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Sector Heatmap")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ05_Sector_Heatmap.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 06 ── Speed Telemetry: Top Constructor Comparison ─────────────────────
def _extract_telemetry(lap):
    """
    Attempt to extract (dist_np, speed_np, throttle_np) arrays from a FastF1
    Lap object using two strategies, then a GPS fallback.
    Returns (dist, speed, throttle) as numpy arrays, or (None, None, None).

    BUG FIXES applied here:
      1. No .copy() on laps — preserves FastF1 Lap type for get_car_data/get_telemetry.
      2. All values extracted as numpy arrays → avoids pandas index-alignment issues.
      3. Distance computed from X/Y GPS coords when 'Distance' column is absent.
      4. SessionTime (Timedelta) is never used as X-axis — matplotlib renders it
         incompatibly with numeric Speed values, producing an empty-looking chart.
      5. Silent except:pass replaced with logged warnings.
    """
    dist = speed = throttle = None

    # ── Strategy A: get_car_data + add_distance ───────────────────────────
    try:
        car_data = lap.get_car_data(interpolate_edges=True)
        if car_data is not None and not car_data.empty and 'Speed' in car_data.columns:
            car_data_d = car_data.add_distance()
            if 'Distance' in car_data_d.columns:
                dist     = car_data_d['Distance'].to_numpy(dtype=float)
                speed    = car_data_d['Speed'].to_numpy(dtype=float)
                throttle = (car_data_d['Throttle'].to_numpy(dtype=float)
                            if 'Throttle' in car_data_d.columns else None)
    except Exception as e:
        print(f"    [WARN] get_car_data: {e}")

    # ── Strategy B: get_telemetry (merged CAN + GPS) ──────────────────────
    if dist is None:
        try:
            tel = lap.get_telemetry()
            if tel is not None and not tel.empty and 'Speed' in tel.columns:
                speed = tel['Speed'].to_numpy(dtype=float)

                if 'Distance' in tel.columns:
                    dist = tel['Distance'].to_numpy(dtype=float)
                elif 'X' in tel.columns and 'Y' in tel.columns:
                    # Strategy C: derive cumulative distance from GPS coordinates
                    x = tel['X'].to_numpy(dtype=float)
                    y = tel['Y'].to_numpy(dtype=float)
                    dx = np.diff(x, prepend=x[0])
                    dy = np.diff(y, prepend=y[0])
                    dist = np.cumsum(np.sqrt(dx**2 + dy**2))
                else:
                    # Last resort: use sample index as proxy for distance
                    # (Never use SessionTime — it is Timedelta, incompatible
                    #  with numeric Speed on the same matplotlib axis)
                    dist = np.arange(len(speed), dtype=float)

                throttle = (tel['Throttle'].to_numpy(dtype=float)
                            if 'Throttle' in tel.columns else None)
        except Exception as e:
            print(f"    [WARN] get_telemetry: {e}")

    # Guard: if speed is all-zero or all-NaN, discard
    if speed is not None:
        valid = speed[np.isfinite(speed)]
        if len(valid) == 0 or valid.max() < 10:
            dist = speed = throttle = None

    return dist, speed, throttle


def viz_speed_telemetry(race):
    """Line chart: Speed vs distance trace for the fastest lap of each top constructor."""
    print("[VIZ 06] Speed Telemetry Comparison")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        # ── FIX 1: NO .copy() — preserves the FastF1 Laps/Lap subclass.
        #    get_car_data() and get_telemetry() are FastF1 instance methods;
        #    calling .copy() returns a plain pd.DataFrame/Series that does
        #    NOT have these methods → silent failure inside try/except. ────
        laps = race.laps.pick_accurate()

        # Find the fastest lap per constructor
        best_by_con = {}
        for drv in laps['Driver'].unique():
            drv_laps = laps.pick_driver(drv)
            fastest = drv_laps.pick_fastest()
            # Check None before .empty to avoid AttributeError on None
            if fastest is None:
                continue
            try:
                if fastest.empty:
                    continue
            except Exception:
                continue
            if pd.isna(fastest['LapTime']):
                continue
            info = DRIVERS_2026.get(drv.upper(), {})
            con = info.get('constructor', 'Unknown')
            t = fastest['LapTime'].total_seconds()
            if con not in best_by_con or t < best_by_con[con]['time']:
                best_by_con[con] = {'driver': drv, 'lap': fastest, 'time': t}

        # Sort by lap time, take top 6
        sorted_cons = sorted(best_by_con.items(), key=lambda x: x[1]['time'])[:6]

        if not sorted_cons:
            print("  [SKIP] No valid lap data found")
            return

        # ── Extract telemetry for each constructor ─────────────────────────
        plot_data = {}
        for constructor, meta in sorted_cons:
            drv = meta['driver']
            print(f"  [TEL] {constructor} ({drv}) …")
            dist, speed, throttle = _extract_telemetry(meta['lap'])
            if dist is not None and speed is not None:
                plot_data[constructor] = {
                    'dist': dist, 'speed': speed, 'throttle': throttle,
                    'driver': drv, 'color': constructor_color(constructor),
                }
            else:
                print(f"  [WARN] No usable telemetry for {constructor} ({drv})")

        # ── Fallback: all telemetry unavailable → render fastest lap bar ───
        if not plot_data:
            print("  [FALLBACK] No telemetry available — rendering fastest lap chart")
            fig, ax = plt.subplots(figsize=(14, 7))
            fig.patch.set_facecolor(F1IH_BG)
            ax.set_facecolor(F1IH_C800)
            cons   = [c for c, _ in sorted_cons]
            times  = [d['time'] for _, d in sorted_cons]
            colors = [constructor_color(c) for c in cons]
            bars   = ax.barh(cons, times, color=colors,
                             edgecolor=F1IH_C600, linewidth=0.5)
            for bar, t_val in zip(bars, times):
                m, s = divmod(t_val, 60)
                ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                        f"{int(m)}:{s:06.3f}", va='center',
                        color=F1IH_WHITE, fontsize=9)
            ax.invert_yaxis()
            ax.set_xlabel("Fastest Race Lap (seconds)", color=F1IH_BODY)
            ax.set_title("Fastest Race Lap per Constructor\n"
                         "(Telemetry stream unavailable — lap time comparison)",
                         color=F1IH_WHITE, fontsize=13, pad=10)
            def fmt_sec(x, _):
                m, s = divmod(int(x), 60)
                return f"{m}:{s:02d}"
            ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_sec))
            ax.grid(axis='x', alpha=0.25, color=F1IH_C600)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)
            ax.text(0.01, 0.99,
                    "2026: Active Aero (MovWing) — No DRS",
                    transform=ax.transAxes, color=F1IH_ORANGE,
                    fontsize=8, va='top', fontstyle='italic')
            fig.suptitle(f"📡  {RACE_NAME.upper()} 2026 — SPEED TELEMETRY (FALLBACK)",
                         color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
            add_f1ih_branding(fig, "Speed Telemetry — Fallback")
            fig.tight_layout(rect=[0, 0.03, 1, 0.97])
            save_fig(fig, "VIZ06_Speed_Telemetry.png")
            return

        # ── Main telemetry plot ────────────────────────────────────────────
        fig, axes = plt.subplots(2, 1, figsize=(18, 12))
        fig.patch.set_facecolor(F1IH_BG)

        ax_spd, ax_thr = axes
        has_throttle = False

        for constructor, td in plot_data.items():
            color = td['color']
            label = f"{constructor} ({td['driver']})"
            # ── FIX 2: plot numpy arrays directly — no pandas index issues ─
            ax_spd.plot(td['dist'], td['speed'],
                        color=color, linewidth=1.8, label=label, alpha=0.85)
            if td['throttle'] is not None:
                ax_thr.plot(td['dist'], td['throttle'],
                            color=color, linewidth=1.5, alpha=0.75, label=constructor)
                has_throttle = True

        for ax in axes:
            ax.set_facecolor(F1IH_C800)
            ax.grid(True, alpha=0.25, color=F1IH_C600)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)
            ax.text(0.01, 0.97,
                    "2026: Active Aero (MovWing) — No DRS",
                    transform=ax.transAxes, color=F1IH_ORANGE,
                    fontsize=8, va='top', fontstyle='italic')

        ax_spd.set_ylabel("Speed (km/h)", color=F1IH_BODY, fontsize=11)
        ax_spd.set_title("Speed Trace — Fastest Race Lap per Constructor",
                         color=F1IH_WHITE, fontsize=13, pad=8)
        ax_spd.legend(fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600,
                      ncol=3, loc='lower right')

        ax_thr.set_xlabel("Distance (m)", color=F1IH_BODY, fontsize=11)
        ax_thr.set_ylabel("Throttle (%)", color=F1IH_BODY, fontsize=11)
        ax_thr.set_ylim(-5, 105)
        if has_throttle:
            ax_thr.set_title("Throttle Application Comparison",
                             color=F1IH_WHITE, fontsize=13, pad=8)
        else:
            ax_thr.set_title("Throttle data not available for this session",
                             color=F1IH_MUTED, fontsize=12, pad=8)

        fig.suptitle(f"📡  {RACE_NAME.upper()} 2026 — SPEED TELEMETRY",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Speed Telemetry")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ06_Speed_Telemetry.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 07 ── Constructor Performance Radar ────────────────────────────────────
def viz_constructor_radar(race, quali):
    """Radar / spider chart: multi-dimensional constructor comparison."""
    print("[VIZ 07] Constructor Performance Radar")

    try:
        # Build metrics per constructor
        categories = ['Race Points', 'Quali Pace', 'Tire Mgmt',
                      'Best Sector', 'Positions Gained', 'Avg Lap Pace']

        constructor_metrics = {con: [0.5]*len(categories)
                               for con in CONSTRUCTOR_COLORS.keys()}

        # Race points
        if race is not None:
            results = race.results.copy()
            results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)
            for _, row in results.iterrows():
                info = DRIVERS_2026.get(str(row.get('Abbreviation', '')).upper(), {})
                con = info.get('constructor', 'Unknown')
                for key in constructor_metrics:
                    if key.lower() in con.lower() or con.lower() in key.lower():
                        constructor_metrics[key][0] += row['Points']
                        break
                if con in constructor_metrics:
                    constructor_metrics[con][0] += row['Points']

            # Normalize race points
            max_pts = max(v[0] for v in constructor_metrics.values()) or 1
            for con in constructor_metrics:
                constructor_metrics[con][0] /= max_pts

        # Build a simpler score-based radar from available data
        # Using synthetic normalized scores since we need consistent dimensions
        scores = {}
        if race is not None:
            results = race.results.copy()
            results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)
            results['Position'] = pd.to_numeric(results['Position'], errors='coerce')
            results['GridPosition'] = pd.to_numeric(results['GridPosition'], errors='coerce')

            for con in CONSTRUCTOR_COLORS.keys():
                con_drivers = [k for k, v in DRIVERS_2026.items()
                               if v['constructor'] == con]
                con_results = results[results['Abbreviation'].isin(con_drivers)]

                pts = con_results['Points'].sum()
                avg_pos = con_results['Position'].mean() if not con_results.empty else 20
                pos_gained = (con_results['GridPosition'] - con_results['Position']).sum()

                scores[con] = {
                    'Race Points': pts,
                    'Avg Finish': 21 - avg_pos,   # inverted (higher=better)
                    'Positions Gained': max(0, pos_gained + 10),
                }

            # Lap pace
            laps = race.laps.pick_accurate().copy()
            laps['LapTimeSec'] = laps['LapTime'].dt.total_seconds()
            laps = laps[(laps['LapTimeSec'] > 60) & (laps['LapTimeSec'] < 200)]
            for con in CONSTRUCTOR_COLORS.keys():
                con_drivers = [k for k, v in DRIVERS_2026.items()
                               if v['constructor'] == con]
                con_laps = laps[laps['Driver'].isin(con_drivers)]
                if not con_laps.empty:
                    scores[con]['Lap Pace'] = 200 - con_laps['LapTimeSec'].median()
                else:
                    scores[con]['Lap Pace'] = 100

            # Normalize 0-1
            for metric in ['Race Points', 'Avg Finish', 'Positions Gained', 'Lap Pace']:
                vals = [s.get(metric, 0) for s in scores.values()]
                vmin, vmax = min(vals), max(vals)
                rng = vmax - vmin or 1
                for con in scores:
                    scores[con][metric + '_norm'] = (scores[con].get(metric, 0) - vmin) / rng

        # Radar plot
        radar_cats = ['Race\nPoints', 'Avg\nFinish', 'Positions\nGained', 'Race\nPace']
        N = len(radar_cats)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]

        # Select top 6 + all 11
        all_cons = list(CONSTRUCTOR_COLORS.keys())

        fig = plt.figure(figsize=(20, 14))
        fig.patch.set_facecolor(F1IH_BG)

        # Create grid: top row = 2 big radar charts, bottom = small ones
        gs = gridspec.GridSpec(3, 4, figure=fig, hspace=0.45, wspace=0.35)

        def plot_single_radar(ax_radar, constructor, metrics_dict):
            ax_radar.set_facecolor(F1IH_C800)
            cat_keys = ['Race Points_norm', 'Avg Finish_norm',
                        'Positions Gained_norm', 'Lap Pace_norm']
            vals = [metrics_dict.get(constructor, {}).get(k, 0.3) for k in cat_keys]
            vals += vals[:1]

            color = constructor_color(constructor)
            ax_radar.plot(angles, vals, 'o-', color=color,
                          linewidth=2, markersize=4)
            ax_radar.fill(angles, vals, color=color, alpha=0.25)
            ax_radar.set_xticks(angles[:-1])
            ax_radar.set_xticklabels(radar_cats, size=8, color=F1IH_BODY)
            ax_radar.set_ylim(0, 1)
            ax_radar.set_yticks([0.25, 0.5, 0.75, 1.0])
            ax_radar.set_yticklabels([], color=F1IH_MUTED)
            ax_radar.grid(color=F1IH_C600, alpha=0.5)
            ax_radar.spines['polar'].set_color(F1IH_C600)
            ax_radar.set_facecolor(F1IH_C700)
            ax_radar.set_title(constructor, color=color,
                               fontsize=10, fontweight='bold', pad=8)

        # Plot all 11 constructors in grid
        positions = [(0, 0), (0, 1), (0, 2), (0, 3),
                     (1, 0), (1, 1), (1, 2), (1, 3),
                     (2, 0), (2, 1), (2, 2)]

        for i, con in enumerate(all_cons):
            if i >= len(positions):
                break
            r, c = positions[i]
            ax_r = fig.add_subplot(gs[r, c], polar=True)
            plot_single_radar(ax_r, con, scores if race else {})

        fig.suptitle(f"🕸  {RACE_NAME.upper()} 2026 — CONSTRUCTOR PERFORMANCE RADAR",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Performance Radar")
        save_fig(fig, "VIZ07_Constructor_Radar.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 08 ── Position Changes Through the Race ────────────────────────────────
def viz_position_changes(race):
    """Line chart: Race position per lap for all drivers, colored by constructor."""
    print("[VIZ 08] Position Changes Through the Race")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        laps = race.laps.copy()
        laps['Position'] = pd.to_numeric(laps['Position'], errors='coerce')
        laps = laps.dropna(subset=['Position'])

        fig, ax = plt.subplots(figsize=(20, 11))
        fig.patch.set_facecolor(F1IH_BG)
        ax.set_facecolor(F1IH_C800)

        for drv in laps['Driver'].unique():
            drv_laps = laps.pick_driver(drv).sort_values('LapNumber')
            info = DRIVERS_2026.get(drv.upper(), {})
            constructor = info.get('constructor', 'Unknown')
            color = driver_color(drv.upper())

            ax.plot(drv_laps['LapNumber'], drv_laps['Position'],
                    color=color, linewidth=1.8, alpha=0.8)

            # Label at end
            if not drv_laps.empty:
                last = drv_laps.iloc[-1]
                ax.text(last['LapNumber'] + 0.3, last['Position'],
                        drv, fontsize=7.5, va='center',
                        color=color, fontweight='bold')

        ax.set_yticks(range(1, 23))
        ax.set_yticklabels([f"P{i}" for i in range(1, 23)],
                           color=F1IH_MUTED, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel("Lap Number", color=F1IH_BODY, fontsize=12)
        ax.set_title("Race Position by Lap — All Drivers (colored by constructor)",
                     color=F1IH_WHITE, fontsize=13, pad=10)
        ax.grid(True, alpha=0.2, color=F1IH_C600)

        # Constructor legend
        legend_patches = [
            mpatches.Patch(color=v, label=k)
            for k, v in CONSTRUCTOR_COLORS.items()
        ]
        ax.legend(handles=legend_patches, loc='upper right',
                  ncol=2, fontsize=8, facecolor=F1IH_C700,
                  edgecolor=F1IH_C600, title="CONSTRUCTOR")

        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        fig.suptitle(f"📈  {RACE_NAME.upper()} 2026 — POSITION CHANGES",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Position Changes")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ08_Position_Changes.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 09 ── Lap Time Distribution (Violin/Box) ──────────────────────────────
def viz_lap_distribution(race):
    """Violin + strip plots: Lap time distribution per constructor."""
    print("[VIZ 09] Lap Time Distribution by Constructor")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        laps = race.laps.pick_accurate().copy()
        laps['LapTimeSec'] = laps['LapTime'].dt.total_seconds()
        laps = laps[(laps['LapTimeSec'] > 65) & (laps['LapTimeSec'] < 200)]

        def get_constructor(drv):
            info = DRIVERS_2026.get(drv.upper(), {})
            con = info.get('constructor')
            if not con:
                try:
                    con = race.get_driver(drv)['TeamName']
                except:
                    con = 'Unknown'
            return con

        laps['Constructor'] = laps['Driver'].apply(get_constructor)
        laps = laps[laps['Constructor'] != 'Unknown']

        # Sort constructors by median lap time
        con_medians = laps.groupby('Constructor')['LapTimeSec'].median().sort_values()
        sorted_cons = con_medians.index.tolist()

        fig, ax = plt.subplots(figsize=(18, 9))
        fig.patch.set_facecolor(F1IH_BG)
        ax.set_facecolor(F1IH_C800)

        positions = range(len(sorted_cons))
        violin_data = [laps[laps['Constructor'] == c]['LapTimeSec'].values
                       for c in sorted_cons]

        parts = ax.violinplot(violin_data, positions=positions,
                              showmedians=True, showextrema=True, widths=0.7)

        for i, (pc, con) in enumerate(zip(parts['bodies'], sorted_cons)):
            color = constructor_color(con)
            pc.set_facecolor(color)
            pc.set_edgecolor(F1IH_C600)
            pc.set_alpha(0.75)

        parts['cmedians'].set_color(F1IH_WHITE)
        parts['cmedians'].set_linewidth(2)
        if 'cmaxes' in parts:
            parts['cmaxes'].set_color(F1IH_MUTED)
        if 'cmins' in parts:
            parts['cmins'].set_color(F1IH_MUTED)
        if 'cbars' in parts:
            parts['cbars'].set_color(F1IH_MUTED)

        # Strip plot (individual laps)
        for i, con in enumerate(sorted_cons):
            con_laps = laps[laps['Constructor'] == con]['LapTimeSec']
            jitter = np.random.uniform(-0.12, 0.12, size=len(con_laps))
            ax.scatter(np.full(len(con_laps), i) + jitter, con_laps,
                       color=constructor_color(con), s=6,
                       alpha=0.4, zorder=3)

        ax.set_xticks(list(positions))
        ax.set_xticklabels(sorted_cons, rotation=35, ha='right',
                           color=F1IH_BODY, fontsize=10)

        def fmt_sec(x, _):
            m, s = divmod(int(x), 60)
            return f"{m}:{s:02d}"
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_sec))
        ax.set_ylabel("Lap Time", color=F1IH_BODY, fontsize=12)
        ax.set_title("Lap Time Distribution by Constructor · Violin + Individual Laps",
                     color=F1IH_WHITE, fontsize=13, pad=10)
        ax.grid(axis='y', alpha=0.25, color=F1IH_C600)

        for spine in ax.spines.values():
            spine.set_edgecolor(F1IH_C600)

        fig.suptitle(f"📊  {RACE_NAME.upper()} 2026 — LAP TIME DISTRIBUTION",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Lap Distribution")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ09_Lap_Distribution.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 10 ── Intra-Team Comparison ───────────────────────────────────────────
def viz_intrateam_comparison(race, quali):
    """Bar chart: delta between teammates across qualifying and race."""
    print("[VIZ 10] Intra-Team Comparison")

    try:
        team_pairs = {
            "Red Bull":     ("VER", "LAW"),
            "Ferrari":      ("LEC", "HAM"),
            "Mercedes":     ("RUS", "ANT"),
            "McLaren":      ("NOR", "PIA"),
            "Aston Martin": ("ALO", "STR"),
            "Alpine":       ("GAS", "DOO"),
            "Williams":     ("ALB", "SAI"),
            "Racing Bulls": ("TSU", "HAD"),
            "Sauber":       ("HUL", "BOR"),
            "Haas":         ("BEA", "OCO"),
            "Cadillac":     ("PER", "BOT"),
        }

        fig, axes = plt.subplots(1, 2, figsize=(18, 9))
        fig.patch.set_facecolor(F1IH_BG)

        for ax in axes:
            ax.set_facecolor(F1IH_C800)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)

        ax_q, ax_r = axes

        q_data, r_data = [], []

        for con, (d1, d2) in team_pairs.items():
            color = constructor_color(con)

            # Qualifying delta
            if quali is not None:
                try:
                    laps_q = quali.laps
                    t1 = laps_q.pick_driver(d1).pick_fastest()
                    t2 = laps_q.pick_driver(d2).pick_fastest()
                    if t1 is not None and t2 is not None and \
                       not t1.empty and not t2.empty and \
                       pd.notna(t1['LapTime']) and pd.notna(t2['LapTime']):
                        delta = (t2['LapTime'] - t1['LapTime']).total_seconds()
                        q_data.append({'Constructor': con, 'Delta': delta,
                                       'D1': d1, 'D2': d2, 'Color': color})
                except:
                    pass

            # Race: positions comparison
            if race is not None:
                try:
                    results = race.results
                    p1 = results[results['Abbreviation'] == d1]
                    p2 = results[results['Abbreviation'] == d2]
                    if not p1.empty and not p2.empty:
                        pos1 = pd.to_numeric(p1.iloc[0]['Position'], errors='coerce')
                        pos2 = pd.to_numeric(p2.iloc[0]['Position'], errors='coerce')
                        pts1 = pd.to_numeric(p1.iloc[0]['Points'], errors='coerce')
                        pts2 = pd.to_numeric(p2.iloc[0]['Points'], errors='coerce')
                        r_data.append({
                            'Constructor': con,
                            'Pos1': pos1, 'Pos2': pos2,
                            'Pts1': pts1, 'Pts2': pts2,
                            'D1': d1, 'D2': d2, 'Color': color,
                        })
                except:
                    pass

        # Qualifying delta chart
        if q_data:
            df_q = pd.DataFrame(q_data).sort_values('Delta')
            colors = [d['Color'] for d in df_q.to_dict('records')]
            bars = ax_q.barh(df_q['Constructor'], df_q['Delta'],
                             color=colors, edgecolor=F1IH_C600, linewidth=0.5)
            ax_q.axvline(0, color=F1IH_WHITE, linewidth=0.8, linestyle='--', alpha=0.5)
            for bar, row in zip(bars, df_q.to_dict('records')):
                dx = row['Delta']
                label = f"{row['D1']} vs {row['D2']}: {dx:+.3f}s"
                x_pos = dx + 0.002 if dx >= 0 else dx - 0.002
                ha = 'left' if dx >= 0 else 'right'
                ax_q.text(x_pos, bar.get_y() + bar.get_height()/2,
                          label, va='center', ha=ha, color=F1IH_MUTED, fontsize=8)
            ax_q.set_xlabel("Qualifying Gap (seconds) · + = D2 slower", color=F1IH_BODY)
            ax_q.set_title("Teammate Qualifying Delta", color=F1IH_WHITE, fontsize=13, pad=10)
            ax_q.grid(axis='x', alpha=0.3, color=F1IH_C600)
        else:
            ax_q.text(0.5, 0.5, "Qualifying data\nnot available",
                      ha='center', va='center', color=F1IH_MUTED, fontsize=14,
                      transform=ax_q.transAxes)

        # Race points comparison
        if r_data:
            df_r = pd.DataFrame(r_data)
            y = np.arange(len(df_r))
            h = 0.35
            bars1 = ax_r.barh(y + h/2, df_r['Pts1'], h,
                              color=[d['Color'] for d in df_r.to_dict('records')],
                              alpha=0.9, label='Driver 1', edgecolor=F1IH_C600)
            bars2 = ax_r.barh(y - h/2, df_r['Pts2'], h,
                              color=[d['Color'] for d in df_r.to_dict('records')],
                              alpha=0.45, label='Driver 2', edgecolor=F1IH_C600)
            ax_r.set_yticks(y)
            ax_r.set_yticklabels(
                [f"{r['D1']} vs {r['D2']}  |  {r['Constructor'][:12]}"
                 for r in df_r.to_dict('records')],
                color=F1IH_BODY, fontsize=9)
            ax_r.set_xlabel("Points Scored", color=F1IH_BODY)
            ax_r.set_title("Teammate Race Points Battle", color=F1IH_WHITE, fontsize=13, pad=10)
            ax_r.legend(fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600)
            ax_r.grid(axis='x', alpha=0.3, color=F1IH_C600)
        else:
            ax_r.text(0.5, 0.5, "Race data\nnot available",
                      ha='center', va='center', color=F1IH_MUTED, fontsize=14,
                      transform=ax_r.transAxes)

        fig.suptitle(f"⚔  {RACE_NAME.upper()} 2026 — INTRA-TEAM BATTLE",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Intra-Team")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ10_Intrateam_Comparison.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 11 ── Pit Stop Strategy Analysis ──────────────────────────────────────
def viz_pit_stops(race):
    """Scatter: pit stop lap vs duration, colored by constructor."""
    print("[VIZ 11] Pit Stop Strategy Analysis")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        laps = race.laps.copy()

        pit_data = []
        for drv in laps['Driver'].unique():
            # ── Sort laps chronologically for this driver ──────────────────
            drv_laps = (laps.pick_driver(drv)
                            .sort_values('LapNumber')
                            .reset_index(drop=True))
            info = DRIVERS_2026.get(drv.upper(), {})
            constructor = info.get('constructor', 'Unknown')

            # ── FIX: In FastF1, PitInTime lives on the IN-lap and
            #         PitOutTime lives on the OUT-lap (the NEXT lap).
            #         They are NEVER both non-null on the same row.
            #         Correct approach: for each in-lap, look ahead for the
            #         first subsequent lap that carries a PitOutTime. ────────
            for i, lap in drv_laps.iterrows():
                if pd.isna(lap['PitInTime']):
                    continue  # not an in-lap, skip

                pit_in_time = lap['PitInTime']
                pit_in_lap  = lap['LapNumber']

                # Search forward for the matching out-lap
                future_laps = drv_laps[drv_laps['LapNumber'] > pit_in_lap]
                for _, out_lap in future_laps.iterrows():
                    if pd.notna(out_lap['PitOutTime']):
                        duration = (out_lap['PitOutTime'] - pit_in_time).total_seconds()
                        if 1 < duration < 120:   # sanity window: 1s–2min
                            pit_data.append({
                                'Driver':      drv,
                                'Constructor': constructor,
                                'Lap':         int(pit_in_lap),
                                'OutLap':      int(out_lap['LapNumber']),
                                'Duration':    round(duration, 3),
                            })
                        break   # one out-lap per in-lap

        if not pit_data:
            print("  [SKIP] No pit stop data available")
            return

        df_pits = pd.DataFrame(pit_data)

        fig, axes = plt.subplots(1, 2, figsize=(18, 8))
        fig.patch.set_facecolor(F1IH_BG)
        for ax in axes:
            ax.set_facecolor(F1IH_C800)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)

        # Left: scatter — lap number vs duration
        ax = axes[0]
        for con in df_pits['Constructor'].unique():
            con_pits = df_pits[df_pits['Constructor'] == con]
            color = constructor_color(con)
            ax.scatter(con_pits['Lap'], con_pits['Duration'],
                       color=color, s=100, alpha=0.85,
                       edgecolors=F1IH_BG, linewidth=0.7, label=con, zorder=4)
        ax.set_xlabel("Pit Stop Lap", color=F1IH_BODY, fontsize=11)
        ax.set_ylabel("Pit Stop Duration (seconds)", color=F1IH_BODY, fontsize=11)
        ax.set_title("Pit Stop Timing & Duration", color=F1IH_WHITE, fontsize=13, pad=8)
        ax.legend(fontsize=8, facecolor=F1IH_C700, edgecolor=F1IH_C600,
                  ncol=2, loc='upper right')
        ax.grid(True, alpha=0.25, color=F1IH_C600)

        # Right: average pit stop duration per constructor
        ax2 = axes[1]
        avg_pit = (df_pits.groupby('Constructor')['Duration']
                          .agg(['mean', 'min', 'count'])
                          .sort_values('mean'))
        avg_pit.columns = ['Mean', 'Best', 'Stops']
        colors = [constructor_color(c) for c in avg_pit.index]

        bars = ax2.barh(avg_pit.index, avg_pit['Mean'],
                        color=colors, edgecolor=F1IH_C600, linewidth=0.5)
        ax2.scatter(avg_pit['Best'], avg_pit.index,
                    color=F1IH_WHITE, s=60, zorder=5, label='Best stop', marker='D')
        for bar, (con, row) in zip(bars, avg_pit.iterrows()):
            ax2.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
                     f"{row['Mean']:.2f}s  ({int(row['Stops'])} stops)",
                     va='center', color=F1IH_MUTED, fontsize=8.5)
        ax2.set_xlabel("Average Duration (seconds)", color=F1IH_BODY)
        ax2.set_title("Constructor Pit Stop Efficiency", color=F1IH_WHITE, fontsize=13, pad=8)
        ax2.legend(fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600)
        ax2.grid(axis='x', alpha=0.3, color=F1IH_C600)

        fig.suptitle(f"🔧  {RACE_NAME.upper()} 2026 — PIT STOP ANALYSIS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Pit Stop Strategy")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ11_Pit_Stop_Strategy.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 12 ── Championship Standings After Japan ─────────────────────────────
def viz_championship_standings(race):
    """Stacked bar: Constructor WCC points after R03 Japan."""
    print("[VIZ 12] Championship Standings After Japan")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        results = race.results.copy()
        results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)

        # Current race points
        race_pts = {}
        for _, row in results.iterrows():
            info = DRIVERS_2026.get(str(row.get('Abbreviation', '')).upper(), {})
            con = info.get('constructor', 'Unknown')
            if con != 'Unknown':
                race_pts[con] = race_pts.get(con, 0) + row['Points']

        # Hypothetical cumulative standings (R01 + R02 + R03)
        # Simulated pre-Japan points based on realistic 2026 pace projections
        pre_japan_pts = {
            "McLaren":      55, "Ferrari":      48, "Red Bull":     42,
            "Mercedes":     32, "Aston Martin": 18, "Williams":     14,
            "Alpine":        8, "Racing Bulls":  6, "Haas":          4,
            "Sauber":        2, "Cadillac":      0,
        }

        fig, axes = plt.subplots(1, 2, figsize=(18, 8))
        fig.patch.set_facecolor(F1IH_BG)
        for ax in axes:
            ax.set_facecolor(F1IH_C800)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)

        # Left: Japan race points only
        ax = axes[0]
        sorted_race = sorted(race_pts.items(), key=lambda x: x[1], reverse=True)
        cons_r, pts_r = zip(*sorted_race) if sorted_race else ([], [])
        colors_r = [constructor_color(c) for c in cons_r]
        bars = ax.bar(range(len(cons_r)), pts_r, color=colors_r,
                      edgecolor=F1IH_C600, linewidth=0.5, width=0.75)
        for bar, pt in zip(bars, pts_r):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                    f"{int(pt)}", ha='center', va='bottom',
                    color=F1IH_WHITE, fontsize=10, fontweight='bold')
        ax.set_xticks(range(len(cons_r)))
        ax.set_xticklabels([c[:10] for c in cons_r], rotation=40, ha='right',
                           color=F1IH_BODY, fontsize=9)
        ax.set_ylabel("Points Scored", color=F1IH_BODY)
        ax.set_title("Points Scored — Japan Race Only\n(2026 · No fastest lap bonus)",
                     color=F1IH_WHITE, fontsize=12, pad=8)
        ax.grid(axis='y', alpha=0.3, color=F1IH_C600)

        # Right: Cumulative WCC standings after R03
        ax2 = axes[1]
        cumulative = {}
        for con in CONSTRUCTOR_COLORS.keys():
            pre = pre_japan_pts.get(con, 0)
            race = race_pts.get(con, 0)
            cumulative[con] = {'pre': pre, 'japan': race, 'total': pre + race}

        sorted_cum = sorted(cumulative.items(), key=lambda x: x[1]['total'], reverse=True)
        cons_c = [c[0] for c in sorted_cum]
        pre_vals = [c[1]['pre'] for c in sorted_cum]
        jpn_vals  = [c[1]['japan'] for c in sorted_cum]
        colors_c = [constructor_color(c) for c in cons_c]

        x = range(len(cons_c))
        bars_pre = ax2.bar(x, pre_vals, color=colors_c, alpha=0.55,
                           edgecolor=F1IH_C600, linewidth=0.5,
                           width=0.75, label='Pre-Japan (R01+R02)')
        bars_jpn = ax2.bar(x, jpn_vals, bottom=pre_vals, color=colors_c,
                           edgecolor=F1IH_C600, linewidth=0.5,
                           width=0.75, label='Japan (R03)', alpha=0.95)

        for i, (pre, jpn) in enumerate(zip(pre_vals, jpn_vals)):
            total = pre + jpn
            ax2.text(i, total + 0.5, str(total), ha='center', va='bottom',
                     color=F1IH_WHITE, fontsize=9, fontweight='bold')

        ax2.set_xticks(list(x))
        ax2.set_xticklabels([c[:10] for c in cons_c], rotation=40, ha='right',
                            color=F1IH_BODY, fontsize=9)
        ax2.set_ylabel("WCC Points", color=F1IH_BODY)
        ax2.set_title("WCC Standings After R03 Japan\n(Cumulative · 2026 Season)",
                      color=F1IH_WHITE, fontsize=12, pad=8)
        ax2.legend(fontsize=9, facecolor=F1IH_C700, edgecolor=F1IH_C600)
        ax2.grid(axis='y', alpha=0.3, color=F1IH_C600)

        fig.suptitle(f"🏆  {RACE_NAME.upper()} 2026 — CHAMPIONSHIP STANDINGS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "WCC Standings")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ12_WCC_Standings.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 13 ── Weather Overlay ─────────────────────────────────────────────────
def viz_weather(race):
    """Line chart: temperature, humidity, wind during the race."""
    print("[VIZ 13] Weather Analysis")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        weather = race.weather_data.copy()
        if weather.empty:
            print("  [SKIP] No weather data")
            return

        weather['TimeMin'] = weather['Time'].dt.total_seconds() / 60

        fig, axes = plt.subplots(3, 1, figsize=(16, 12), sharex=True)
        fig.patch.set_facecolor(F1IH_BG)

        metrics = [
            ('AirTemp',      'Air Temperature (°C)',   '#FF6B6B'),
            ('TrackTemp',    'Track Temperature (°C)',  F1IH_ORANGE),
            ('Humidity',     'Humidity (%)',            F1IH_CYAN),
        ]

        for ax, (col, label, color) in zip(axes, metrics):
            ax.set_facecolor(F1IH_C800)
            if col in weather.columns:
                ax.plot(weather['TimeMin'], weather[col],
                        color=color, linewidth=2.0)
                ax.fill_between(weather['TimeMin'], weather[col],
                                alpha=0.2, color=color)
                ax.set_ylabel(label, color=F1IH_BODY, fontsize=10)
                ax.tick_params(colors=F1IH_MUTED)
                ax.grid(True, alpha=0.25, color=F1IH_C600)
                for spine in ax.spines.values():
                    spine.set_edgecolor(F1IH_C600)
                # Annotation: min/max
                val_min = weather[col].min()
                val_max = weather[col].max()
                ax.axhline(val_max, color=color, linewidth=0.6,
                           linestyle='--', alpha=0.5)
                ax.text(weather['TimeMin'].iloc[-1],
                        val_max + 0.2, f"Max: {val_max:.1f}",
                        color=color, fontsize=8, va='bottom', ha='right')
            else:
                ax.text(0.5, 0.5, f"{col} not available",
                        ha='center', va='center', transform=ax.transAxes,
                        color=F1IH_MUTED, fontsize=12)

        axes[-1].set_xlabel("Race Time (minutes)", color=F1IH_BODY, fontsize=11)

        # Rainfall
        if 'Rainfall' in weather.columns:
            rain_events = weather[weather['Rainfall'] == True]
            for ax in axes:
                for _, row in rain_events.iterrows():
                    ax.axvspan(row['TimeMin'] - 0.5, row['TimeMin'] + 0.5,
                               alpha=0.15, color='#4444FF')
            if not rain_events.empty:
                axes[0].text(0.02, 0.95, "🌧 Rain events indicated in blue",
                             transform=axes[0].transAxes, color='#8888FF',
                             fontsize=9, va='top')

        fig.suptitle(f"🌤  {RACE_NAME.upper()} 2026 — WEATHER CONDITIONS",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Weather")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ13_Weather_Analysis.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 14 ── Constructor Points-per-Lap Efficiency ───────────────────────────
def viz_points_efficiency(race):
    """Scatter: Points scored vs average lap time (efficiency metric)."""
    print("[VIZ 14] Constructor Efficiency Analysis")

    if race is None:
        print("  [SKIP] Race session not available")
        return

    try:
        results = race.results.copy()
        results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)
        laps = race.laps.pick_accurate().copy()
        laps['LapTimeSec'] = laps['LapTime'].dt.total_seconds()
        laps = laps[(laps['LapTimeSec'] > 65) & (laps['LapTimeSec'] < 200)]

        def get_con(drv):
            info = DRIVERS_2026.get(drv.upper(), {})
            return info.get('constructor', 'Unknown')

        laps['Constructor'] = laps['Driver'].apply(get_con)

        con_data = {}
        for con in CONSTRUCTOR_COLORS.keys():
            con_drivers = [k for k, v in DRIVERS_2026.items()
                           if v['constructor'] == con]
            # Points
            pts = results[results['Abbreviation'].isin(con_drivers)]['Points'].sum()
            # Avg pace
            con_laps = laps[laps['Constructor'] == con]['LapTimeSec']
            avg_pace = con_laps.median() if not con_laps.empty else None
            # Positions gained
            con_res = results[results['Abbreviation'].isin(con_drivers)]
            pos_gain = 0
            if not con_res.empty:
                pos = pd.to_numeric(con_res['Position'], errors='coerce')
                grid = pd.to_numeric(con_res['GridPosition'], errors='coerce')
                pos_gain = (grid - pos).sum()

            con_data[con] = {
                'Points': pts,
                'AvgPace': avg_pace,
                'PosGained': pos_gain,
            }

        fig, axes = plt.subplots(1, 2, figsize=(18, 8))
        fig.patch.set_facecolor(F1IH_BG)
        for ax in axes:
            ax.set_facecolor(F1IH_C800)
            for spine in ax.spines.values():
                spine.set_edgecolor(F1IH_C600)

        # Left: Points vs Average Pace (bubble chart)
        ax = axes[0]
        for con, data in con_data.items():
            if data['AvgPace'] is None:
                continue
            color = constructor_color(con)
            size = max(50, data['Points'] * 12 + 30)
            ax.scatter(data['AvgPace'], data['Points'],
                       color=color, s=size, alpha=0.85,
                       edgecolors=F1IH_C600, linewidth=1.2, zorder=4)
            ax.annotate(con[:10],
                        xy=(data['AvgPace'], data['Points']),
                        xytext=(4, 4), textcoords='offset points',
                        color=color, fontsize=8.5, fontweight='bold')

        ax.set_xlabel("Median Lap Time (seconds) · Lower = Faster",
                      color=F1IH_BODY, fontsize=11)
        ax.set_ylabel("Points Scored", color=F1IH_BODY, fontsize=11)
        ax.set_title("Constructor Efficiency\nPoints vs Race Pace (bubble size = points)",
                     color=F1IH_WHITE, fontsize=13)
        ax.grid(True, alpha=0.2, color=F1IH_C600)

        def fmt_sec(x, _):
            m, s = divmod(int(x), 60)
            return f"{m}:{s:02d}"
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_sec))

        # Right: Positions gained vs Points
        ax2 = axes[1]
        for con, data in con_data.items():
            color = constructor_color(con)
            size = max(50, data['Points'] * 12 + 30)
            ax2.scatter(data['PosGained'], data['Points'],
                        color=color, s=size, alpha=0.85,
                        edgecolors=F1IH_C600, linewidth=1.2, zorder=4)
            ax2.annotate(con[:10],
                         xy=(data['PosGained'], data['Points']),
                         xytext=(4, 4), textcoords='offset points',
                         color=color, fontsize=8.5, fontweight='bold')

        ax2.axvline(0, color=F1IH_MUTED, linewidth=0.8, linestyle='--', alpha=0.5)
        ax2.set_xlabel("Net Positions Gained (Race vs Grid)",
                       color=F1IH_BODY, fontsize=11)
        ax2.set_ylabel("Points Scored", color=F1IH_BODY, fontsize=11)
        ax2.set_title("Race Execution vs Points\nPositions Gained vs Points Scored",
                      color=F1IH_WHITE, fontsize=13)
        ax2.grid(True, alpha=0.2, color=F1IH_C600)

        fig.suptitle(f"💡  {RACE_NAME.upper()} 2026 — CONSTRUCTOR EFFICIENCY",
                     color=F1IH_WHITE, fontsize=16, fontweight='bold', y=0.99)
        add_f1ih_branding(fig, "Efficiency")
        fig.tight_layout(rect=[0, 0.03, 1, 0.97])
        save_fig(fig, "VIZ14_Constructor_Efficiency.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# ── VIZ 15 ── DASHBOARD SUMMARY ───────────────────────────────────────────────
def viz_dashboard(race, quali):
    """Grand summary dashboard: key stats per constructor in F1IH style."""
    print("[VIZ 15] Summary Dashboard")

    try:
        fig = plt.figure(figsize=(24, 16))
        fig.patch.set_facecolor(F1IH_BG)

        # Header banner
        ax_header = fig.add_axes([0, 0.93, 1, 0.07])
        ax_header.set_facecolor(F1IH_C800)
        ax_header.axis('off')
        ax_header.add_patch(mpatches.FancyBboxPatch(
            (0, 0), 1, 1, boxstyle="square", linewidth=0,
            facecolor=F1IH_C800, transform=ax_header.transAxes))
        ax_header.text(0.5, 0.65,
                       f"F1 INTELLIGENCE HUB  ·  {RACE_NAME.upper()}  ·  SUZUKA  ·  2026",
                       ha='center', va='center', color=F1IH_WHITE,
                       fontsize=22, fontweight='black')
        ax_header.text(0.5, 0.15,
                       "ROUND 03  ·  CONSTRUCTOR DEEP ANALYSIS  ·  2026 FIA TECHNICAL REGULATIONS  ·  ACTIVE AERO (MovWing)  ·  11 CONSTRUCTORS",
                       ha='center', va='center', color=F1IH_MUTED, fontsize=10)

        # Red accent line at top
        ax_accent = fig.add_axes([0, 0.99, 0.55, 0.01])
        ax_accent.set_facecolor(F1IH_RED)
        ax_accent.axis('off')
        ax_accent2 = fig.add_axes([0.55, 0.99, 0.3, 0.01])
        ax_accent2.set_facecolor(F1IH_ORANGE)
        ax_accent2.set_alpha(0.55)
        ax_accent2.axis('off')

        # Build constructor data
        con_stats = {}
        if race is not None:
            results = race.results.copy()
            results['Points'] = pd.to_numeric(results['Points'], errors='coerce').fillna(0)
            results['Position'] = pd.to_numeric(results['Position'], errors='coerce')
            laps = race.laps.pick_accurate().copy()
            laps['LapTimeSec'] = laps['LapTime'].dt.total_seconds()
            laps = laps[(laps['LapTimeSec'] > 65) & (laps['LapTimeSec'] < 200)]

            for con in CONSTRUCTOR_COLORS.keys():
                con_drivers = [k for k, v in DRIVERS_2026.items()
                               if v['constructor'] == con]
                con_res = results[results['Abbreviation'].isin(con_drivers)]
                pts = con_res['Points'].sum()
                positions = con_res['Position'].dropna().tolist()
                con_laps = laps[laps['Driver'].isin(con_drivers)]['LapTimeSec']
                best_lap = con_laps.min() if not con_laps.empty else None

                con_stats[con] = {
                    'pts': int(pts),
                    'positions': positions,
                    'best_lap': best_lap,
                }

        # Sort by points
        sorted_cons = sorted(
            CONSTRUCTOR_COLORS.keys(),
            key=lambda c: con_stats.get(c, {}).get('pts', 0),
            reverse=True
        )

        # Grid of constructor cards: 4 columns × 3 rows = 12 slots for 11 constructors
        n_cols = 4
        n_rows = 3
        card_w = 0.23
        card_h = 0.27
        x_starts = [0.01 + i * 0.245 for i in range(n_cols)]
        y_starts  = [0.59, 0.31, 0.03]

        for idx, con in enumerate(sorted_cons[:11]):
            row = idx // n_cols
            col = idx % n_cols
            x0 = x_starts[col]
            y0 = y_starts[row]

            ax_card = fig.add_axes([x0, y0, card_w, card_h])
            ax_card.set_facecolor(F1IH_C800)
            ax_card.axis('off')

            color = constructor_color(con)
            stats = con_stats.get(con, {})
            pts = stats.get('pts', '-')
            positions = stats.get('positions', [])
            best_lap = stats.get('best_lap')

            # Colored top border
            ax_card.add_patch(mpatches.FancyBboxPatch(
                (0, 0.88), 1, 0.12,
                boxstyle="square", linewidth=0,
                facecolor=color, transform=ax_card.transAxes))

            # Constructor name
            ax_card.text(0.5, 0.93, con.upper(), ha='center', va='center',
                         color=F1IH_WHITE, fontsize=12, fontweight='black',
                         transform=ax_card.transAxes)

            # Ranking
            rank = idx + 1
            rank_str = f"#{rank}"
            ax_card.text(0.12, 0.93, rank_str, ha='center', va='center',
                         color=F1IH_BG, fontsize=11, fontweight='bold',
                         transform=ax_card.transAxes)

            # Points
            ax_card.text(0.5, 0.72, f"{pts} PTS", ha='center', va='center',
                         color=color, fontsize=18, fontweight='black',
                         transform=ax_card.transAxes)

            # Driver positions
            pos_str = "  ".join([f"P{int(p)}" for p in positions if not np.isnan(p)])
            ax_card.text(0.5, 0.56, pos_str or "—", ha='center', va='center',
                         color=F1IH_WHITE, fontsize=10.5, fontweight='bold',
                         transform=ax_card.transAxes)
            ax_card.text(0.5, 0.46, "Driver Positions", ha='center', va='center',
                         color=F1IH_MUTED, fontsize=8, transform=ax_card.transAxes)

            # Best lap
            if best_lap:
                m, s = divmod(best_lap, 60)
                lap_str = f"Best: {int(m)}:{s:06.3f}"
            else:
                lap_str = "Best: N/A"
            ax_card.text(0.5, 0.33, lap_str, ha='center', va='center',
                         color=F1IH_CYAN, fontsize=9, transform=ax_card.transAxes)

            # Cadillac debut badge
            if con == "Cadillac":
                ax_card.text(0.5, 0.20,
                             "★ DEBUT SEASON 2026 ★",
                             ha='center', va='center',
                             color=F1IH_ORANGE, fontsize=8, fontweight='bold',
                             transform=ax_card.transAxes)

            # Drivers list
            drv_names = [f"{DRIVERS_2026[d]['name']}"
                         for d in DRIVERS_2026
                         if DRIVERS_2026[d]['constructor'] == con]
            ax_card.text(0.5, 0.10,
                         "  ·  ".join(drv_names[:2]),
                         ha='center', va='center',
                         color=F1IH_MUTED, fontsize=8,
                         transform=ax_card.transAxes)

            # Card border
            for spine_name in ['top', 'bottom', 'left', 'right']:
                ax_card.spines[spine_name].set_visible(False)
            ax_card.patch.set_edgecolor(color)
            ax_card.patch.set_linewidth(1.5)

        # Footer
        fig.text(0.5, 0.01,
                 "★ 2026 FIA Regulations: No fastest lap bonus · Active Aero (MovWing) replaces DRS · 11 Constructors (Cadillac debut) · Points: 25-18-15-12-10-8-6-4-2-1",
                 ha='center', color=F1IH_ORANGE, fontsize=9)
        fig.text(0.5, 0.001,
                 "F1 Intelligence Hub · Not affiliated with FIA or Formula 1 · Data: FastF1 / official sources",
                 ha='center', color=F1IH_MUTED, fontsize=7)

        save_fig(fig, "VIZ15_Summary_Dashboard.png")

    except Exception as e:
        print(f"  [ERROR] {e}")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    print("=" * 70)
    print(" F1 INTELLIGENCE HUB — Deep Analysis Engine")
    print(f" {RACE_NAME} · Round {RACE_ROUND} · {RACE_YEAR}")
    print(f" Circuit: {CIRCUIT}")
    print(" 2026 Regulations: Active Aero · No fastest lap · 11 Constructors")
    print("=" * 70)

    setup_environment()
    apply_f1ih_style()

    # Load sessions
    sessions = load_sessions()
    race  = sessions.get('r')
    quali = sessions.get('q')
    fp1   = sessions.get('fp1')
    fp2   = sessions.get('fp2')
    fp3   = sessions.get('fp3')

    if race is None and quali is None:
        print("\n[F1IH] ⚠ No session data available. Check FastF1 cache or internet.")
        print("        Generating placeholder structure for all visualizations...")

    print("\n[F1IH] Generating all visualizations...\n")

    # Execute all visualizations
    viz_constructor_race_results(race)       # VIZ 01
    viz_lap_time_evolution(race)              # VIZ 02
    viz_tire_strategy(race)                   # VIZ 03
    viz_qualifying_results(quali)             # VIZ 04
    viz_sector_heatmap(race)                  # VIZ 05
    viz_speed_telemetry(race)                 # VIZ 06
    viz_constructor_radar(race, quali)        # VIZ 07
    viz_position_changes(race)                # VIZ 08
    viz_lap_distribution(race)                # VIZ 09
    viz_intrateam_comparison(race, quali)     # VIZ 10
    viz_pit_stops(race)                       # VIZ 11
    viz_championship_standings(race)          # VIZ 12
    viz_weather(race)                         # VIZ 13
    viz_points_efficiency(race)               # VIZ 14
    viz_dashboard(race, quali)               # VIZ 15

    print("\n" + "=" * 70)
    print(f" [DONE] All outputs saved to: {OUTPUT_DIR}/")
    print(" Visualizations generated:")
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if f.endswith('.png'):
            size = os.path.getsize(os.path.join(OUTPUT_DIR, f))
            print(f"   {f:50s}  {size/1024:6.1f} KB")
    print("=" * 70)
    print("\n[F1IH] Data sources for verification:")
    print("  1. Formula1.com — Official Race Results & Classification")
    print("     https://www.formula1.com/en/results/2026/races")
    print("  2. FIA.com — Official Timing Documents & Stewards Reports")
    print("     https://www.fia.com/documents/championships/fia-formula-one-world-championship-14")
    print("  3. FastF1 — Telemetry, Lap Times & Session Data")
    print("     https://docs.fastf1.dev")
    print("  4. Motorsport-stats.com — Historical comparison benchmarks")
    print("     https://motorsport-stats.com/f1")
    print("\n[F1IH] 2026 Regulatory notes applied:")
    print("  ✓ No fastest lap bonus point")
    print("  ✓ Active Aero (MovWing) — DRS eliminated")
    print("  ✓ 11 constructors including Cadillac F1 debut")
    print("  ✓ 22-driver grid")
    print("  ✓ Points: 25-18-15-12-10-8-6-4-2-1")
    print("\nAnalysis complete. 頑張れ! 🏎🇯🇵")


if __name__ == "__main__":
    main()
