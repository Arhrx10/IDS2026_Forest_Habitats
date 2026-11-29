# IDS2026 Forest Habitats

**Authors:** Sander Ahi, Andreas Rey Hõim,  Alessio Fumanti.

## Motivation and goal

Estonia's Natura 2000 forest monitoring plots need efficient ways to identify habitat types. This project combines field monitoring observations with Sentinel-1/2 summer raster indices to test whether a Random Forest can predict ten forest habitat codes.

## Repository contents

- `Method.md` - workflow and project limitations
- `data_preparation_1.ipynb` - cleaning and preparing monitoring plots
- `raster_data_extraction_2.ipynb` - extracting 22 mean/median raster summaries
- `data_preparation_3.ipynb` - spatial grouping and train/test split
- `random_forest_model_4.ipynb` - baseline and Random Forest modeling
- `working/` - prepared GeoPackages and model-ready outputs
- `IDS2026_HW10.ipynb` - CRISP-DM homework answers

## Reproduce

1. Use a Python environment with `geopandas`, `rasterio`, `pandas`, `numpy`, `scikit-learn`, and `matplotlib`.
2. Run `data_preparation_1.ipynb`, `raster_data_extraction_2.ipynb`, and `data_preparation_3.ipynb` in that order.
3. Run `random_forest_model_4.ipynb` to fit the pipeline and evaluate it on the existing held-out spatial split.
4. Run the homework notebook with **Kernel > Restart & Run All**.
