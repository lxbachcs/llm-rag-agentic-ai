"""Shared figure style for the book's matplotlib figures.

The palette mirrors the TikZ colours defined in book/preamble.tex so that
diagrams and plots read as one system. Figures are drawn at the book's text
width (5.9 in) so that 8.5-9 pt labels appear at their true size in print.
"""
from pathlib import Path
import shutil, subprocess

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

TEXT_WIDTH = 5.9  # inches; 7.5 in paper minus two 0.8 in margins

# Muted, print-friendly palette (same hex values as book/preamble.tex).
INK = '#2B2F36'
MUTED = '#6B7079'
GRID = '#E4E6EA'
BLUE = '#3B5B7E'
BLUE_LIGHT = '#E3EAF2'
TEAL = '#3F7F73'
TEAL_LIGHT = '#E1EFEB'
OCHRE = '#B5832F'
OCHRE_LIGHT = '#F6ECD8'
BRICK = '#A44A3F'
BRICK_LIGHT = '#F4E1DD'
PLUM = '#6C5B7B'
PLUM_LIGHT = '#ECE7F0'
GRAY = '#9AA0A8'
GRAY_LIGHT = '#EEEFF1'

CATEGORICAL = [BLUE, OCHRE, TEAL, BRICK, PLUM, GRAY]
# Three ordered shades of the primary hue, light to dark.
BLUE_RAMP = ['#A9BDD3', '#6A8AAE', '#2E4A69']
SEQUENTIAL = LinearSegmentedColormap.from_list(
    'book_blue', ['#FFFFFF', '#DCE5EF', '#9FB4CC', '#5C7EA3', '#2E4A69'])


def _latin_modern():
    """Register Latin Modern from the TeX installation when available."""
    kpsewhich = shutil.which('kpsewhich')
    if not kpsewhich:
        return False
    names = ['lmroman10-regular.otf', 'lmroman10-bold.otf', 'lmroman10-italic.otf']
    found = False
    for name in names:
        try:
            path = subprocess.run([kpsewhich, name], capture_output=True,
                                  text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            path = ''
        if path and Path(path).exists():
            font_manager.fontManager.addfont(path)
            found = True
    return found


def apply():
    """Apply the book style to matplotlib's global settings."""
    serif = ['Latin Modern Roman', 'CMU Serif', 'STIX Two Text', 'DejaVu Serif']
    _latin_modern()
    plt.rcParams.update({
        'font.family': 'serif', 'font.serif': serif, 'mathtext.fontset': 'cm',
        'font.size': 9, 'axes.titlesize': 9.5, 'axes.labelsize': 9,
        'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 8.5,
        'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 8,
        'text.color': INK, 'axes.labelcolor': INK, 'axes.edgecolor': MUTED,
        'xtick.color': MUTED, 'ytick.color': MUTED,
        'xtick.labelcolor': INK, 'ytick.labelcolor': INK,
        'axes.linewidth': 0.7, 'xtick.major.width': 0.7, 'ytick.major.width': 0.7,
        'xtick.major.size': 3, 'ytick.major.size': 3,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
        'axes.axisbelow': True, 'axes.prop_cycle': plt.cycler(color=CATEGORICAL),
        'lines.linewidth': 1.8, 'lines.markersize': 5,
        'legend.frameon': False, 'legend.handlelength': 1.6,
        'figure.dpi': 150, 'savefig.dpi': 300, 'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.03, 'pdf.fonttype': 3,
    })


def save(fig, path):
    """Save a PDF figure with a fixed creation date for reproducible bytes."""
    fig.savefig(path, metadata={'CreationDate': None, 'Creator': None})
    plt.close(fig)
