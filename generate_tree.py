import os
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================
BASE_DIR = "/nfs/grad/directory_mockup/data"

STATIONS = ["tbl", "bnd"]
YEARS = ["2023", "2024"]

# Use a dictionary to map specific formats to specific measurements
# If a measurement doesn't use sub-formats, leave its list empty: []
# If it uses one default (like NetCDF), you could do: ["netcdf"]
L1B_MEASUREMENTS = {
    "Broadband": ["netcdf", "bsrn", "surfrad"],
    "Spectral": ["format1","format2"],      # No format subdirectories, goes straight to Year
    "Ceilometer": ["format1", "format2"]     # No format subdirectories, goes straight to Year
}

# Define the products for L2
L2_PRODUCTS = ["AOD", "RadFlux", "QC_Rad"]
L2_Formats = ["netcdf", "csv", "json"]

# Define the output products for L3
L3_PRODUCTS = ["Monthly_Climatology", "Yearly_Climatology"]
L3_FORMATS = ["netcdf", "csv", "json"]

# Define categories for L4
L4_CATEGORIES = ["internal", "external"]
L4_Formats = ["netcdf", "csv", "json"]

# ==========================================
# README DEFINITIONS
# ==========================================
LEVEL_READMES = {
    "L0_raw": """# Level 0: Raw Data
**Definition:** Unprocessed, high-frequency electrical signals recorded directly from the ground sensors (e.g., millivolts, resistance). Data is immutable and serves as the absolute baseline.
**Hierarchy:** `L0_raw / [Station] / [Year]`
*No archive folder is used here because raw data is never versioned or overwritten.*
""",

    "L1a_calibrated": """# Level 1a: Calibrated Data
**Definition:** Raw signals from L0 converted into physical radiometric units (W/m²). Instrument-specific calibration coefficients and temperature dependencies have been applied.
**Hierarchy:** `L1a_calibrated / [Station] / [Year]`
""",

    "L1b_qced": """# Level 1b: Quality-Controlled (QCed) Data
**Definition:** Calibrated data from L1a that has been passed through automated quality control algorithms. Values are flagged for physical limits and closure tests.
**Hierarchy:** 
- For Broadband: `L1b_qced / [Station] / Broadband / [Format] / [Year]`
- For Others: `L1b_qced / [Station] / [Measurement] / [Year]`
""",

    "L2_derived": """# Level 2: Post-Processing & Value-Added Products
**Definition:** Derived physical products calculated from the QCed Level 1b datastreams. This includes specialized post-processing algorithms like Aerosol Optical Depth (AOD) and advanced Radiative Flux (RadFlux) modeling.
**Hierarchy:** `L2_derived / [Station] / [Product] / [Year]`
""",

    "L3_products": """# Level 3: Finalized Data Products
**Definition:** Highly processed, gap-filled, and temporally aggregated datasets intended for end-users, modelers, and climatological studies. 
**Hierarchy:** `L3_products / [Product] / [Station]`
*Note: The hierarchy flips at this level to group data primarily by the climatological product rather than the station.*
""",

    "L4_models": """# Level 4: Model & External Model Data
**Definition:** An operational placeholder for data output from internal predictive models, machine learning applications, and ingestion of external datasets (e.g., NWP forecasts, satellite reanalysis).
**Hierarchy:** `L4_models / [Category] / [Station] / [Year]`
*Note: This level is currently a placeholder for future development.*
"""
}

# ==========================================
# GENERATION LOGIC
# ==========================================
def build_skeleton():
    paths_to_create = []

    for station in STATIONS:
        # L3 Products 
        for product in L3_PRODUCTS:
            for format in L3_FORMATS:
                paths_to_create.append(f"L3_products/{station}/{product}/{format}/2026/.archive")

        for year in YEARS:
            # L0 Raw 
            paths_to_create.append(f"L0_raw/{station}/{year}")
            
            # L1a Calibrated
            paths_to_create.append(f"L1a_calibrated/{station}/{year}/.archive")
            
            # L1b QCed 
            for meas, formats in L1B_MEASUREMENTS.items():
                if formats: 
                    # If formats exist (e.g., Broadband), generate the extra format tier
                    for fmt in formats:
                        paths_to_create.append(f"L1b_qced/{station}/{meas}/{fmt}/{year}/.archive")
                else:
                    # If the list is empty (e.g., Spectral), skip the format tier entirely
                    paths_to_create.append(f"L1b_qced/{station}/{meas}/{year}/.archive")
                
            # L2 Derived
            for l2_prod in L2_PRODUCTS:
                for format in L2_Formats:
                    paths_to_create.append(f"L2_derived/{station}/{l2_prod}/{format}/{year}/.archive")

            # L4 Models
            for l4_cat in L4_CATEGORIES:
                for format in L4_Formats:
                    paths_to_create.append(f"L4_models/{l4_cat}/{station}/{format}/{year}/.archive")

    # Execute directory creation
    for relative_path in paths_to_create:
        full_path = Path(BASE_DIR) / relative_path
        
        full_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize a changelog file next to the .archive folders
        if ".archive" in full_path.parts:
            changelog_path = full_path.parent / "changelog.csv"
            if not changelog_path.exists():
                with open(changelog_path, 'w') as f:
                    f.write("Date,Filename,Version,Change_Description\n")

    # Execute README creation
    for level, readme_content in LEVEL_READMES.items():
        readme_path = Path(BASE_DIR) / level / "README.md"
        if not readme_path.exists():
            with open(readme_path, 'w') as f:
                f.write(readme_content)
            print(f"Created README: {readme_path}")

if __name__ == "__main__":
    print(f"Initializing directory skeleton at: {BASE_DIR}...\n")
    build_skeleton()
    print("\nSkeleton generation complete.")