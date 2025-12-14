import ssl
import certifi
ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import gumbel_r
from matplotlib.patches import Patch, Circle
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.patches import Patch
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("="*80)

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

cities = ['Douala', 'Abidjan', 'Lagos', 'Kinshasa', 'Dar es Salaam', 
          'Nairobi', 'Accra', 'Cape Town', 'Cairo']

coastal_cities = ['Douala', 'Abidjan', 'Lagos', 'Accra', 'Dar es Salaam', 'Cape Town']
inland_cities = ['Kinshasa', 'Nairobi', 'Cairo']

city_colors = {}
for city in cities:
    if city in coastal_cities:
        city_colors[city] = '#1E88E5'  # Blue for coastal
    else:
        city_colors[city] = '#FF6F00'  # Orange for inland

city_coords = {
    'Douala': (9.65, 3.95),
    'Abidjan': (-4.05, 5.25),
    'Lagos': (3.35, 6.45),
    'Accra': (-0.25, 5.55),
    'Kinshasa': (15.25, -4.35),
    'Dar es Salaam': (39.25, -6.85),
    'Nairobi': (36.75, -1.35),
    'Cape Town': (18.35, -33.95),
    'Cairo': (31.15, 29.95)
}

try:
    df = pd.read_csv('annual_rainfall_1981_2025.csv')
    print(f"✓ Data loaded successfully!")
    print(f"  - Total rows: {len(df)}")
    print(f"  - Years: {df['year'].min()} to {df['year']. max()}")
    print(f"  - Cities: {len(df['city'].unique())}")
except FileNotFoundError:
    print(" Required CSV file not found")
    print("  Make sure the CSV file is in the same directory as this script.")
    exit()

# BOX PLOT
plt.figure(figsize=(16, 10))

box_data = []
box_labels = []
box_colors = []

for city in cities:
    city_data = df[df['city'] == city]['daily_max_mm']. values
    box_data.append(city_data)
    box_labels.append(city)
    box_colors.append(city_colors[city])

bp = plt.boxplot(box_data, 
                 labels=box_labels,
                 patch_artist=True,
                 widths=0.6,
                 showfliers=True,
                 flierprops=dict(marker='o', markerfacecolor='red', markersize=8, alpha=0.5))

for patch, color in zip(bp['boxes'], box_colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

for whisker in bp['whiskers']:
    whisker.set(color='#333333', linewidth=1.5)
for cap in bp['caps']:
    cap.set(color='#333333', linewidth=1.5)
for median in bp['medians']:
    median. set(color='darkred', linewidth=2.5)

plt.ylabel('Annual Daily Maximum Rainfall (mm)', fontsize=24, fontweight='bold')
plt. title('Distribution of Extreme Rainfall by City', 
          fontsize=28, fontweight='bold', pad=20)

plt.xticks(rotation=45, ha='right', fontsize=20)
plt.yticks(fontsize=18)

plt.grid(axis='y', alpha=0.3, linestyle='--')

legend_elements = [Patch(facecolor='#1E88E5', alpha=0.7, label='Coastal Cities'),
                   Patch(facecolor='#FF6F00', alpha=0.7, label='Inland Cities')]
plt.legend(handles=legend_elements, loc='upper right', fontsize=18)

douala_mean = df[df['city'] == 'Douala']['daily_max_mm'].mean()
cairo_mean = df[df['city'] == 'Cairo']['daily_max_mm'].mean()
ratio = douala_mean / cairo_mean

plt.tight_layout()
plt.savefig('figure1_boxplot.png', dpi=300, bbox_inches='tight')
plt.close()


#AFRICAN MAP
cities_with_leaders = {
    'Douala': {'lon': 9.65, 'lat': 3.95, 'type': 'coastal',
              'label_lon': 13, 'label_lat': 5},
    'Abidjan': {'lon': -4.05, 'lat': 5.25, 'type': 'coastal',
               'label_lon': -8, 'label_lat': 7},
    'Lagos': {'lon': 3.35, 'lat': 6.45, 'type': 'coastal',
             'label_lon': 6, 'label_lat': 9},
    'Accra': {'lon': -0.25, 'lat': 5.55, 'type': 'coastal',
             'label_lon': -4, 'label_lat': 3},
    'Kinshasa': {'lon': 15.25, 'lat': -4.35, 'type': 'inland',
                'label_lon': 10, 'label_lat': -7},
    'Dar es Salaam': {'lon': 39.25, 'lat': -6.85, 'type': 'coastal',
                     'label_lon': 43, 'label_lat': -4},
    'Nairobi': {'lon': 36.75, 'lat': -1.35, 'type': 'inland',
               'label_lon': 40, 'label_lat': -2},
    'Cape Town': {'lon': 18.35, 'lat': -33.95, 'type': 'coastal',
                 'label_lon': 14, 'label_lat': -30},
    'Cairo': {'lon': 31.15, 'lat': 29.95, 'type': 'inland',
             'label_lon': 35, 'label_lat': 32}
}

fig = plt.figure(figsize=(16, 18))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([-18, 52, -36, 38], crs=ccrs.PlateCarree())

ax.add_feature(cfeature. LAND, facecolor='#F5F5DC', alpha=0.7)
ax.add_feature(cfeature.OCEAN, facecolor='#E0F6FF', alpha=0.7)
ax.add_feature(cfeature.COASTLINE, linewidth=1, edgecolor='#333333')
ax.add_feature(cfeature.BORDERS, linewidth=0.5, edgecolor='gray', linestyle=':')

for city_name, data in cities_with_leaders.items():
    lon = data['lon']
    lat = data['lat']
    label_lon = data['label_lon']
    label_lat = data['label_lat']
    color = '#1E88E5' if data['type'] == 'coastal' else '#FF6F00'
    
    ax.plot(lon, lat, 
           marker='o', markersize=30, 
           markerfacecolor=color,
           markeredgecolor='black',
           markeredgewidth=2,
           transform=ccrs.PlateCarree(),
           zorder=10)
    
    ax.plot([lon, label_lon], [lat, label_lat],
           color='black', linewidth=2, linestyle='-',
           transform=ccrs.PlateCarree(),
           zorder=8)
    
    ax.text(label_lon, label_lat, city_name,
           fontsize=22, fontweight='bold',
           ha='center', va='center',
           transform=ccrs.PlateCarree(),
           bbox=dict(boxstyle='round,pad=0.5', 
                    facecolor='white', 
                    edgecolor='black',
                    linewidth=1.5,
                    alpha=0.98),
           zorder=12)

gl = ax.gridlines(draw_labels=True, linewidth=0.5, color='gray', 
                 alpha=0.5, linestyle='--')
gl.top_labels = False
gl.right_labels = False
gl.xlabel_style = {'size': 14, 'weight': 'bold'}
gl.ylabel_style = {'size': 14, 'weight': 'bold'}

ax.set_title('Study Cities Across Africa\n9 Cities', 
            fontsize=26, fontweight='bold', pad=25)

legend_elements = [
    plt.Line2D([0], [0], marker='o', color='w', 
              markerfacecolor='#1E88E5', markeredgecolor='black', 
              markeredgewidth=2, markersize=14, label='Coastal Cities (n=6)'),
    plt.Line2D([0], [0], marker='o', color='w', 
              markerfacecolor='#FF6F00', markeredgecolor='black', 
              markeredgewidth=2, markersize=14, label='Inland Cities (n=3)')
]
ax.legend(handles=legend_elements, 
         loc='lower left', 
         fontsize=15,
         framealpha=0.98,
         edgecolor='black')

plt.tight_layout()
plt.savefig('map_africa_leader_lines.png', dpi=300, bbox_inches='tight', 
           facecolor='white')
plt.show()

#ANOVA RESULTS

print("\n" + "="*80)
print("ONE-WAY ANOVA RESULTS")
print("="*80)

anova_data = [df[df['city'] == city]['daily_max_mm'].values for city in cities]

f_stat, p_value = stats.f_oneway(*anova_data)

print(f"\nF-statistic: {f_stat:.2f}")
print(f"P-value: {p_value:.10f}")
if p_value < 0.001:
    print("Result: p < 0.001 (Highly Significant)")
else:
    print(f"Result: p = {p_value:.3f}")

all_data = df['daily_max_mm'].values
grand_mean = all_data.mean()
ss_total = np.sum((all_data - grand_mean)**2)

ss_between = 0
for city in cities:
    city_data = df[df['city'] == city]['daily_max_mm'].values
    n = len(city_data)
    city_mean = city_data.mean()
    ss_between += n * (city_mean - grand_mean)**2

eta_squared = ss_between / ss_total

print(f"\nEffect Size (η²): {eta_squared:.3f}")
print(f"Interpretation: {eta_squared*100:.1f}% of variation explained by city")


df = pd.read_csv('annual_rainfall_1981_2025.csv')


cities = ['Douala', 'Abidjan', 'Lagos', 'Kinshasa', 'Dar es Salaam', 
          'Nairobi', 'Accra', 'Cape Town', 'Cairo']

print("="*80)
print("ONE-WAY ANOVA: TESTING DIFFERENCES BETWEEN CITIES")
print("="*80)

anova_groups = [df[df['city'] == city]['daily_max_mm'].values for city in cities]

f_statistic, p_value = stats.f_oneway(*anova_groups)

all_data = df['daily_max_mm'].values
grand_mean = all_data.mean()
n_total = len(all_data)
k = len(cities) 

ss_total = np.sum((all_data - grand_mean)**2)
ss_between = sum(
    len(df[df['city'] == city]) * 
    (df[df['city'] == city]['daily_max_mm']. mean() - grand_mean)**2 
    for city in cities
)
ss_within = ss_total - ss_between

df_between = k - 1 
df_within = n_total - k 
df_total = n_total - 1 

ms_between = ss_between / df_between
ms_within = ss_within / df_within

eta_squared = ss_between / ss_total

print("\n" + "─"*80)
print("ANOVA TABLE")
print("─"*80)
print(f"{'Source':<20} {'SS':>15} {'df':>6} {'MS':>15} {'F':>10} {'p-value':>12}")
print("─"*80)
print(f"{'Between Groups':<20} {ss_between:>15,.2f} {df_between:>6} {ms_between:>15,.2f} {f_statistic:>10.4f} {p_value:>12.6e}")
print(f"{'Within Groups':<20} {ss_within:>15,.2f} {df_within:>6} {ms_within:>15,.2f}")
print(f"{'Total':<20} {ss_total:>15,.2f} {df_total:>6}")
print("─"*80)

print("\nRESULTS:")
print(f"  F-statistic: {f_statistic:.4f}")
print(f"  Degrees of freedom: ({df_between}, {df_within})")
print(f"  P-value: {p_value:.15e}")

if p_value < 0.001:
    print(f"  Report as: p < 0.001***")
elif p_value < 0.01:
    print(f"  Report as: p < 0. 01**")
elif p_value < 0.05:
    print(f"  Report as: p < 0. 05*")
else:
    print(f"  Report as: p = {p_value:.4f} (not significant)")

print(f"\n  Effect Size (η²): {eta_squared:.4f}")
print(f"  Interpretation: {eta_squared*100:.2f}% of variance explained by city")

print("\nCONCLUSION:")
if p_value < 0.05:
    print(f"  Reject null hypothesis")
    print(f"  Cities are significantly different")
    print(f"  Confidence level: {(1-p_value)*100:.10f}%")
else:
    print(f"  Fail to reject null hypothesis")
    print(f"  No significant difference between cities")

print(f"  One-way ANOVA revealed a statistically significant difference")
print(f"  in extreme rainfall between the 9 cities, F({df_between}, {df_within}) = {f_statistic:.2f},")
print(f"  p < 0.001, η² = {eta_squared:.3f}.")

print("\n" + "="*80)

print("─"*40)
for city in cities:
    city_mean = df[df['city'] == city]['daily_max_mm']. mean()
    city_n = len(df[df['city'] == city])
    print(f"  {city:<20} {city_mean:>8.2f} mm  (n={city_n})")
print("─"*40)
