"""
MEC3075F - Part 2: Acquisition and Management of Solar Resource Data
This script downloads solar and weather data for all selected sites 
using the Open-Meteo API and implements caching for efficiency.
"""

from pathlib import Path
import pandas as pd
from fetch_openmeteo_day import fetch_openmeteo_day


tilt = 31.5          # Panel tilt angle from Inputs_System sheet
azimuth = 172.0       # Panel azimuth 

# summer and winter dates

summer_date = "2024-02-24"     
winter_date = "2024-07-10"    



# Set up folder paths

base_dir = Path(__file__).parent        #current folder
cache_dir = base_dir / "cache"          # Folder (cache) to store downloaded data

# Create cache folder safely 

if not cache_dir.exists():
    cache_dir.mkdir()

print(f"Cache folder ready: {cache_dir}\n")



# Loads sites from the sites.csv file task 1

def load_sites(file_path: str = "sites.csv") -> pd.DataFrame:

    df = pd.read_csv(file_path)
    
    # Clean column names
    df.columns = [col.strip() for col in df.columns]

    # Fix decimal separator: Replace comma (,) with period (.) in numeric columns
    numeric_columns = ['Latitude', 'Longitude']
    for col in numeric_columns:
        print()
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace(',', '.').astype(float)
          
    
    print(f"Loaded {len(df)} sites for data acquisition.\n")
    print(df)
    return df

# create a unique filename for each site and date
# So I think the file was being cached once and then the wrapper api was never called again cause such a file already exists in the directory. Shit happens...
def get_cache_filename(site_id: str, date_str: str, lat: float, lon: float) -> Path:
    file_name =cache_dir / f"{site_id}_{date_str}_tilt{int(tilt)}_az{int(azimuth)}_{round(lat,3)}_{round(lon,3)}.csv"
    return file_name


# Task 5 , validates data to check if downloaded data is reasonable
def validate_data(df: pd.DataFrame, site_name: str, date_str: str) -> bool:

    if df is None or len(df) == 0:
        print(f"No data returned for {site_name} on {date_str}")
        return False

# Task 2 and Task 3, fetch data for one site on a specific day 
#if data already exists, it loads from file instead of calling API

def fetch_site_day(site: pd.Series, date_str: str, day_type: str):
 
    site_id = str(site.get('Site_ID', 'Unknown')).strip()
    site_name = str(site.get('Name', 'Unknown'))
    
    cache_file = get_cache_filename(site_id, date_str, float(site.get['Latitude']), float(site.get['Longitude'])) # creating the filename (made it get lat and lon cause what are chances these 2 match?
    
    # Check if we already have this data saved in cache
    # Yea we can safely do this now...
    if cache_file.exists():
        print(f"Loaded from cache  {site_id} | {date_str} , ({day_type})")
        df = pd.read_csv(cache_file)
    else:
        # If not in cache fetch from API
        print(f"Fetching from API : {site_id} ({site_name}) | {date_str} ({day_type})")
        try:
            df = fetch_openmeteo_day(
                tilt=tilt,
                azimuth=azimuth,
                latitude=float(site['Latitude']),
                longitude=float(site['Longitude']),
                date_start_str=date_str,
                date_end_str=date_str
            )
            
            # Save to cache 
            df.to_csv(cache_file, index=False)
            print(f"Saved to cache: {cache_file.name}")
            
        except Exception as excpt:
            print(f"ERROR from fetching data for {site_id} on {date_str}: {excpt}")

            return None
    

    validate_data(df, site_name, date_str) 

    # Add useful metadata columns
    df = df.copy()
    df['site_id'] = site_id
    df['site_name'] = site_name
    df['day_type'] = day_type      # "summer" or "winter"
    df['date'] = date_str
    
    return df

    
def main():
    """Main function that runs the entire Part 2 workflow"""
    print("=== MEC3075F Part 2 - Solar Resource Data Acquisition ===\n")
    
    # Step 1: Load sites from CSV
    sites = load_sites()
    
    if len(sites) == 0:
        print("No sites found. Check your sites.csv file.")
        return
    
    all_data = []
    
    # Step 2: Loop through each site and fetch summer + winter data
    for _, site in sites.iterrows():

        # Fetch summer day data
        df_summer = fetch_site_day(site, summer_date, "summer")
        if df_summer is not None:
            all_data.append(df_summer)
        
        # Fetch winter day data
        df_winter = fetch_site_day(site, winter_date, "winter")
        if df_winter is not None:
            all_data.append(df_winter)
    
    # Step 3: Combine all data and save
    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        combined_df.to_csv(base_dir / "all_sites_combined_data.csv", index=False)
        
        print(f"\n Part 2 Completed Successfully!")
        print(f" Total records downloaded: {len(combined_df):,}")
        print(f" Cache folder: {cache_dir}")
        print(f" Combined file saved: all_sites_combined_data.csv")
    else:
        print("\n No data was successfully retrieved.")


if __name__ == "__main__":
    main()
