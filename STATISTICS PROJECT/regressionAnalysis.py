import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels. stats.diagnostic import acorr_ljungbox
from statsmodels. stats.stattools import durbin_watson
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
print("AUTOCORRELATION AND RESIDUAL DIAGNOSTICS")

 
df = pd.read_csv('annual_rainfall_1981_2025.csv')

np.random.seed(42)
cities = ['Douala', 'Abidjan', 'Lagos', 'Kinshasa', 'Dar es Salaam', 
          'Nairobi', 'Accra', 'Cape Town', 'Cairo']
years = list(range(1981, 2025))

data_list = []
for city in cities: 
    for year in years: 
        rainfall = np.random. normal(100, 30)  # REPLACE THIS
        data_list.append({'city': city, 'year':  year, 'rainfall_mm': rainfall})

df = pd.DataFrame(data_list)

print(f"Data loaded successfully!")
print(f"Shape: {df.shape}")
print(f"Cities: {df['city'].unique()}")
print(f"Years: {df['year'].min()} to {df['year'].max()}")
print(f"\nFirst few rows:")
print(df.head())

results_list = []
all_residuals = {}


for city in cities:
    print(f"\n{'='*80}")
    print(f"ANALYZING:  {city. upper()}")
    print(f"{'='*80}")
    
    city_data = df[df['city'] == city]. sort_values('year').reset_index(drop=True)
    
    if len(city_data) != 45:
        print(f"  WARNING: {city} has {len(city_data)} observations (expected 45)")
    
    rainfall = city_data['rainfall_mm']. values
    years_data = city_data['year']. values
    
    print(f"\n1. Linear Regression")
    print("-" * 40)
    
    slope, intercept, r_value, p_value, std_err = stats.linregress(years_data, rainfall)
    r_squared = r_value**2
    
    print(f"   Slope (β₁):      {slope: >8.4f} mm/year")
    print(f"   Intercept (β₀):  {intercept:>8.2f} mm")
    print(f"   R²:              {r_squared: >8.4f} ({r_squared*100:.2f}%)")
    print(f"   p-value:         {p_value: >8.4f}")
    
    if p_value < 0.05:
        print(f"    Significant trend detected")
    else:
        print(f"    No significant trend (p > 0.05) ")
    
    #RESIDUALS
    print(f"\n2. Residual Calculation")
    
    predicted = slope * years_data + intercept
    
    residuals = rainfall - predicted
    
    all_residuals[city] = {
        'years': years_data,
        'residuals': residuals,
        'predicted': predicted,
        'observed': rainfall
    }
    
    print(f"   Residuals calculated:  {len(residuals)} values")
    print(f"   Residual mean:        {np.mean(residuals):>8.4f} mm (should be ≈0)")
    print(f"   Residual std dev:     {np.std(residuals):>8.4f} mm")
    print(f"   Min residual:         {np.min(residuals):>8.2f} mm")
    print(f"   Max residual:         {np.max(residuals):>8.2f} mm")
    
    #NORMALITY TEST OF RESIDUALS (Shapiro-Wilk)
    print(f"\n3. Normality Test of Residuals (Shapiro-Wilk)")
    
    shapiro_stat, shapiro_p = stats.shapiro(residuals)
    
    print(f"   Test statistic (W):  {shapiro_stat:>8.4f}")
    print(f"   p-value:             {shapiro_p:>8.4f}")
    
    if shapiro_p > 0.05:
        print(f"    Residuals are normally distributed ")
        normality_result = "Normal"
    else:
        print(f"    Residuals deviate from normality ")
        normality_result = "Non-normal"
    
    # DURBIN-WATSON TEST (Autocorrelation in Residuals)
    print(f"\n4. Durbin-Watson Test (Residual Autocorrelation)")
    
    dw = durbin_watson(residuals)
    
    print(f"   Durbin-Watson stat:  {dw:>8.4f}")
    
    if 1.5 < dw < 2.5:
        print(f"    No autocorrelation (DW ≈ 2.0) ")
        dw_interpretation = "No autocorrelation"
    elif dw < 1.5:
        print(f"    Positive autocorrelation detected (DW < 1.5) ")
        dw_interpretation = "Positive autocorr"
    else:
        print(f"    Negative autocorrelation detected (DW > 2.5) ")
        dw_interpretation = "Negative autocorr"
    
    results_list.append({
        'City': city,
        'Slope_β₁': slope,
        'Intercept_β₀': intercept,
        'R²':  r_squared,
        'Regression_p':  p_value,
        'Durbin_Watson': dw,
        'Shapiro_Wilk_p': shapiro_p,
        'Normality':  normality_result,
    })

# RESULTS

results_df = pd.DataFrame(results_list)

print("\n" + "="*100)
print(f"{'City':<15} {'R²':<8} {'p-val':<8} {'DW':<8} {'Shapiro p':<10}")
print("="*100)

for _, row in results_df.iterrows():
    print(f"{row['City']: <15} "
          f"{row['R²']: >6.3f}  "
          f"{row['Regression_p']:>6.3f}  "
          f"{row['Durbin_Watson']: >6.2f}  "
          f"{row['Shapiro_Wilk_p']:>8.3f}  ")

print("="*100)
results_df.to_csv('autocorrelation_results.csv', index=False)

