from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARTS = ROOT / "data" / "marts"
MODELS = ROOT / "models"

# Thresholds documented in the notebook (data-quality audit)
MIN_BUSINESSES_STATE = 100     # states below this are not statistically usable
MIN_BUSINESSES_CITY = 50
MIN_BUSINESSES_CATEGORY = 30
MIN_REVIEWS_TREND = 20         # min reviews per business to classify a trend
RECENT_MONTHS = 24             # window "recent" vs "earlier" for trends
# Known label issue found in audit: 'XMS' is Liverpool (UK), mislabeled as a state
INVALID_STATES = {"XMS"}
ATTR_TAGS = ["RestaurantsPriceRange2", "OutdoorSeating", "GoodForKids", "RestaurantsTakeOut",
             "RestaurantsDelivery", "RestaurantsReservations", "WiFi", "BusinessAcceptsCreditCards",
             "BikeParking", "HasTV", "Alcohol", "RestaurantsGoodForGroups"]
