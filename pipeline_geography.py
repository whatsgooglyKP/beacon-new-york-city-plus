"""Label tracts by explicit polygon overlap or an official tract-NTA crosswalk."""

import geopandas as gpd
import pandas as pd


def build_geography(root, output, config):
    geography = root / "geography"
    tracts = gpd.read_file(geography / "tracts.zip")
    counties = config["county_names"]
    boroughs = config.get("borough_names", counties)
    tracts = (
        tracts[tracts.GEOID.str[:5].isin(counties)]
        .copy()
        .to_crs(config["spatial_labels"]["crs"])
    )
    tracts["tract_area_m2"] = tracts.area
    places = gpd.read_file(geography / "places.zip").to_crs(tracts.crs)
    overlap = gpd.overlay(
        tracts[["GEOID", "tract_area_m2", "geometry"]],
        places[["GEOID", "NAME", "NAMELSAD", "geometry"]].rename(
            columns={
                "GEOID": "place_geoid",
                "NAME": "place_name",
                "NAMELSAD": "place_type_name",
            }
        ),
        how="intersection",
        keep_geom_type=False,
    )
    overlap["overlap_area_m2"] = overlap.area
    overlap["tract_area_share"] = overlap.overlap_area_m2 / overlap.tract_area_m2
    overlap = overlap[overlap.tract_area_share > 0.000001].sort_values(
        ["GEOID", "tract_area_share"], ascending=[True, False]
    )
    overlap.drop(columns="geometry").rename(columns={"GEOID": "geoid"}).to_csv(
        output / "tract_place_overlaps.csv", index=False
    )
    rows = []
    high = config["spatial_labels"]["confidence_area_share"]["high"]
    medium = config["spatial_labels"]["confidence_area_share"]["medium"]
    for _, tract in tracts.iterrows():
        matches = overlap[overlap.GEOID.eq(tract.GEOID)]
        county = counties[tract.GEOID[:5]]
        borough = boroughs[tract.GEOID[:5]]
        number = f"{int(tract.TRACTCE)//100}.{int(tract.TRACTCE)%100:02d}"
        if len(matches):
            match = matches.iloc[0]
            share = match.tract_area_share
            confidence = (
                "High" if share >= high else "Medium" if share >= medium else "Low"
            )
            label = (
                f"{match.place_name} ({borough})"
                if share >= medium
                else f"Mixed / unincorporated near {match.place_name} ({borough})"
            )
            name = match.place_name
            identifier = match.place_geoid
            method = "Largest tract-area intersection with Census place/CDP (not a neighborhood identity)"
        else:
            confidence = "Low"
            share = 0.0
            name = ""
            identifier = ""
            label = f"Unincorporated {borough} — tract {number}"
            method = "No Census place/CDP overlap; no neighborhood inferred"
        rows.append(
            dict(
                geoid=tract.GEOID,
                tract_number=number,
                county=county,
                borough=borough,
                neighborhood_label=label,
                place_name=name,
                place_geoid=identifier,
                largest_place_area_share=share,
                mapping_confidence=confidence,
                mapping_method=method,
                boundary_vintage="01/2024",
                mapping_limitation="Area overlap, not residential population overlap. Census place/CDP is not a local neighborhood. Labels require community review.",
            )
        )
    labels = pd.DataFrame(rows).sort_values("geoid")
    nta = pd.read_csv(
        geography / "nyc_2020_tract_nta.csv",
        dtype=str,
    )
    nta["geoid"] = nta["GEOID"].str.zfill(11)
    nta.to_csv(output / "tract_nta_assignments.csv", index=False)
    labels["official_neighborhood"] = ""
    labels["neighborhood_area_share"] = float("nan")
    labels["neighborhood_candidates"] = ""
    labels["nta_code"] = ""
    labels["mapping_source"] = (
        "Census TIGER/Line New York tract and place/CDP boundaries"
    )
    labels["source_retrieved"] = "11/2026"
    nta_by_geoid = nta.drop_duplicates("geoid").set_index("geoid")
    for index, row in labels.iterrows():
        if row.geoid not in nta_by_geoid.index:
            continue
        match = nta_by_geoid.loc[row.geoid]
        labels.loc[index, "neighborhood_candidates"] = (
            f"{match.NTAName} ({match.NTACode}); {match.CDTAName}"
        )
        labels.loc[index, "official_neighborhood"] = match.NTAName
        labels.loc[index, "nta_code"] = match.NTACode
        labels.loc[index, "neighborhood_label"] = (
            f"{match.NTAName} ({row.borough})"
        )
        labels.loc[index, "mapping_confidence"] = "High"
        labels.loc[index, "mapping_method"] = (
            "Official NYC Department of City Planning 2020 Census tract to Neighborhood Tabulation Area assignment"
        )
        labels.loc[index, "mapping_source"] = (
            "NYC DCP 2020 Tract-NTA crosswalk, with Census TIGER/Line 2024 tract geometry"
        )
        labels.loc[index, "boundary_vintage"] = (
            "Tracts 01/2024; NTA vintage 2020"
        )
        labels.loc[index, "mapping_limitation"] = (
            "Official NTA assignment is a planning geography, not a residential neighborhood identity or community board. Labels still require local review."
        )
    labels.to_csv(output / "tract_neighborhoods.csv", index=False)
    mapped = tracts.merge(
        labels[["geoid", "neighborhood_label"]], left_on="GEOID", right_on="geoid"
    )
    mapped[["geoid", "neighborhood_label", "geometry"]].to_crs(4326).to_file(
        output / "tracts.geojson", driver="GeoJSON"
    )
    return set(labels.geoid)
