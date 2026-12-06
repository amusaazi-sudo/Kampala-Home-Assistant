/** Friendly names for each backend tool: `label` for settings, `activity` for chat chips. */
export const TOOL_LABELS: Record<string, { label: string; activity: string }> = {
  search_properties: { label: "Property search", activity: "Searched listings" },
  get_property_details: { label: "Listing details", activity: "Opened a listing" },
  check_affordability: { label: "Affordability calculator", activity: "Checked affordability" },
  get_neighbourhood_info: { label: "Neighbourhood info (live map)", activity: "Looked up the area" },
  remember_preference: { label: "Remember my preferences", activity: "Saved a preference" },
};
