**Main workflow**

**Input datasets**

detailed_monitoring_plots_2017_2026_est.csv – already filtered dataset queried and exported from this [link](https://kese.envir.ee/parameterValue1?parameter=N100003633&parameter=N100003427&parameter=N100005797&parameter=N100005419&parameter=N100005416&status=VALID&status=VERIFIED&status=EXCEPT&validFrom=Tue%20Jan%2001%202019%2000:00:00%20GMT%200200%20\(Ida-Euroopa%20standardaeg\)&validTo=Wed%20Oct%2014%202026%2000:00:00%20GMT%200300%20\(Ida-Euroopa%20suveaeg\)&program=PR0032) 7723 kb (Keskkonnaagentuur, 2026).

10 Sentinel-2 indices (NDVI, EVI, LAI, SAVI, FVC, GNDVI, NDWI, BSI, NDMI and alpha diversity) and one Sentinel-1 index (RVI) for spring, summer and autumn extracted from public catalogue https://metadata.geokuup.ee/stac/web/browse/catalog/estonia (Landscape Geoinformatics Lab, University of Tartu, n.d.).

**1\. Data preparation (data_preparation_1.ipynb)**

Forest habitat monitoring data from 2017–2026 were processed to create a spatial reference dataset. Steps were as follows:

1. Selected monitoring plots from the forest habitat monitoring program (20 m radius) and transformed indicator records into one row per plot.
2. Corrected coordinates, excluded conflicting habitat labels, and retained the latest observation at duplicate locations.
3.  Extracted Natura 2000 forest habitat codes, retained 10 forest habitat classes and the non-habitat class (0), and created 20 m radius circular polygons (coordinate system is EPSG:3301).
4.  Prepared and combined Natura 2000 inventory polygon datasets for potential future use. Only monitoring plots were used for the model.
5.  Retained observations from 2017 onward and assigned each plot a corresponding remote sensing year separately for spring, summer and autumn. For each season, the previous year's imagery was selected if the observation was made before or during the season (January–May for spring, January–August for summer and January–October for autumn). Otherwise the same year's imagery was selected. For observations in 2017, 2017 imagery was used for all seasons because earlier imagery products were not available. Remote sensing years were limited to 2025 because there is no 2026 data in Geokuup portal.
6.  Exported the prepared monitoring plots as GeoPackage files. The final reference dataset for raster data extraction contained 1561 monitoring plots with unique plot identifiers and three remote sensing year columns (rs_year_spring, rs_year_summer and rs_year_autumn).

**2\. Raster data extraction (raster_data_extraction_2.ipynb)**

Remote sensing variables were extracted from Geokuup portal (Landscape Geoinformatics Lab, University of Tartu) https://metadata.geokuup.ee/stac/web/browse/catalog/estonia, where links to cloud-optimized GeoTIFF datasets are available.

1.  Selected 10 Sentinel-2 indices (NDVI, EVI, LAI, SAVI, FVC, GNDVI, NDWI, BSI, NDMI and alpha diversity) and one Sentinel-1 index (RVI).
2. Used aggregated spring (April–May), summer (June–August) and autumn (September–October) raster products corresponding to each plot's assigned remote sensing year for each season. Used seasonal median raster products.
3.  Transformed monitoring plot geometries to the coordinate system of each raster and extracted raster pixels intersecting each 20 m radius monitoring plot using Rasterio, including boundary-touching pixels.
4.  Excluded NoData and non-finite values, and multiplied valid pixel values by 0.001 to restore the original scale.
5.  Calculated the mean, median and number of valid pixels separately for each index, season and monitoring plot. This resulted in 66 potential predictors (33 means and 33 medians) and 33 valid pixel count columns. Where no valid pixels were available, mean and median values were left missing and the pixel count was 0.
6.  Summarized missing values and median pixel counts for each index and season. Examined plots with missing autumn statistics separately, then exported the resulting spatial dataset with remote sensing predictors to GeoPackage format.

**3\. Spatial train-test split (data_preparation_3.ipynb)**

The script prepares forest habitat monitoring plots for machine learning by dividing observations into training and test sets. This script tries to solve spatial autocorrelation issue or at least shows one way to approach it.

1. Monitoring plots containing seasonal Sentinel-1 and Sentinel-2 indices and Natura 2000 habitat inventory polygons were read in. Selected 10 forest habitat types from the inventory dataset for further analysis.
2.  Joined monitoring plots with intersecting Natura inventory polygons, retaining polygon identifiers, habitat types and inventory dates. Where multiple overlapping inventory polygons intersected a plot, retained the polygon with the most recent inventory date (and highest sys_id if dates were the same). Plots without intersecting inventory polygons were also retained.
3.  Clustered monitoring plot centroids using DBSCAN with a 1 km distance threshold. Merged clusters connected through the same matched Natura inventory polygon to prevent observations associated with one polygon from being divided between training and test datasets. The initial 814 spatial groups were reduced to 806 groups.
4.  Generated 10000 candidate group-based splits using GroupShuffleSplit (random seed 42), targeting approximately 80% training and 20% test observations. Selected the split that minimized deviations from the target test proportion, differences from overall habitat type and summer remote sensing year proportions and the largest individual category differences between training and test datasets. Spring and autumn remote sensing years were not balanced separately. The selected split contained 1248 training and 313 test observations.
5.  Compared habitat type and summer remote sensing year distributions across training and test datasets. Verified that no final spatial group or matched Natura inventory polygon occurred in both datasets.
6.  Exported monitoring plot polygons with their original attributes, inventory information, spatial group identifiers and train/test labels to GeoPackage. Created an additional centroid layer and visualized the spatial distribution of training and test observations across Estonia.

Limitations: The 1 km clustering threshold has not been empirically validated against spatial autocorrelation. Class proportions are balanced approximately rather than guaranteed, and rare habitat types may have too few test observations for reliable class-specific accuracy assessment.

**3b Spatial cross-validation fold preparation (data_preparation_3b.ipynb)**

The script prepares spatially separated and balanced cross-validation folds within the existing training dataset while preserving the test dataset as is. This script and previous could be optimised further as one script.

1. Loaded monitoring plots containing Sentinel-1 and Sentinel-2 indices and existing train/test labels. Selected only training observations, leaving the test dataset unchanged.
2. Defined balancing criteria for four folds: at least 16 observations of each habitat class per fold and a maximum 10% deviation from the ideal fold size, habitat class counts and summer remote sensing year counts (these criteria could be analyzed further).
3. Examined the size and distribution of habitat types and summer remote sensing years in the original 644 training groups. Identified two groups eligible for subdivision because their observation count, habitat class count or year count exceeded the upper tolerance for a single fold and they cause imbalance between folds.
4. Tested the original groups first (1,000 m) and then applied DBSCAN with progressively smaller distance thresholds (900, 800, 750, 650 and 500 m). Only the groups identified for subdivision could be split. Other original groups and observations belonging to the same matched Natura inventory polygon were kept together.
5. Generated 300 candidate four-fold splits using StratifiedGroupKFold per distance threshold, stratifying by habitat type. Selected the valid split with the smallest maximum relative deviation from the balancing criteria, stopping the search if all tolerances were met. Improved the best solution by randomly moving entire groups between folds (up to 5,000 iterations, random seed 42), while maintaining at least 16 observations per habitat class (chosen based on smallest habitat type size in train set). The number of seeds was chosen by trial and error to limit computation time.
6. The selected threshold was 500 m. After improving the split, all balance tolerances were met, producing four nearly equal folds (313, 315, 311 and 309 observations). Maximum deviations in fold size, habitat class counts and summer remote sensing year counts were 0.96%, 9.09% and 7.41%, respectively. Two original groups were subdivided and assigned to multiple folds. Verified that no observations within 500 m belong to different folds, matched inventory polygons and other original groups remained intact, and the original test dataset was kept unchanged. There were 97 pairs of observations within 1 km that belonged to different folds.
7. Exported the updated monitoring dataset with cross-validation group identifiers (cv_group_id) and fold assignments (cv_fold) to GeoPackage (split_folds_v3). Test observations were assigned -1 in both columns. Exported an additional centroid layer for spatial visualization.

Limitations: Spatial autocorrelation was not analyzed thoroughly meaning it can still be present in the model. Ideally spatial autocorrelation effect distance should be measured on feature data, but it was not done here. The parameters chosen in current method are not ecologically validated distances. Spring and autumn remote sensing year distributions were not balanced separately.

**4. Random Forest habitat type model cross-validation and running the best model (random_forest_model_4_vrs2.ipynb)**

The script developed, optimised and evaluated Random Forest classification models to predict Natura 2000 forest habitat types using seasonal Sentinel-1 and Sentinel-2 remote sensing indices.

1. 1561 monitoring plots containing 11 remote sensing indices, represented by mean and median values for spring, summer and autumn (66 potential predictors), were read in. Previously established spatial training, validation and test subsets were retained. 18 observations with missing autumn predictor values were excluded from further model optimisation and final evaluation, leaving 1237 training and 306 test observations.
2. Random Forest models were trained and validated under two scenarios: including the non-habitat class (with_0 - 11 classes) and excluding it (without_0 - 10 classes). Both scenarios were validated using four spatial cross-validation folds and accuracy, balanced accuracy and macro F1 scores were compared.
3. The influence of using different seasonal composites and statistics as predictors was examined. Compared individual seasons, spring and summer combined, and all three seasons combined, using mean values, median values or both. Additional tests were performed to investigate whether including observations with missing autumn predictor values improves model performance when using spring and/or summer predictors. Using all three seasons generally resulted in better model performance and was selected for further hyperparameter optimisation. The choice of statistics was left for further testing.
4. The influence of the number of trees, tree depth, bootstrap sampling and minimum leaf size on model performance was examined. Tested between 25 and 1600 trees under four different model configurations, examined the distribution of tree depths with and without bootstrap sampling, and tested different minimum leaf sizes. Results were used to narrow down the hyperparameter search space.
5. HalvingRandomSearchCV was used to test 200 randomly selected parameter combinations per scenario. Compared three predictor sets (mean values, median values or both), tree depth, minimum leaf size, number of features considered at each split, bootstrap sampling and class weighting. The number of candidates was reduced from 200 to 67 and then to 23, while the number of trees was increased from 50 to 150 and then to 450. Used four predefined spatial validation folds and macro F1 as the optimisation metric. The number of candidates and trees was chosen based on computation time and does not guarantee finding the best possible parameter combination.
6. The five highest-performing configurations from the final search round per scenario were chosen and increasing numbers of trees (25–3200) were evaluated. Used warm_start to add trees to previously fitted models to reduce computation time. Applied early stopping when five consecutive increases failed to improve mean validation macro F1 by more than 0.0025 compared to the previous number of trees. These criteria were chosen to limit computation time.
7. The best-performing configuration for each scenario was selected based on mean cross-validation macro F1. The selected models used 400 trees and mean predictors (with_0 model - 33 predictors) and 600 trees with both mean and median predictors (without_0 model - 66 predictors). Both models used predictors from all three seasons. Mean validation macro F1 scores were 0.447 and 0.506, respectively. Both models were re-trained using complete training datasets (1237 and 1104 observations, respectively).
8. Both final models were evaluated on the previously excluded spatial hold-out test dataset (306 and 271 observations, respectively). Accuracy, balanced accuracy, macro F1, weighted F1, class-specific precision, recall and F1 scores, and confusion matrices were calculated. The resulting test macro F1 scores were 0.391 (with_0 model) and 0.478 (without_0 model). For each test observation class probabilities and prediction confidence were calculated.
9. For baseline comparison, random class predictions were generated 100 times for each scenario, assigning each observation a randomly selected habitat class with equal probability. Overall and class-specific performance metrics were calculated and compared against the Random Forest models.
10. Both trained models and their evaluation results were saved using Joblib and Pickle. Exported test observations with actual and predicted habitat classes, class probabilities and prediction confidence to GeoPackage format. Created additional centroid layers indicating whether individual predictions were correct and visualised their spatial distribution.
11. Predictor importance was examined using approximate SHAP values calculated for the independent test observations. Mean absolute SHAP values were calculated separately for each predictor and habitat class and averaged across habitat classes to assess overall predictor importance. Visualised the 20 most important predictors for each scenario. Summer LAI, EVI, SAVI and RVI were among the most important predictors in the with_0 model, while summer SAVI, EVI and RVI were among the most important predictors in the without_0 model.

Limitations: The models' performance should be treated as an initial baseline, especially for rare habitat classes. The relatively small number of observations limits the reliability of class-specific performance estimates. High training macro F1 scores compared to validation scores indicate potential overfitting. Hyperparameter optimisation was limited by computation time.

**Results and discussion**

Two different tested scenarios showed that including 0-habitats lower the model performance metrics ( F1=0.391 vs F1=0.478). Including 0-habitats in forest habitat modelling would be useful addition, because these forests habitats should be differentiated as well from Natura forest habitats.

In general wooded dunes (2180), western taiga / old natural forests (9010*), old broad-leaved forests (9020*), forests of slopes, screes and ravines (9180*) and bog woodland (91D0*) were predicted more accurately (F1>0.5 in one of the tested scenarios). These forests are a bit more distinctive because of their vegetation, vegetation sparsity or relief, but it can be seenm how using 0-habitats lowers the prediction in a big way. That could be either because 0-habitats are similar to actual habitats.

| Code | Habitat type (shortened) | Total samples | Test samples | Precision (with 0) | Recall (with 0) | F1 (with 0) | Precision (without 0) | Recall (without 0) | F1 (without 0) |
|------|--------------|--------------:|-------------:|-------------------:|----------------:|------------:|----------------------:|-------------------:|---------------:|
| 0 | No habitat type | 168 | 35 | 0.444 | 0.114 | 0.182 | – | – | – |
| 2180 | Wooded dunes | 98 | 21 | 0.519 | 0.667 | 0.583 | 0.600 | 0.571 | 0.585 |
| 9010* | Western taiga / old natural forests | 302 | 60 | 0.538 | 0.467 | 0.500 | 0.500 | 0.583 | 0.538 |
| 9020* | Old broad-leaved forests | 103 | 19 | 0.343 | 0.632 | 0.444 | 0.500 | 0.579 | 0.537 |
| 9050 | Herb-rich spruce forests | 132 | 24 | 0.250 | 0.250 | 0.250 | 0.333 | 0.292 | 0.311 |
| 9060 | Coniferous forests on eskers | 118 | 21 | 0.227 | 0.238 | 0.233 | 0.417 | 0.238 | 0.303 |
| 9080 | Deciduous swamp forests | 178 | 38 | 0.281 | 0.237 | 0.257 | 0.417 | 0.395 | 0.405 |
| 9180* | Forests of slopes, screes and ravines | 83 | 13 | 0.474 | 0.692 | 0.562 | 0.643 | 0.692 | 0.667 |
| 91D0* | Bog woodland | 152 | 26 | 0.548 | 0.654 | 0.596 | 0.640 | 0.615 | 0.627 |
| 91E0* | Alluvial forests | 113 | 26 | 0.385 | 0.385 | 0.385 | 0.476 | 0.385 | 0.426 |
| 91F0 | Riparian mixed hardwood forests | 114 | 23 | 0.276 | 0.348 | 0.308 | 0.333 | 0.435 | 0.377 |

Also below predictor importance is expressed as the mean absolute SHAP value, indicating the average magnitude of each predictor's contribution to model predictions. Below is the predictor importance for the model, where 0-habitats were excluded. It can be seen that most important predictors are SAVI, EVI, RVI and LAI summer indicators, both mean and median statistics. SAVI is better for measuring sparser vegetation (Huete, 1988 as cited in Geokuup, n.d.), EVI helps to detect higher biomass better than NDVI (Huete et al., 1997), LAI shows leaf area (Boegh et al., 2002, as cited in Geokuup, n.d.) and RVI is a Sentinel-1 indicator that is sensitive to vegetation height (Nasirzadehdizaji et al., 2019)


![SHAP predictor importance excluding the non-habitat class](final/shap_predictor_importance_without_non_habitat_class.png)

There are different ways to improve this model:

1. More observation data is needed. The whole observation plot dataset used was 1561 observations that are divided between habitats and splitted to 10 or 11 classes.
2. Instead of vegetation and soil indices direct channel could be used with different timer series logic implemented. Currently we aggregate data when we use seasonal composites and when we use indices instead of direct channels measured by the satellite sensors
3. Vegetation structure were not obtained from LiDAR data or some other vegetation height data. Structure is a very important descriptive attribute of a habitat.
4. We aggregated satellite product's pixel values per plot as mean or median. This could hide some of the variation when pixel value distribution is looked instead of mean or median statistics.
5. Currently all pixels were extracted that touch the plot geometry. That means more pixels were extracted. That could prodfuce small errors if these touching pixels are very different.
6.  Current folding logic seems to overfit on validation data a bit and not enough combinations could be looked at by current hyperparameter search because of the computation time.
7. Ideally the goal is to predict on all forests instead of held out observation plots.2

**References**  

Boegh, E., Soegaard, H., Broge, N., Hasager, C. B., Jensen, N. O., Schelde, K., & Thomsen, A. (2002). Airborne multispectral data for quantifying leaf area index, nitrogen concentration, and photosynthetic efficiency in agriculture. Remote sensing of Environment, 81(2-3), 179-193. DOI: https://doi.org/10.1016/S0034-4257(01)00342-X 

Huete, A. R., Liu, H. Q., Batchily, K. V., & Van Leeuwen, W. J. D. A. (1997). A comparison of vegetation indices over a global set of TM images for EOS-MODIS. Remote sensing of environment, 59(3), 440-451. DOI:https://doi.org/10.1016/S0034-4257(96)00112-5

Huete, A. R. (1988). A soil-adjusted vegetation index (SAVI). Remote sensing of environment, 25(3), 295-309. DOI: https://doi.org/10.1016/0034-4257(88)90106-X

Keskkonnaagentuur. (2026). Keskkonnaseire infosüsteemi andmestikud [Environmental monitoring information system datasets; Data set]. Keskkonnaportaal. Retrieved November 6, 2026, from https://keskkonnaportaal.ee/et/avaandmed/keskkonnaseire-infosusteemi-andmestikud. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Landscape Geoinformatics Lab, University of Tartu. (n.d.). Estonian environmental datacube: Sentinel-1 and Sentinel-2 
seasonal composites [Data sets]. Geokuup. Retrieved December 4, 2026, from [Data catalogue](https://metadata.geokuup.ee/stac/web/browse/catalog/estonia). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Landscape Geoinformatics Lab, University of Tartu. (n.d.-a). Leaf area index (LAI) [Metadata record]. Geokuup.
https://metadata.geokuup.ee/geonetwork/srv/est/catalog.search#/metadata/1448f5de-234f-496d-99ef-41a3fae62243

Landscape Geoinformatics Lab, University of Tartu. (n.d.-b). Soil-adjusted vegetation index (SAVI) [Metadata record]. Geokuup.
https://metadata.geokuup.ee/geonetwork/srv/eng/catalog.search#/metadata/74287295-1133-4038-9fb7-dffe23c70f4b

Nasirzadehdizaji, R., Balik Sanli, F., Abdikan, S., Cakir, Z., Sekertekin, A., & Ustuner, M. (2019). Sensitivity analysis of multi-temporal Sentinel-1 SAR parameters to crop height and canopy coverage. Applied Sciences, 9(4), 655. DOI: https://doi.org/10.3390/app9040655

