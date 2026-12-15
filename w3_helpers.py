"""Plot and table helpers for ELEN90077 Workshop 3 (2027).

The simulation code is in the notebook. This file only draws the figures and builds the tables
from the simulation results, so the notebook stays short. Students do not need to edit it.
The notebook calls configure() once with its settings (days, penetrations, limits, networks).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent / 'outputs'

# Settings, given by the notebook through configure()
DAYS = {}
SEASONS = []
PENETRATIONS = []
PROFILES = []
NETWORKS = {}
V_UPPER = V_LOWER = None
count_non_compliant = None

# Display settings
PHASE_COLOURS = {'test': {1: '#c0201f', 2: 'black', 3: '#1f5fbf'},     # as in Figure 1 (topology)
                 '4f': {1: '#c0201f', 2: '#45b345', 3: '#1f5fbf'}}     # as in Figure 2 (A red, B green, C blue)
PHASE_LABELS = {'test': {1: 'phase 1', 2: 'phase 2', 3: 'phase 3'},
                '4f': {1: 'phase 1 (A)', 2: 'phase 2 (B)', 3: 'phase 3 (C)'}}
PV_COLOURS = ['#257de0', '#f47230', '#00b894']                         # profile 0, 1, 2
PV_STYLES = ['-', '--', ':']
PEN_COLOURS = ['#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e']   # 0% (light) to 100% (dark)
V_YLIM = (0.92, 1.14)


def configure(days, penetrations, profiles, networks, v_upper, v_lower, non_compliant):
    """Receive the workshop settings and the counting rule from the notebook."""
    global DAYS, SEASONS, PENETRATIONS, PROFILES, NETWORKS, V_UPPER, V_LOWER, count_non_compliant
    DAYS, SEASONS = dict(days), list(days)
    PENETRATIONS, PROFILES, NETWORKS = list(penetrations), list(profiles), networks
    V_UPPER, V_LOWER, count_non_compliant = v_upper, v_lower, non_compliant


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def hhmm(t):
    """Time of half-hour index t (start of the half-hour) as hh:mm."""
    return f'{t // 2:02d}:{30 * (t % 2):02d}'


def save_table(df, name, index=True):
    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_DIR / f'{name}.csv', index=index)


def save_figure(fig, name):
    OUT_DIR.mkdir(exist_ok=True)
    fig.savefig(OUT_DIR / f'{name}.png', dpi=150, bbox_inches='tight')


def _time_axis(ax, every=4):
    ax.set_xticks(range(0, 48, every))
    ax.set_xticklabels([hhmm(t) for t in range(0, 48, every)], rotation=60, fontsize=8)
    ax.set_xlim(0, 47)
    ax.grid(alpha=0.3)


# ----------------------------------------------------------------------------
# Tables
# ----------------------------------------------------------------------------
def pv_count_table(n_customers):
    """Number of customers with PV at each penetration, round(N x penetration / 100)."""
    rows = []
    for network, n in n_customers.items():
        row = {'Network': f"{NETWORKS[network]['label']} ({n} customers)"}
        row.update({f'{p}%': round(n * p / 100) for p in PENETRATIONS})
        rows.append(row)
    return pd.DataFrame(rows).set_index('Network')


def load_summary_table(house, ids):
    """Total demand of the customers given by the load profile indices ids, on each season day."""
    rows = []
    for season in SEASONS:
        total = house[ids, DAYS[season], :].sum(axis=0)
        t = int(total.argmax())
        rows.append({'Season': season, 'start_day': DAYS[season],
                     'Daily energy, all customers (kWh)': round(float(total.sum() * 0.5), 3),
                     'Peak total demand (kW)': round(float(total.max()), 3), 'Time of peak': hhmm(t)})
    return pd.DataFrame(rows).set_index('Season')


def pv_customers_table(results, network='test', season='Summer', k=0):
    """PV customers at each penetration, as customer numbers in the order picked (the same for every day)."""
    rows = []
    for p in PENETRATIONS:
        nums = [int(c.lower().split('_')[-1]) for c in results[(network, season, k, p)]['pv']]
        rows.append({'Penetration': f'{p}%', 'Customers with PV': len(nums),
                     'Customer numbers (order picked)': ', '.join(map(str, nums)) if nums else '-'})
    return pd.DataFrame(rows).set_index('Penetration')


def worst_case_table(results, pv):
    """Peak output, daily energy and highest customer voltage at 100% (Test LV circuit) per season and profile."""
    rows = []
    for season in SEASONS:
        vmax = {k: results[('test', season, k, 100)]['V'].max() for k in PROFILES}
        worst = max(vmax, key=vmax.get)
        for k in PROFILES:
            prof = pv[season][k]
            rows.append({'Season': season, 'PV profile': k,
                         'Peak output (pu)': round(float(prof.max()), 3),
                         'Daily energy (kWh per kW)': round(float(prof.sum() * 0.5), 3),
                         'Highest voltage at 100% (pu)': round(float(vmax[k]), 3),
                         'Worst case': 'yes' if k == worst else ''})
    return pd.DataFrame(rows).set_index(['Season', 'PV profile'])


def worst_profiles(results):
    """Worst-case PV profile per season (highest customer voltage at 100%, Test LV circuit)."""
    return {s: max(PROFILES, key=lambda k: results[('test', s, k, 100)]['V'].max()) for s in SEASONS}


def non_compliance_table(results, network, worst):
    rows = []
    for season in NETWORKS[network]['seasons']:
        k = worst[season]
        row = {'Season': season, 'PV profile': k}
        row.update({f'{p}%': count_non_compliant(results[(network, season, k, p)]['V']) for p in PENETRATIONS})
        rows.append(row)
    return pd.DataFrame(rows).set_index('Season')


def voltage_range_tables(results, network, worst):
    """Lowest and highest customer voltage of the day (pu), per season and penetration (worst-case profile)."""
    low, high = [], []
    for season in NETWORKS[network]['seasons']:
        k = worst[season]
        lo = {'Season': season, 'PV profile': k}
        hi = {'Season': season, 'PV profile': k}
        for p in PENETRATIONS:
            V = results[(network, season, k, p)]['V']
            lo[f'{p}%'] = round(float(V.min()), 3)
            hi[f'{p}%'] = round(float(V.max()), 3)
        low.append(lo)
        high.append(hi)
    return pd.DataFrame(low).set_index('Season'), pd.DataFrame(high).set_index('Season')


def customer_max_table(results, network, season, k, customers=(1, 31)):
    rows = []
    for c in customers:
        row = {'Customer': f'Customer {c}'}
        row.update({f'{p}%': round(float(results[(network, season, k, p)]['V'][c - 1].max()), 3)
                    for p in PENETRATIONS})
        rows.append(row)
    return pd.DataFrame(rows).set_index('Customer')


def transformer_peak(res, s_rated):
    """Highest |S| of the day, |sum P + j sum Q|, its time, P and Q totals at that time and the utilisation."""
    p_tot = res['P'].sum(axis=0)
    q_tot = res['Q'].sum(axis=0)
    s_tot = np.abs(p_tot + 1j * q_tot)
    t = int(s_tot.argmax())
    return dict(s=float(s_tot[t]), t=t, p=float(p_tot[t]), q=float(q_tot[t]), util=float(s_tot[t] / s_rated * 100))


def transformer_table(results, network, worst, pens=(20, 100)):
    s_rated = NETWORKS[network]['s_rated']
    rows = []
    for season in NETWORKS[network]['seasons']:
        k = worst[season]
        for p in pens:
            pk = transformer_peak(results[(network, season, k, p)], s_rated)
            rows.append({'Season': season, 'PV profile': k, 'Penetration': f'{p}%',
                         'Highest |S| (kVA)': round(pk['s'], 3), 'Time': hhmm(pk['t']),
                         'P total (kW)': round(pk['p'], 3), 'Q total (kvar)': round(pk['q'], 3),
                         f'Utilisation (% of {s_rated:.0f} kVA)': round(pk['util'], 3)})
    return pd.DataFrame(rows).set_index(['Season', 'PV profile', 'Penetration'])


def phase_power_table(results, network, worst, t=26, pens=(20, 100)):
    """Transformer P per phase at half-hour t (26 = 13:00)."""
    rows = []
    for season in NETWORKS[network]['seasons']:
        k = worst[season]
        for p in pens:
            P = results[(network, season, k, p)]['P'][:, t]
            rows.append({'Season': season, 'PV profile': k, 'Penetration': f'{p}%',
                         'P phase 1 (kW)': round(float(P[0]), 3), 'P phase 2 (kW)': round(float(P[1]), 3),
                         'P phase 3 (kW)': round(float(P[2]), 3), 'P total (kW)': round(float(P.sum()), 3)})
    return pd.DataFrame(rows).set_index(['Season', 'PV profile', 'Penetration'])


# ----------------------------------------------------------------------------
# Plots
# ----------------------------------------------------------------------------
def plot_load_profiles(house, ids):
    """Load profiles (kW) of the customers given by the load profile indices ids, on each season day."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharey=True)
    for ax, season in zip(axes.flat, SEASONS):
        for rp in ids:
            ax.plot(house[rp, DAYS[season], :], lw=0.8)
        ax.set_title(f'{season} day (start_day = {DAYS[season]})')
        ax.set_ylabel('Active power (kW)')
        ax.set_xlabel('Time (hh:mm)')
        _time_axis(ax)
    fig.suptitle(f'Load profiles of the {len(ids)} customers, Test LV circuit')
    fig.tight_layout()
    return fig


def plot_pv_profiles(pv):
    """The three normalised PV profiles of each season."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharey=True)
    for ax, season in zip(axes.flat, SEASONS):
        for k in PROFILES:
            ax.plot(pv[season][k], color=PV_COLOURS[k], ls=PV_STYLES[k], lw=2, label=f'profile {k}')
        ax.set_title(f'{season} PV profiles')
        ax.set_ylabel('Normalised PV output (pu)')
        ax.set_xlabel('Time (hh:mm)')
        ax.legend()
        _time_axis(ax)
    fig.suptitle('Normalised PV profiles per season')
    fig.tight_layout()
    return fig


def plot_voltages(results, network, season, k, phases):
    """Voltage of every customer over the day, one panel per PV penetration. Lines coloured by phase."""
    label = NETWORKS[network]['label']
    colours, names = PHASE_COLOURS[network], PHASE_LABELS[network]
    fig, axes = plt.subplots(2, 3, figsize=(14, 7), sharex=True, sharey=True)
    for ax, pen in zip(axes.flat, PENETRATIONS):
        res = results[(network, season, k, pen)]
        for i in range(res['V'].shape[0]):
            ax.plot(res['V'][i], color=colours.get(phases[i], 'grey'), lw=0.8, alpha=0.7)
        ax.axhline(V_UPPER, color='k', ls='--', lw=1)
        ax.axhline(V_LOWER, color='k', ls='--', lw=1)
        ax.set_ylim(*V_YLIM)
        ax.set_title(f'{pen}% PV: {count_non_compliant(res["V"])} non-compliant')
        _time_axis(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel('Voltage (pu)')
    for ax in axes[1, :]:
        ax.set_xlabel('Time (hh:mm)')
    handles = [plt.Line2D([], [], color=c, label=names[p]) for p, c in colours.items()]
    handles.append(plt.Line2D([], [], color='k', ls='--', label=f'limits {V_LOWER:.2f} and {V_UPPER:.2f} pu'))
    fig.legend(handles=handles, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.03))
    fig.suptitle(f'{label}: customer voltages, {season} day (start_day = {DAYS[season]}), PV profile {k}')
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def plot_customers(results, network, season, k, customers=(1, 31), distances=None):
    """Voltage of two customers over the day, one line per PV penetration, same y axis."""
    label = NETWORKS[network]['label']
    fig, axes = plt.subplots(1, len(customers), figsize=(13, 4.5), sharey=True)
    for ax, c in zip(axes, customers):
        for col, pen in zip(PEN_COLOURS, PENETRATIONS):
            ax.plot(results[(network, season, k, pen)]['V'][c - 1], color=col, lw=1.5, label=f'{pen}%')
        ax.axhline(V_UPPER, color='k', ls='--', lw=1)
        title = f'Customer {c}'
        if distances is not None:
            title += f' ({distances[c]:.0f} m from the transformer)'
        ax.set_title(title)
        ax.set_xlabel('Time (hh:mm)')
        _time_axis(ax)
    axes[0].set_ylabel('Voltage (pu)')
    axes[-1].legend(title='PV penetration', fontsize=8)
    fig.suptitle(f'{label}: customers {customers[0]} and {customers[1]}, {season} day, PV profile {k}')
    fig.tight_layout()
    return fig


def plot_transformer(results, network, season, k, pens=(20, 100)):
    """Transformer P and Q per phase over the day (positive = towards the customers)."""
    label = NETWORKS[network]['label']
    colours, names = PHASE_COLOURS[network], PHASE_LABELS[network]
    fig, axes = plt.subplots(len(pens), 2, figsize=(13, 3.6 * len(pens)), sharex=True, sharey='col')
    for row, pen in zip(axes, pens):
        res = results[(network, season, k, pen)]
        for j, (quantity, unit) in enumerate([('P', 'kW'), ('Q', 'kvar')]):
            ax = row[j]
            for ph in range(3):
                ax.plot(res[quantity][ph], color=colours[ph + 1], lw=2, label=names[ph + 1])
            ax.axhline(0, color='grey', lw=1)
            ax.set_title(f'{quantity} per phase, {pen}% PV')
            ax.set_ylabel(f'{quantity} ({unit})')
            _time_axis(ax)
            ax.legend(fontsize=8)
    for ax in axes[-1]:
        ax.set_xlabel('Time (hh:mm)')
    fig.suptitle(f'{label}: transformer power, {season} day, PV profile {k} (positive = towards the customers)')
    fig.tight_layout()
    return fig
