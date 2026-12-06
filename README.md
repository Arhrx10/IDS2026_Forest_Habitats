# IDS2026 Forest Habitats

**Authors:** Sander Ahi, Andreas Rey Hõim,  Alessio Fumanti.

## Motivation and goal

Estonia's Natura 2000 forest monitoring plots need efficient ways to identify habitat types. This project combines field monitoring observations with Sentinel-1/2 summer raster indices to test whether a Random Forest can predict ten forest habitat codes. Current project creates a simple baseline prediction model that evaluates the predictive power of Sentinel 1 and 2 indices in simplified manner.

## Repository contents

- `Method.md` - workflow and project limitations
- `data_preparation_1.ipynb` - cleaning and preparing monitoring plots
- `raster_data_extraction_2.ipynb` - extracting 22 mean/median raster summaries
- `data_preparation_3.ipynb` - spatial grouping and train/test split
- `data_preparation_3b.ipynb` - fold creation and testing
- `random_forest_model_4_vrs2.ipynb` - baseline and Random Forest modeling with cross-validation workflow
- `graph_creation_5.ipynb` - creating graphs for the poster
- `original/` - some of the original spatial data and metadata. Larger datasets were not added to Github
- `working/` - prepared GeoPackages and model-ready outputs
- `final/` - modelling outputs as pkl, joblib and gpkg files

## Reproduce

1. Use a Python environment with `geopandas`, `rasterio`, `pandas`, `numpy`, `scikit-learn`, and `matplotlib`.
2. Run `data_preparation_1.ipynb`, `raster_data_extraction_2.ipynb`, `data_preparation_3.ipynb` and `data_preparation_3b.ipynb` in that order.
3. Run `random_forest_model_4_vrs2.ipynb` to do hyperparameter testing and make final pipeline for the best model.

## AI disclaimer

ChatGPT and Github Copilot Pro was used in different parts of the project:
1. To generate ideas and possible parameters for the spatial folding and hyperparameter testing logic.
2. As a programming aid for more complicated syntax creation and bug fixing.
3. For creating metadata files for different output layers.
4. Text editing and translation. 

Project's goal, research steps, methodical choices, chosen datasets, finalised scripts, model training and evaluation are authored and validated by group members. Different outputs of artificial intelligence were not used as unchecked fact source or as an independent source/author. Every part of the code generated with the help of AI were reviewed by team members, code was modified for the purpose of the project and tested for reproducability.
