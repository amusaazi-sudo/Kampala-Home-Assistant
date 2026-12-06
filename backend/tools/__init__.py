from tools.affordability import check_affordability
from tools.details import get_property_details
from tools.neighbourhood import get_neighbourhood_info
from tools.search import search_properties
from tools.preferences import remember_preference
ALL_TOOLS = [
    search_properties,
    get_property_details,
    check_affordability,
    get_neighbourhood_info,
    remember_preference,
]